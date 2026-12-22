# WUB aanvragen (`request_proof_of_consent`)

- [Gemeenschappelijke voorbereiding](#gemeenschappelijke-voorbereiding)
- [Confidential client](#confidential-client)
- [Public client](#public-client)

## Doel

De client wisselt de meest recente
[wilsuitingslijst (WUL)](../begrippen/wilsuitingslijst.md) in voor
[wilsuitingsbewijzen (WUB)](../begrippen/wilsuitingsbewijs.md). Elke WUB is
bestemd voor één Gegevensuitwisselingspartner van één zorgaanbieder. Dit gebeurt via een backchannel request naar
het WUB-endpoint van de VAD, zonder browserinteractie.

Het inleveren van de WUB bij een
[Gegevensuitwisselingspartner](../begrippen/rollen-en-componenten.md) is een
aparte flow: [WUB inleveren](wub-inleveren.md).

## Precondities

- De [clientregistratie](../aansluiten/clientregistratie.md) is voltooid.
- De client heeft [discovery](../discovery/gebruik.md) opgehaald en gebruikt het hierin opgenomen WUB-endpoint.
- De client beschikt over een geldig [access token](../artefacten/access-token.md) van een actieve [VAD-sessie](../begrippen/vad-sessie.md).
- De client beschikt over de meest recente WUL van de actieve gebruiker, verkregen via [create](create.md) of [confirm](confirm.md) binnen deze VAD-sessie.

## Invoer

Gebruik `POST` naar het WUB-endpoint uit discovery.
Het WUB-endpoint is een [beschermd endpoint](../protocollen/dpop.md#beschermde-endpoints):
stuur het access token mee in de `Authorization`-header. Stuur ook exact
`Accept: application/json` mee, zonder andere mediatypes of parameters.

De VAD kent twee requestformaten. De `Content-Type` bepaalt welk formaat de VAD
verwerkt en welke [response](#response-en-opslag) de client terugkrijgt:

| `Content-Type` | Gebruik |
| --- | --- |
| `application/json` | Aanbevolen. De client geeft per zorgaanbieder op voor welke Gegevensuitwisselingspartners hij een WUB nodig heeft. Zie [JSON-request](#json-request). Beschikbaar vanaf VAD v2.5.0. |
| `application/x-www-form-urlencoded` | Request en response zoals in VAD v2.4.1. Eén WUB per zorgaanbieder, zonder hostnames. Wordt uitgefaseerd; zie [Formencoded request](#formencoded-request). |

De VAD weigert andere waarden van `Content-Type`, ook `multipart/form-data`,
met `415`.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

De proeftuin wijkt bij WUB aanvragen af van deze beschrijving:

- Er is geen DPoP en geen mTLS: stuur het access token als
  `Authorization: Bearer <access-token>`.
:::

### JSON-request

Met een JSON-request geeft de client per zorgaanbieder de hostnames op van de
ontvangers van de WUB's
([Gegevensuitwisselingspartners](../begrippen/rollen-en-componenten.md#gegevensuitwisselingspartner)).
De VAD geeft per hostname een aparte WUB uit, die specifiek voor die host is
versleuteld.

De [PRS](../begrippen/rollen-en-componenten.md#prs) versleutelt het VPID met de
publieke sleutel die is geregistreerd voor de meegestuurde hostname en voor het
OIN van de zorgaanbieder waarvoor de WUB wordt aangevraagd; de VAD haalt die
zorgaanbieder uit de WUL. Zie
[Sleutel voor de versleuteling](../artefacten/versleuteld-persoonsid.md#sleutel-voor-de-versleuteling).

De body bevat naast `list_of_consent` een lijst `providers`:

| Veld | Inhoud en voorwaarden |
| --- | --- |
| `list_of_consent` | Verplicht. De meest recente WUL, volledig en ongewijzigd. |
| `providers` | Verplicht bij `application/json`. Lijst met per zorgaanbieder één object; minimaal één object. |
| `providers[].type` | Verplicht. `medmij:direct` voor een WUB voor de zorgaanbieder zelf, of `medmij:intermediary` voor WUB's voor Gegevensuitwisselingspartners. |
| `providers[].identifier` | Verplicht. De identifier van de zorgaanbieder (`system` en `value`), zoals in de `care_providers` van de `authorization_details`. De zorgaanbieder moet in de WUL staan met toestemming (niet `scopes: []`) en mag maar één keer voorkomen in `providers`. |
| `providers[].hosts` | Verplicht bij `medmij:intermediary`, niet toegestaan bij `medmij:direct`. Lijst met minimaal één en maximaal 30 hostnames van de Gegevensuitwisselingspartners waarvoor een WUB nodig is, zonder dubbele waarden. De VAD-beheerder kan het maximum instellen. Zie de regels voor hostnames hieronder. |

Andere velden dan hierboven zijn niet toegestaan.

```json
{
  "list_of_consent": "<wilsuitingslijst>",
  "providers": [
    {
      "type": "medmij:intermediary",
      "identifier": { "system": "http://fhir.nl/fhir/NamingSystem/ura", "value": "12345678" },
      "hosts": ["a.example.nl", "b.example.nl"]
    }
  ]
}
```

Voor een WUB voor de zorgaanbieder zelf gebruik je `medmij:direct`, zonder
`hosts`. Beide typen mogen samen in één request:

```json
{
  "list_of_consent": "<wilsuitingslijst>",
  "providers": [
    {
      "type": "medmij:direct",
      "identifier": { "system": "http://fhir.nl/fhir/NamingSystem/ura", "value": "87654321" }
    }
  ]
}
```

#### Hostnames

Een hostname is een FQDN zonder schema, poort of pad. De VAD normaliseert
niets: een hostname die niet aan de regels voldoet, wordt geweigerd. De
hostname in de response is gelijk aan de hostname in de request.

- Alleen kleine letters `a-z`, cijfers `0-9`, `-` en `.` als scheiding tussen labels.
- Minimaal twee labels, bijvoorbeeld `example.nl`.
- Ieder label is 1 tot 63 tekens en begint en eindigt niet met `-`
  ([RFC 1123 §2.1](https://www.rfc-editor.org/rfc/rfc1123.html#section-2.1)).
- Maximaal 253 tekens in totaal.
- Geen `.` aan het eind.
- Internationale domeinnamen alleen in punycode (`xn--…`).

:::{admonition} Testomgevingen
:class: note

Op testomgevingen kan de VAD hostnames met één label toestaan, zoals
`dvp-proxy`. Op productie mag dat niet.
:::

Per combinatie van zorgaanbieder en hostname, of per zorgaanbieder bij
`medmij:direct`, komt er één object in `proofs`, met de WUB of een foutcode.

### Formencoded request

```{admonition} Wordt uitgefaseerd
:class: warning

Het formencoded formaat is bevroren op het contract van VAD v2.4.1 en wordt
uitgefaseerd. De einddatum volgt. Nieuwe functionaliteit komt alleen in de
[JSON-request](#json-request). Stap over op JSON als je een WUB per
Gegevensuitwisselingspartner nodig hebt.
```

| Parameter | Inhoud en voorwaarden |
| --- | --- |
| `list_of_consent` | Verplicht. De meest recente WUL, volledig en ongewijzigd. |

De formbody bevat bijvoorbeeld:

```text
list_of_consent=<wilsuitingslijst>
```

Encodeer de parameterwaarde als formwaarde. Stuur alleen `list_of_consent`
mee. Vanaf VAD v2.5.0 weigert de VAD een formbody met andere velden met
`400 invalid_request`; tot en met v2.4.1 negeerde de VAD die. Dit formaat ondersteunt geen hostnames per
zorgaanbieder: de VAD geeft één WUB per zorgaanbieder met toestemming op de
WUL, zoals bij `medmij:direct`.

## Uitvoer

Na een geslaagde aanvraag ontvangt de client de onderstaande uitvoer:

| Gegeven | Inhoud |
| --- | --- |
| [Wilsuitingsbewijzen](../artefacten/wilsuitingsbewijs.md) | In één batch: bij een JSON-request één WUB per gevraagde hostname of per zorgaanbieder met `medmij:direct`, en bij een formencoded request één WUB per zorgaanbieder met toestemming op de WUL. Zie [Response en opslag](#response-en-opslag). |
| `list_of_consent_identifier` | Identifier van de WUL waaruit de WUB's zijn gemaakt. Zie [Response en opslag](#response-en-opslag). |

De WUL blijft ongewijzigd en de VAD-sessie wordt niet verlengd.

## Flow

Deze flow beschrijft hoe de DVP via de VAD WUB's ophaalt. De flow geldt voor
beide clientprofielen:
[confidential client](#confidential-client) en [public client](#public-client).
Zie [Koppeling met PRS](../interne-werking/prs-koppeling.md#wilsuitingsbewijs-ophalen-en-gebruiken)
voor de interactie tussen de VAD en de PRS.

```{mermaid}
sequenceDiagram
    autonumber

    participant DVP
    participant VAD

    DVP->>VAD: WUB's aanvragen (access token + WUL)
    VAD->>VAD: Access token, VAD-sessie en WUL controleren
    VAD->>VAD: Per Gegevensuitwisselingspartner een VPID laten genereren via de PRS
    VAD->>VAD: Per Gegevensuitwisselingspartner een WUB genereren en ondertekenen
    VAD-->>DVP: WUL-identifier + lijst met WUB's (provider + proof_of_consent of error)
```

1. De DVP stuurt het access token, de meest recente WUL en bij een JSON-request de gevraagde zorgaanbieders en hostnames naar het WUB-endpoint uit discovery. Een public client stuurt daarnaast een nieuwe DPoP-proof mee.
2. De VAD controleert het access token en de bijbehorende actieve VAD-sessie. Daarna ontsleutelt de VAD de WUL, controleert de signatuur en controleert of de `jti` van de WUL overeenkomt met de meest recente WUL in de sessie. Bij een JSON-request controleert de VAD ook dat iedere gevraagde zorgaanbieder toestemming heeft op de WUL. Bij een afwijking ontvangt de client een foutresponse. Zie [Foutscenario’s en herstel](#foutscenarios-en-herstel).
3. De VAD laat de [PRS](../begrippen/rollen-en-componenten.md#prs) per WUB een [Versleuteld Persoons-ID (VPID)](../artefacten/versleuteld-persoonsid.md) genereren: voor iedere gevraagde hostname, of voor de zorgaanbieder zelf bij `medmij:direct` en bij een formencoded request.
4. De VAD genereert per VPID een WUB en ondertekent deze.
5. De VAD retourneert de WUL-identifier en de lijst met WUB's aan de DVP.

## Response en opslag

De response is een JSON-object met de identifier van de WUL en een lijst
`proofs` met per WUB één object. De inhoud van de objecten in `proofs` hangt af
van het [requestformaat](#invoer).

| Gegeven | Inhoud |
| --- | --- |
| `list_of_consent_identifier` | Identifier van de WUL waaruit de WUB's zijn gemaakt. De waarde is stabiel per WUL: gelijk aan wat de client bij het aanmaken of bevestigen van de WUL ontving, zie [create](create.md#tokenresponse-en-opslag) en [confirm](confirm.md#tokenresponse-en-opslag). De client behandelt hem als ondoorzichtige string. |
| `proofs` | Lijst met per WUB één object; zie hieronder per requestformaat. Leeg als geen enkele zorgaanbieder toestemming heeft; de response is dan `200` met de identifier en een lege lijst. |

Zorgaanbieders met `scopes: []` krijgen geen WUB.

### Response op een JSON-request

Heeft een zorgaanbieder meerdere Gegevensuitwisselingspartners, dan staat die
zorgaanbieder meerdere keren in `proofs`, met voor iedere hostname een eigen
WUB. Kan de VAD voor één combinatie geen WUB uitgeven, dan geeft de VAD de
overige WUB's gewoon uit. Het object voor die combinatie bevat dan `error` in
plaats van `proof_of_consent`.

| Gegeven | Inhoud |
| --- | --- |
| `proofs[].provider.type` | `medmij:direct` of `medmij:intermediary`, zoals gevraagd. |
| `proofs[].provider.identifier` | De identifier van de zorgaanbieder (`system` en `value`), zoals in de `care_providers` van de `authorization_details`. |
| `proofs[].provider.host` | Alleen bij `medmij:intermediary`: de hostname van de Gegevensuitwisselingspartner, gelijk aan de hostname in de request en aan de claim [`aud`](../artefacten/wilsuitingsbewijs.md#claims) van de WUB. |
| `proofs[].proof_of_consent` | Het [wilsuitingsbewijs](../artefacten/wilsuitingsbewijs.md): een door de VAD ondertekende JWS. Ontbreekt als de WUB niet is uitgegeven. |
| `proofs[].error` | Alleen aanwezig als de WUB niet is uitgegeven: een foutcode uit de tabel hieronder. |

| Foutcode | Betekenis | Herstel |
| --- | --- | --- |
| `prs_refused_request` | De PRS weigerde het VPID voor deze combinatie, bijvoorbeeld omdat de hostname bij de PRS niet als Gegevensuitwisselingspartner van de zorgaanbieder is geregistreerd. | Herhaal de request niet ongewijzigd. Controleer de hostname en de registratie van de Gegevensuitwisselingspartner bij de PRS. |
| `prs_failure` | De PRS gaf een andere fout of was niet bereikbaar. | Herhaal de request later. |

Het onderstaande voorbeeld is illustratief. Het definitieve schema wordt
gepubliceerd via de [OpenAPI-specificatie](../openapi.md) van de VAD.

```json
{
  "list_of_consent_identifier": "fsx5JR8n3qYSXY443FA3H2h0SxnofxTp5Ake4g3Nl-w",
  "proofs": [
    {
      "provider": {
        "type": "medmij:intermediary",
        "identifier": { "system": "http://fhir.nl/fhir/NamingSystem/ura", "value": "12345678" },
        "host": "a.example.nl"
      },
      "proof_of_consent": "<WUB-JWS-1>"
    },
    {
      "provider": {
        "type": "medmij:intermediary",
        "identifier": { "system": "http://fhir.nl/fhir/NamingSystem/ura", "value": "12345678" },
        "host": "b.example.nl"
      },
      "error": "prs_refused_request"
    },
    {
      "provider": {
        "type": "medmij:direct",
        "identifier": { "system": "http://fhir.nl/fhir/NamingSystem/ura", "value": "87654321" }
      },
      "proof_of_consent": "<WUB-JWS-2>"
    }
  ]
}
```

### Response op een formencoded request

De response heeft het formaat van VAD v2.4.1: één object per zorgaanbieder met
toestemming, zonder `type`, `host` of `error`. Kan de VAD voor een
zorgaanbieder geen WUB uitgeven, dan mislukt de hele request met een `5xx`.

| Gegeven | Inhoud |
| --- | --- |
| `proofs[].identifier` | De identifier van de zorgaanbieder (`system` en `value`), zoals in de `care_providers` van de `authorization_details`. Let op: bij een JSON-request staat deze in `provider.identifier`. |
| `proofs[].proof_of_consent` | Het [wilsuitingsbewijs](../artefacten/wilsuitingsbewijs.md) voor deze zorgaanbieder: een door de VAD ondertekende JWS. |

```json
{
  "list_of_consent_identifier": "fsx5JR8n3qYSXY443FA3H2h0SxnofxTp5Ake4g3Nl-w",
  "proofs": [
    {
      "identifier": { "system": "http://fhir.nl/fhir/NamingSystem/ura", "value": "12345678" },
      "proof_of_consent": "<WUB-JWS>"
    }
  ]
}
```

### Verwerken

Verwerk de response voor beide clientprofielen in deze volgorde:

1. Controleer of de request is geslaagd en de response voldoet aan het contract van het gebruikte requestformaat.
2. Bij een JSON-request: sla objecten met `error` over en handel ze af volgens de foutcode. Een mislukte WUB herken je aan het ontbreken van `proof_of_consent`.
3. Koppel iedere WUB aan de juiste zorgaanbieder: via `provider.identifier` (JSON) of `identifier` (formencoded). Bij `medmij:intermediary` geeft `provider.host` aan bij welke Gegevensuitwisselingspartner de WUB hoort. Zie [WUB inleveren](wub-inleveren.md) voor het bepalen van het token endpoint.
4. Controleer eventueel dat de WUB's horen bij de ingeleverde WUL, door `list_of_consent_identifier` te vergelijken met de identifier die bij die WUL is opgeslagen. De VAD levert altijd de juiste waarde uit. Wijkt de opgeslagen waarde af, dan mag de client doorgaan, zolang hij de waarde uit de response opslaat. De client mag ook afbreken, omdat er dan iets mis is met zijn opslag; start dan een nieuwe [confirm](confirm.md)- of [create](create.md)-flow voor een nieuwe WUL.
5. Proof of consent (`proof_of_consent`) bevat de `exp`-claim met de vervaltijd van de WUB. Het is een JWS, deze kan bekeken worden, maar moet ongewijzigd worden doorgegeven. De client hoeft de WUB niet te interpreteren.

Zie het artefact [Wilsuitingsbewijs](../artefacten/wilsuitingsbewijs.md) voor de eigenschappen en claims van de WUB.

## Foutscenario’s en herstel

```{admonition} WIP: foutcontract
:class: warning

Deze foutafhandeling is nog in ontwikkeling; de `error`-codes zijn voorlopig. De specificatie en implementatie
kunnen nog wijzigen.
```

Foutresponses zijn JSON-objecten met `error` en `error_description`:

```json
{
  "error": "invalid_request",
  "error_description": "<beschrijving>"
}
```

Fouten in het access token of de DPoP-proof volgen
[RFC 6750 §3](https://www.rfc-editor.org/rfc/rfc6750.html#section-3) en
[RFC 9449 §7](https://www.rfc-editor.org/rfc/rfc9449.html#section-7) en worden
ook in de `WWW-Authenticate`-header gemeld.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

De VAD geeft een foutresponse alleen als JSON als de header exact
`Accept: application/json` is, zonder andere mediatypes of parameters. Bij elke
andere waarde, ook `application/json, */*` (de standaard van onder meer axios) of
`application/json; charset=utf-8`, geeft de VAD een `400`, `403`, `422` of `5xx`
als HTML-pagina. De `415` heeft de vorm `{"detail": "<beschrijving>"}` in plaats
van `error` en `error_description`.
:::

| Situatie | HTTP-status / `error` | Herstel |
| --- | --- | --- |
| Formbody zonder `list_of_consent`, of met andere velden dan `list_of_consent` | `400` · `invalid_request` | Corrigeer de request. |
| `providers` ontbreekt bij `application/json` of is leeg, of bevat een zorgaanbieder die niet in de WUL staat of daarin geen toestemming heeft, een dubbele zorgaanbieder, een ontbrekend of onbekend `type`, een onbekend veld, `hosts` bij `medmij:direct`, ontbrekende `hosts` bij `medmij:intermediary`, een ongeldige of dubbele hostname, of meer hostnames dan het maximum (zie [Invoer](#invoer)) | `400` · `invalid_request` (WIP) | Corrigeer de request. |
| Een gevraagde zorgaanbieder (bij een formencoded request: een zorgaanbieder met toestemming in de WUL) staat niet op de ALB (Autorisatielijst BSN-gerechtigden). De hele request faalt, ook bij een JSON-request; de VAD geeft ook geen WUB's uit voor de andere zorgaanbieders. | `400` · `invalid_request` (WIP) | Laat de zorgaanbieder weg uit `providers`. |
| `Content-Type` ontbreekt of is niet `application/json` of `application/x-www-form-urlencoded`, bijvoorbeeld `multipart/form-data`. De VAD controleert dit vóór het access token, dus ook een request zonder geldig token krijgt `415`. | `415` | Gebruik een ondersteund `Content-Type`. |
| WUL is niet de meest recente WUL van de sessie (`jti` wijkt af) | `400` · `invalid_request` (WIP) | Gebruik de laatst ontvangen WUL. Is die niet beschikbaar, start dan een nieuwe [create-flow](create.md). |
| WUL kan niet worden ontsleuteld of de signatuur is ongeldig | `422` · `invalid_request` (WIP) | Wijzig de WUL niet zelf. Start een nieuwe [create-flow](create.md). |
| Access token ontbreekt, is verlopen of ongeldig | `401` · `invalid_token` | Verleng de sessie via [sessie verlengen](sessie-verlengen.md). Is de sessie verlopen, start dan een nieuwe [login-flow](login.md). |
| Er is geen actieve VAD-sessie meer bij het access token: de sessie is verlopen of de client heeft [uitgelogd](logout.md) | `403` · `access_denied` | Start een nieuwe [login-flow](login.md). |
| DPoP-nonce ontbreekt, is ongeldig of verlopen | `401` · `use_dpop_nonce` + `DPoP-Nonce` | Bewaar de nonce en herhaal de request met een nieuwe proof die deze nonce bevat. Zie [DPoP-nonce](../protocollen/dpop.md#dpop-nonce). |
| DPoP-proof ongeldig | `401` · `invalid_dpop_proof` | Corrigeer de proof en gebruik een nieuwe proof met dezelfde gebonden key. |
| Technische serverfout, of bij een formencoded request: de PRS kon voor een zorgaanbieder geen VPID maken | `5xx` · `server_error` | Herhaal de request later met dezelfde WUL. |

## Gemeenschappelijke voorbereiding

Stap 1 en 2 gelden voor beide clientprofielen. Volg daarna stap 3 en 4 voor
een [confidential client](#confidential-client) of
[public client](#public-client).

### Stap 1: haal discovery op

Haal het discovery-document op zoals beschreven in
[discovery](../discovery/gebruik.md). Gebruik het WUB-endpoint uit het
opgehaalde en gevalideerde document, in de property `proof_of_consent_endpoint`.

### Stap 2: selecteer de WUL en het access token

Gebruik de laatst ontvangen WUL en het laatst opgeslagen access token van de
actieve gebruiker en deze client. Stuur de WUL volledig en ongewijzigd mee.

## Confidential client

Een [confidential client](../protocollen/protocolprofiel.md#vad-clientprofielen)
authenticeert zich met [mTLS](../aansluiten/certificaten-en-mtls.md). Gebruik
`discovery.mtls_endpoint_aliases.proof_of_consent_endpoint` en het
geregistreerde clientcertificaat. Dit profiel gebruikt geen DPoP.

### Stap 3: verstuur de WUB-request met mTLS

Verstuur de request server-side over een mTLS-backchannelverbinding naar de
URL uit `discovery.mtls_endpoint_aliases.proof_of_consent_endpoint`.
Authenticeer de client met het geregistreerde clientcertificaat en stuur het
access token mee:

```text
Authorization: Bearer <access-token>
```

Neem de body op volgens [Invoer](#invoer): een JSON-request met
`Content-Type: application/json`, of een formencoded request met
`Content-Type: application/x-www-form-urlencoded`.

### Stap 4: valideer en verwerk

Controleer de geslaagde response en verwerk deze volgens
[Response en opslag](#response-en-opslag).

## Public client

Een [public client](../protocollen/protocolprofiel.md#vad-clientprofielen)
gebruikt geen mTLS-clientauthenticatie. De client levert een [DPoP-proof](../protocollen/dpop.md#dpop-proof).

### Stap 3: verstuur de WUB-request met een DPoP-proof

Gebruik `discovery.proof_of_consent_endpoint`. Stuur het access token en een
nieuwe [DPoP-proof](../protocollen/dpop.md#dpop-proof) mee:

```text
Authorization: DPoP <access-token>
DPoP: <dpop-proof-with-ath>
```

Neem de body op volgens [Invoer](#invoer): een JSON-request met
`Content-Type: application/json`, of een formencoded request met
`Content-Type: application/x-www-form-urlencoded`.

### Stap 4: valideer en verwerk

Controleer de geslaagde response en verwerk deze volgens
[Response en opslag](#response-en-opslag). Verwerk ook een eventuele
`DPoP-Nonce`-responseheader en bewaar deze voor volgende DPoP-proofs. Zie [DPoP-nonce](../protocollen/dpop.md#dpop-nonce).
