# Create (`create:v1`)

- [Gemeenschappelijke voorbereiding](#gemeenschappelijke-voorbereiding)
- [Confidential client](#confidential-client)
- [Public client](#public-client)

## Doel

`create:v1` gebruikt de zorgaanbiederselectie die een burger in een client maakt als basis om tot een wilsuitingslijst te komen.

## Precondities

- De [clientregistratie](../aansluiten/clientregistratie.md) is voltooid.
- De client heeft [discovery](../discovery/gebruik.md) opgehaald.
- Er is een actieve [VAD-sessie](../begrippen/vad-sessie.md) aangemaakt.
- Er is een [Zorgaanbiederselectie](../begrippen/zorgaanbiederselectie.md) samengesteld in de client.

## Invoer

Gebruik een Authorization Code Flow met het RAR-type `minvws:vad:create:authorization:v1`.

| Parameter | Inhoud en voorwaarden |
| --- | --- |
| [`state`](../protocollen/protocolprofiel.md) | Willekeurige string waarmee de client de authorization response aan de transactie koppelt. De VAD retourneert dezelfde waarde. Lengte: 8 tot en met 1024 tekens, URL-encoded. |
| [`scope`](../protocollen/protocolprofiel.md#parameters-en-data-objecten) | Tijdelijk verplicht: `openid`. Zie de melding hieronder. |
| [`nonce`](../protocollen/protocolprofiel.md#parameters-en-data-objecten) | Tijdelijk verplicht: willekeurige string. Zie de melding hieronder. |
| [`code_challenge`](../protocollen/pkce.md) | Base64url-gecodeerde SHA-256-hash van de [`code_verifier`](../protocollen/pkce.md). Lengte bij `S256`: exact 43 tekens, zonder padding. Verstuur de waarde URL-encoded. |
| [`code_challenge_method`](../protocollen/pkce.md) | Alleen `S256` is toegestaan. |
| [`authorization_details`](../protocollen/rar.md) | `create:v1`-object volgens het schema uit [discovery](../discovery/gebruik.md), met de [zorgaanbiederselectie](../artefacten/zorgaanbiederselectie.md) en de publieke [`recipient_key`](../cryptografieprofiel/index.md#recipient-key). |

`authorization_details` is een JSON-array met precies één object. Het
voorbeeld hieronder is indicatief en afgeleid van het `create:v1`-schema van de
proeftuin; het schema uit [discovery](../discovery/gebruik.md) is leidend.

```json
[
  {
    "type": "minvws:vad:create:authorization:v1",
    "care_providers": [
      {"system": "http://fhir.nl/fhir/NamingSystem/ura", "value": "<ura-zorgaanbieder-1>"},
      {"system": "http://fhir.nl/fhir/NamingSystem/ura", "value": "<ura-zorgaanbieder-2>"}
    ]
  }
]
```

Zie [Zorgaanbiederselectie](../artefacten/zorgaanbiederselectie.md) voor de
inhoud van `care_providers`.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

De proeftuin wijkt bij create af van deze beschrijving:

- `scope` en `nonce` zijn verplichte velden in de PAR-request, ook bij create.
  Stuur `scope=openid` en een willekeurige `nonce` mee. De VAD geeft bij create
  geen ID-token terug.
- `create:v1` accepteert nog geen `recipient_key`. Laat het veld weg; anders
  wijst de VAD de PAR-request af met `invalid_authorization_details`.
- De VAD controleert de URA-nummers in `care_providers` nog niet; iedere
  waarde voor `system` en `value` wordt geaccepteerd. Later controleert de VAD
  dat het URA-nummer vertaalt naar een OIN op de ALB (Autorisatielijst BSN-gerechtigden).
:::

## Uitvoer

Na een geslaagde create-flow bevat de tokenresponse de onderstaande uitvoer:

| Gegeven | Inhoud |
| --- | --- |
| [Access Token](../artefacten/access-token.md) | Een nieuw access token; vervangt het eerder ontvangen access token. |
| [Refresh Token](../artefacten/refresh-token.md) | Een nieuw refresh token; vervangt het eerder ontvangen refresh token. |
| `authorization_details` | De versleutelde `care_providers` en de nieuwe [WUL](../begrippen/wilsuitingslijst.md) in `list_of_consent`. Zie [Tokenresponse en opslag](#tokenresponse-en-opslag). |

## Gebruikersinteractie en response

Deze flow beschrijft hoe de DVP via de VAD een voorgestelde
zorgaanbiederselectie laat bevestigen en een nieuwe wilsuitingslijst ontvangt. De flow gaat uit van een actieve VAD-sessie.

Als de burger op het selectiescherm geen zorgaanbieders selecteert, toont de
VAD een melding dat er geen zorgaanbieders zijn geselecteerd.

```{mermaid}
sequenceDiagram
    autonumber

    participant P as DVP
    participant V as VAD
    participant B as Browser

  P->>P: Genereer ephemeral encryptiesleutelpaar
  P->>V: POST /par: create:v1 (met care_providers + recipient_key)
  V-->>P: request_uri
  P->>B: Redirect: client_id + request_uri
  B->>V: volg redirect met sessie-cookie
  V->>B: Toon voorgestelde selectie
  B->>V: Bevestiging van de selectie
  V->>V: Maak nieuwe WUL en authorization_code
  V->>V: Versleutel definitieve care_providers
  V-->>B: Redirect naar DVP callback met: authorization_code + state
  B->>P: Volg redirect naar DVP callback met: authorization_code + state
  P->>V: Tokenrequest: authorization_code + PKCE verifier
  V-->>P: Token Response: authorization_details (versleutelde care_providers + nieuwe WUL + list_of_consent_identifier)
  P->>P: Ontsleutel de care_providers met de private key die bij de recipient_key hoort
```

1. De client genereert per authorization-transactie een ephemeral
   encryptiesleutelpaar en bewaart de private key totdat de tokenresponse is
   verwerkt.
2. De client maakt een [PAR-request](../protocollen/par) met [RAR](../protocollen/rar) `create:v1`, de voorgestelde zorgaanbiederselectie in `care_providers` en de publieke `recipient_key` in de [`authorization_details`](../protocollen/rar).
3. De VAD retourneert een [`request_uri` en `expires_in`](../protocollen/par) en bewaart de `recipient_key` onveranderlijk in de authorization-context.
4. De client redirect de User-Agent naar de uit de [discovery](../discovery/index.md) afkomstige `authorization_endpoint` met de `request_uri` en de bij de client horende `client_id`.
5. De User-Agent volgt de redirect naar de VAD met de `request_uri` en de bij de client horende `client_id`. De User-Agent stuurt hierbij de [Browser cookie](../begrippen/vad-sessie.md) die correspondeert met de [VAD-Sessie](../begrippen/vad-sessie.md) mee.
6. De VAD controleert de actieve [VAD-sessie](../begrippen/vad-sessie) en toont de voorgestelde (uit de PAR afkomstige) [zorgaanbiederselectie](../begrippen/zorgaanbiederselectie.md) aan de burger.
7. De burger maakt haar definitieve selectie in de User-Agent en bevestigt de voorgestelde selectie.
8. De VAD maakt een nieuwe [Wilsuitingslijst](../begrippen/wilsuitingslijst.md) en een [`authorization_code`](../protocollen/protocolprofiel).
9. De VAD versleutelt de definitieve `care_providers` met de publieke `recipient_key`.
10. De VAD redirect de User-Agent terug naar de client met de [`authorization_code`](../protocollen/protocolprofiel) en de `state`.
11. De User-Agent volgt de redirect naar de DVP callback.
12. De client wisselt de [`authorization_code`](../protocollen/protocolprofiel) met de [`PKCE-verifier`](../protocollen/pkce) in bij het uit de [discovery](../discovery/index.md) afkomstige `token_endpoint`.
13. De VAD retourneert de [`authorization_details`](#tokenresponse-en-opslag) met de versleutelde `care_providers` en de nieuwe [Wilsuitingslijst](../begrippen/wilsuitingslijst.md) in `list_of_consent`, met de bijbehorende `list_of_consent_identifier`.
14. De client ontsleutelt de `care_providers`, slaat deze, de Wilsuitingslijst en de `list_of_consent_identifier` op en verwijdert daarna de private key.

## Tokenresponse en opslag

Het onderstaande voorbeeld is illustratief en toont de flow-specifieke uitvoer
en de nieuwe tokens. Het definitieve schema wordt gepubliceerd via de
[OpenAPI-specificatie](../openapi.md) van de VAD.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

De tokenresponse op de proeftuin wijkt af van dit voorbeeld:

- `care_providers` is niet versleuteld, omdat `create:v1` nog geen
  `recipient_key` accepteert. Het veld bevat direct de JSON-array uit het
  voorbeeld na ontsleuteling hieronder; sla het ontsleutelen over.
:::

```json
{
  "access_token": "...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "refresh_token": "...",
  "authorization_details": [
    {
      "type": "minvws:vad:create:token:v1",
      "care_providers": "<JWE>",
      "list_of_consent": "<WUL-JWE>",
      "list_of_consent_identifier": "<WUL-identifier>"
    }
  ]
}
```

Ontsleutel de `care_providers` met de private key die hoort bij de
`recipient_key` voordat de client deze opslaat. Voorbeeld van `care_providers`
na ontsleuteling:

```json
[
  {
    "identifier": {"system": "<identifier_system>", "value": "<zorgaanbieder_1>"},
    "scopes": ["share"]
  },
  {
    "identifier": {"system": "<identifier_system>", "value": "<zorgaanbieder_2>"},
    "scopes": []
  }
]
```

Zorgaanbieders zonder toestemming staan erin met `scopes: []`.

- Sla de [access token](../artefacten/access-token.md) op voor de actieve gebruiker.
- Sla de [refresh token](../artefacten/refresh-token.md) op voor de actieve gebruiker.
- Sla de nieuwe [Wilsuitingslijst](../begrippen/wilsuitingslijst.md) (`list_of_consent`) onveranderd op voor de actieve gebruiker. De WUL is voor de client opaak.
- Sla de `list_of_consent_identifier` samen met de WUL op. Hij hoort bij precies die WUL; vervang beide samen. De client kan hem gebruiken om te controleren voor welke WUL de WUB's zijn gemaakt, zie [WUB aanvragen](wub-aanvragen.md#response-en-opslag).
- Sla de ontsleutelde `care_providers` op voor de actieve gebruiker.
- Verwijder de oude versie van de [Wilsuitingslijst](../begrippen/wilsuitingslijst.md), de bijbehorende identifier en de oude access- en refresh token van de actieve gebruiker.
- Verwijder de [ephemeral recipient-private key](../cryptografieprofiel/index.md#recipient-key) nadat de tokenresponse is verwerkt.

## Foutscenario’s en herstel

```{admonition} Opmerking
:class: warning

Dit is een Work in progress. De specificatie en implementatie kunnen nog wijzigen.
```

PAR- en token-endpointfouten zijn directe HTTP-responses. Bij fouten op `/authorize`
stuurt de VAD `error` en de oorspronkelijke `state` naar de geregistreerde
callback, zonder code, als de VAD de client en `redirect_uri` heeft
gevalideerd. Anders toont de VAD een foutpagina en ontvangt de client geen
OAuth-fout via de callback. Deze fouten maken geen nieuwe WUL aan en wijzigen
een bestaande WUL niet.

| Endpoint / response | `error` | Beschrijving en herstel |
| --- | --- | --- |
| PAR · HTTP `400` (OAuth) | `invalid_authorization_details` | Authorization request ongeldig of validatie mislukt; `recipient_key` ontbreekt/is ongeldig, bevat private-keymateriaal of gebruikt een niet-ondersteund cryptografieprofiel. |
| `/authorize` · callback | `access_denied` | Burger wijst de selectie af, of er is geen actieve VAD-sessie; de VAD kan die twee niet onderscheiden. Behoud de bestaande WUL en tokens. Geeft [sessie verlengen](sessie-verlengen.md) daarna `invalid_grant`, log dan opnieuw in en start een nieuwe create-flow. |
| `/authorize` · callback | `unauthorized_client` | VAD-sessie verlopen op het moment dat de burger de selectie bevestigt; client logt opnieuw in en start een nieuwe create-flow. |
| `/authorize` · callback | `invalid_request` | Het formulier van het selectiescherm is ongeldig of verlopen (CSRF-controle mislukt); start een nieuwe create-flow. |
| `/authorize` · callback | `server_error` | Selectie kan niet veilig worden getoond of versleuteld; flow stopt. |
| `/authorize` · callback | `temporarily_unavailable` | VAD tijdelijk niet beschikbaar; start een nieuwe create-flow na herstel. |
| `/authorize` · HTTP `5xx` | — | Alleen als een veilige redirect niet mogelijk is; de VAD toont een foutpagina en de callback bevat geen `error` of `state`. |
| `/accesstoken` · HTTP `400` (OAuth) | `invalid_grant` | Authorization code ongeldig, verlopen, ingetrokken of niet aan deze client gebonden; start een nieuwe create-flow. |

Als de client de versleutelde `care_providers` niet kan ontsleutelen,
verwerkt de client de tokenresponse niet en start de client een nieuwe
create-flow.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

Op de proeftuin geldt bij create nog:

- Het selectiescherm heeft alleen *Bevestigen*. De burger kan de selectie niet
  afwijzen, dus `access_denied` door een afwijzing komt niet voor.
- Bevestigt de burger een lege selectie, dan geeft de VAD toch een WUL uit,
  met `scopes: []` voor iedere zorgaanbieder.
- Het refresh token van de login blijft geldig nadat create een nieuw refresh
  token heeft uitgegeven.
:::

## Gemeenschappelijke voorbereiding

Vanaf hier wordt de create-flow stap voor stap uitgevoerd. Stap 1 en 2 gelden
voor beide clientprofielen. Kies daarna het confidential- of
public-clientprofiel.

Gebruik de endpoints en het RAR-schema uit [discovery](../discovery/gebruik.md).
Bewaar `state`, `code_verifier` en de recipient-private key per
`create`-transactie totdat de tokenresponse is verwerkt.

### Stap 1: haal discovery op

Haal het Discovery-document op zoals beschreven in
[discovery](../discovery/gebruik.md). Gebruik vanaf de volgende stappen het
opgehaalde en gevalideerde document.

### Stap 2: maak state-, PKCE- en create-waarden

Gebruik voor iedere `create`-transactie een nieuwe, willekeurige
`state`, een nieuwe [PKCE-verifier](../protocollen/pkce.md) en een nieuw [ephemeral recipient-sleutelpaar](../cryptografieprofiel/index.md#recipient-key).
Bereken de `code_challenge` met `S256`.

Stel de `authorization_details` samen volgens het `create:v1`-schema uit
discovery:

- gebruik `minvws:vad:create:authorization:v1` als type;
- neem de voorgestelde zorgaanbieders op in `care_providers`;
- neem de publieke `recipient_key` op (nog niet op de proeftuin, zie
  [Invoer](#invoer)).

## Confidential client

Een [confidential client](../protocollen/protocolprofiel.md#vad-clientprofielen)
gebruikt geen [DPoP](../protocollen/dpop.md), maar
[mTLS](../aansluiten/certificaten-en-mtls.md). Gebruik voor PAR en de
tokenrequest de mTLS-URL’s uit `discovery.mtls_endpoint_aliases`.

### Stap 3: verstuur de PAR-request

Stuur de authorization parameters en de `authorization_details` voor
`create:v1` naar
`discovery.mtls_endpoint_aliases.pushed_authorization_request_endpoint`.
Gebruik hierbij het clientcertificaat voor mTLS.

Neem in de request ten minste `client_id`, `response_type=code`,
`redirect_uri`, `state`, `code_challenge`, `code_challenge_method=S256` en
`authorization_details` volgens het `create:v1`-schema op. Neem tijdelijk ook
`scope=openid` en `nonce` op, zie [Invoer](#invoer).

Controleer de PAR-response en bewaar de ontvangen `request_uri` maximaal zolang deze
geldig is. Een verlopen of afgewezen `request_uri` mag niet opnieuw worden
gebruikt; start dan een nieuwe create-transactie.

### Stap 4: browserredirect en callback

Redirect de User-Agent naar het uit discovery afkomstige
`authorization_endpoint` met `client_id` en `request_uri`. De User-Agent moet
de cookie voor de actieve [VAD-sessie](../begrippen/vad-sessie.md) meesturen.

De VAD toont de voorgestelde selectie. De burger kan de definitieve selectie bevestigen
of afwijzen.

Na bevestiging stuurt de VAD de User-Agent terug naar de exacte voor de client geregistreerde
redirect-URI met `code` en `state`. Controleer `state` tegen de opgeslagen
waarde en breek de flow af bij een afwijking.

### Stap 5: wissel de authorization code in

Wissel de code server-side in bij
`discovery.mtls_endpoint_aliases.token_endpoint`. Gebruik dezelfde
`redirect_uri` als in de PAR-request en lever `client_id`,
`grant_type=authorization_code`, de authorization code en de PKCE-verifier aan.

### Stap 6: valideer en bewaar

Verwerk de tokenresponse alleen wanneer de tokenrequest geslaagd is, volgens
[Tokenresponse en opslag](#tokenresponse-en-opslag). De nieuwe tokens vervangen
de eerder uit de `login:v1` uitgegeven tokens.

## Public client

Een [public client](../protocollen/protocolprofiel.md#vad-clientprofielen)
gebruikt geen mTLS. Gebruik de [DPoP-key](../protocollen/dpop.md#sleutelpaar) die aan het bestaande access token is
gebonden en bewaar deze private key lokaal. De [DPoP-key](../protocollen/dpop.md#sleutelpaar) staat los van het
ephemeral recipient-sleutelpaar. Gebruik voor iedere request een nieuwe
[DPoP-proof](../protocollen/dpop.md#dpop-proof) en voeg een ontvangen [DPoP-nonce](../protocollen/dpop.md#dpop-nonce) toe wanneer de VAD daarom vraagt.

### Stap 3: kies de DPoP-keybinding voor PAR

Bind de authorization code bij PAR aan de bestaande DPoP-key via een van de
onderstaande varianten. Gebruik het `discovery.pushed_authorization_request_endpoint` uit discovery.

Neem in de request ten minste `client_id`, `response_type=code`,
`redirect_uri`, `state`, `code_challenge`, `code_challenge_method=S256` en
`authorization_details` op, aangevuld met de gekozen DPoP-keybinding. Neem
tijdelijk ook `scope=openid` en `nonce` op, zie [Invoer](#invoer).

#### Variant A: `dpop_jkt`

Bereken de JWK-thumbprint van de DPoP-public key en stuur deze als `dpop_jkt`
mee in de requestbody. Stuur bij PAR geen DPoP-header.

#### Variant B: DPoP-proof

Stuur een nieuwe [DPoP-proof](../protocollen/dpop.md#dpop-proof) mee in de
`DPoP`-header en laat `dpop_jkt` weg.

#### Variant C: `dpop_jkt` en DPoP-proof

Stuur zowel `dpop_jkt` in de requestbody als een DPoP-proof in de header. Gebruik
voor beide dezelfde DPoP-key. De VAD wijst de PAR-request af als de thumbprint
en de public key uit de proof niet overeenkomen.

### Stap 4: browserredirect en callback

Redirect de User-Agent naar het uit discovery afkomstige
`discovery.authorization_endpoint` met `client_id` en `request_uri`. De User-Agent moet
de cookie voor de actieve [VAD-sessie](../begrippen/vad-sessie.md) meesturen.

Controleer in de callback de `state` tegen de opgeslagen waarde. Geef de
authorization code alleen door aan stap 5 wanneer `state` overeenkomt. Een
afgewezen of verlopen authorization request kan niet opnieuw worden gebruikt;
start in dat geval een nieuwe create-transactie.

### Stap 5: wissel de authorization code in met een DPoP-proof

Wissel de authorization code samen met `grant_type=authorization_code`,
`client_id`, dezelfde `redirect_uri` en de PKCE-verifier in bij het
`discovery.token_endpoint`. Stuur een nieuwe
[DPoP-proof](../protocollen/dpop.md#dpop-proof) mee in de `DPoP`-header.

### Stap 6: valideer en bewaar

Verwerk de tokenresponse alleen wanneer de tokenrequest geslaagd is, volgens
[Tokenresponse en opslag](#tokenresponse-en-opslag). De nieuwe tokens vervangen
de eerder uit de `login:v1` uitgegeven tokens. Bewaar de DPoP-private key.
