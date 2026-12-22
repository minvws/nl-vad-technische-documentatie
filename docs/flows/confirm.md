# Confirm (`confirm:v1`)

- [Gemeenschappelijke voorbereiding](#gemeenschappelijke-voorbereiding)
- [Confidential client](#confidential-client)
- [Public client](#public-client)

## Doel

`confirm:v1` laat de burger de bestaande keuzes op een
[wilsuitingslijst (WUL)](../begrippen/wilsuitingslijst.md) bevestigen, eventueel
na het deselecteren van zorgaanbieders. Iedere geslaagde confirm-flow levert
een nieuwe WUL op, ook wanneer de selectie ongewijzigd blijft.

De burger kan alle zorgaanbieders deselecteren en de lege selectie bevestigen.
Dit is een geslaagde confirm-flow en levert een nieuwe WUL op. Afbreken laat
de bestaande keuzes ongewijzigd.

Nieuwe zorgaanbieders toevoegen gebeurt via de [create-flow](create.md).

## Precondities

- De [clientregistratie](../aansluiten/clientregistratie.md) is voltooid.
- De client heeft [discovery](../discovery/gebruik.md) opgehaald.
- De browser beschikt over de cookie van een actieve [VAD-sessie](../begrippen/vad-sessie.md).
- De client beschikt over de volledige, ongewijzigde WUL van de actieve gebruiker, gebonden aan deze client.

## Invoer

Gebruik de OAuth 2.0 Authorization Code Flow met
[PAR](../protocollen/par.md), [PKCE](../protocollen/pkce.md) en het
[RAR-type](../protocollen/rar.md) `minvws:vad:confirm:authorization:v1`.

| Parameter | Inhoud en voorwaarden |
| --- | --- |
| [`state`](../protocollen/protocolprofiel.md#parameters-en-data-objecten) | Willekeurige string waarmee de client de authorization response aan de transactie koppelt. De VAD retourneert dezelfde waarde. Lengte: 8 tot en met 1024 tekens, URL-encoded. |
| [`code_challenge`](../protocollen/pkce.md) | Base64url-gecodeerde SHA-256-hash van de `code_verifier`. Lengte bij `S256`: exact 43 tekens, zonder padding. Verstuur de waarde URL-encoded. |
| [`code_challenge_method`](../protocollen/pkce.md) | Alleen `S256` is toegestaan. |
| [`authorization_details`](../protocollen/rar.md) | JSON-array met het `confirm:v1`-object volgens het schema uit discovery: `type` is `minvws:vad:confirm:authorization:v1`, met de volledige bestaande WUL in `list_of_consent_jwe` en de publieke [`recipient_key`](../cryptografieprofiel/index.md#recipient-key). |

Zet in `list_of_consent_jwe` de WUL zoals de client die als `list_of_consent`
uit de laatste tokenresponse van create of confirm heeft opgeslagen. De client
behandelt de WUL als een opaak artefact en stuurt deze volledig en ongewijzigd
mee. Confirm bevat geen nieuwe zorgaanbiederselectie in
`care_providers`.

Confirm gebruikt geen `scope=openid` of OIDC-`nonce` en geeft geen ID-token uit.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

De proeftuin wijkt bij confirm af van deze beschrijving:

- `scope=openid` en een `nonce` zijn verplicht in de PAR-request, net als bij
  [create](create.md#invoer). Zonder deze velden geeft de VAD
  `400 invalid_request`.
- `recipient_key` is nog optioneel; zonder `recipient_key` wordt de PAR-request
  geaccepteerd. `care_providers` in de tokenresponse is dan niet versleuteld:
  het veld bevat direct de JSON-array uit het voorbeeld na ontsleuteling in
  [Tokenresponse en opslag](#tokenresponse-en-opslag); sla het ontsleutelen
  over.
:::

## Uitvoer

Na een geslaagde confirm-flow bevat de tokenresponse de onderstaande uitvoer:

| Gegeven | Inhoud |
| --- | --- |
| [Access Token](../artefacten/access-token.md) | Een nieuw access token; vervangt het eerder ontvangen access token. |
| [Refresh Token](../artefacten/refresh-token.md) | Een nieuw refresh token; vervangt het eerder ontvangen refresh token. |
| `authorization_details` | De versleutelde `care_providers` en de nieuwe [WUL](../begrippen/wilsuitingslijst.md) in `list_of_consent`. Zie [Tokenresponse en opslag](#tokenresponse-en-opslag). |

## Gebruikersinteractie en response

Het diagram toont een geslaagde confirm-flow vanuit een actieve VAD-sessie.
De DVP is de client. Afgebroken en mislukte flows staan bij
[Foutscenario’s en herstel](#foutscenarios-en-herstel).

```{mermaid}
sequenceDiagram
    autonumber

    participant DVP
    participant VAD
    participant Browser

    DVP->>DVP: Ephemeral encryptiesleutelpaar genereren
    DVP->>VAD: PAR-request versturen<br/>(confirm:v1 + WUL + recipient_key als publieke JWK)
    VAD-->>DVP: request_uri + expires_in
    DVP->>Browser: Doorverwijzen naar het authorization endpoint<br/>(client_id + request_uri)
    Browser->>VAD: Doorverwijzing volgen met VAD-sessiecookie
    VAD->>VAD: VAD-sessie en WUL controleren
    VAD->>Browser: Bestaande keuzes aangevinkt tonen
    Browser->>VAD: Keuzes bevestigen, eventueel na deselectie
    VAD->>VAD: Nieuwe WUL en authorization code genereren
    VAD->>VAD: Definitieve care_providers versleutelen<br/>met de publieke sleutel van de DVP
    VAD-->>Browser: Doorverwijzen naar de callback van de DVP<br/>(code + state)
    Browser->>DVP: Doorverwijzing volgen (code + state)
    DVP->>VAD: Authorization code inwisselen met PKCE-verifier
    VAD-->>DVP: authorization_details (versleutelde care_providers + nieuwe WUL + list_of_consent_identifier)<br/>+ nieuw access token + nieuw refresh token
    DVP->>DVP: care_providers ontsleutelen<br/>met de bijbehorende private sleutel
```

1. De DVP genereert per authorization-transactie een ephemeral encryptiesleutelpaar. De bijbehorende private sleutel blijft bij de DVP totdat de tokenresponse is verwerkt.
2. De DVP stuurt een [PAR-request](../protocollen/par.md) naar de VAD met [RAR](../protocollen/rar.md) `confirm:v1`, de bestaande wilsuitingslijst en de publieke sleutel van de DVP in JWK-formaat. De publieke sleutel staat in het veld `recipient_key` van de `authorization_details`.
3. De VAD retourneert `request_uri` en `expires_in` aan de DVP en bewaart de publieke sleutel van de DVP onveranderlijk in de authorization-context.
4. De DVP verwijst de browser door naar het `authorization_endpoint` uit [discovery](../discovery/index.md), met `client_id` en `request_uri`.
5. De browser volgt de doorverwijzing naar de VAD en stuurt de cookie van de actieve [VAD-sessie](../begrippen/vad-sessie.md) mee.
6. De VAD controleert de actieve VAD-sessie en de aangeleverde wilsuitingslijst, inclusief de binding aan de DVP-client en de actieve gebruiker.
7. De VAD toont de bestaande keuzes aangevinkt aan de burger in de browser.
8. De burger bevestigt de bestaande keuzes via de browser en kan daarbij eerder geselecteerde zorgaanbieders deselecteren.
9. Na bevestiging genereert de VAD een nieuwe [wilsuitingslijst](../begrippen/wilsuitingslijst.md) en een [authorization code](../protocollen/protocolprofiel.md). De nieuwe WUL vervangt direct de oude WUL.
10. De VAD versleutelt de definitieve `care_providers` met de publieke sleutel van de DVP uit `recipient_key`.
11. De VAD verwijst de browser door naar de geregistreerde callback van de DVP, met de authorization code in `code` en de oorspronkelijke `state`.
12. De browser volgt de doorverwijzing naar de callback van de DVP. De DVP controleert `state` tegen de opgeslagen waarde en breekt de flow af bij een afwijking.
13. De DVP wisselt de authorization code met de [PKCE-verifier](../protocollen/pkce.md) in bij het `token_endpoint` uit discovery, met mTLS of een DPoP-proof volgens het clientprofiel.
14. De VAD retourneert de definitieve `authorization_details` met de versleutelde `care_providers`, de nieuwe wilsuitingslijst en de bijbehorende `list_of_consent_identifier`, een nieuw access token en een nieuw refresh token aan de DVP.
15. De DVP ontsleutelt de `care_providers` met de bijbehorende private sleutel, verwerkt de uitvoer volgens [Tokenresponse en opslag](#tokenresponse-en-opslag) en verwijdert daarna de ephemeral private sleutel.

## Tokenresponse en opslag

Het onderstaande voorbeeld is illustratief en toont de flow-specifieke uitvoer
en de nieuwe tokens. Het definitieve schema wordt gepubliceerd via de
[OpenAPI-specificatie](../openapi.md) van de VAD.

```json
{
  "access_token": "<access_token>",
  "refresh_token": "<refresh_token>",
  "authorization_details": [
    {
      "type": "minvws:vad:confirm:token:v1",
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

Verwerk de tokenresponse voor beide clientprofielen in deze volgorde:

1. Controleer of de tokenrequest is geslaagd en de response aan het responsecontract voldoet.
2. Ontsleutel de `care_providers` met de private sleutel die hoort bij de `recipient_key` van deze transactie, volgens het [cryptografieprofiel](../cryptografieprofiel/index.md).
3. Sla het nieuwe access token, het nieuwe refresh token, de nieuwe WUL uit `list_of_consent`, de bijbehorende `list_of_consent_identifier` en de ontsleutelde `care_providers` op voor de actieve gebruiker. Bewaar de WUL volledig en ongewijzigd; de client interpreteert de WUL niet. Bewaar de identifier samen met de WUL.
4. Verwijder de oude WUL, de bijbehorende identifier en de oude access- en refresh tokens pas nadat de nieuwe tokenresponse succesvol is verwerkt en opgeslagen.
5. Verwijder daarna de [ephemeral recipient-private key](../cryptografieprofiel/index.md#recipient-key).

Een public client bewaart de afzonderlijke DPoP-private key zolang de daaraan
gebonden tokens nodig zijn. Zie [DPoP — Sleutelpaar](../protocollen/dpop.md#sleutelpaar).

## Foutscenario’s en herstel

```{admonition} Status van het foutcontract
:class: warning

De VAD-specifieke foutresponses zijn nog in uitwerking. Controleer vóór
productiegebruik het geldende responsecontract, met name de foutcode voor een
verlopen VAD-sessie en de foutresponse voor een inhoudelijk ongeldige WUL.
```

PAR- en token-endpointfouten zijn directe HTTP-responses. Bij fouten op `/authorize`
stuurt de VAD `error` en de oorspronkelijke `state` naar de geregistreerde
callback, zonder code, als de VAD de client en `redirect_uri` heeft
gevalideerd. Anders toont de VAD een foutpagina en ontvangt de client geen
OAuth-fout via de callback.

Controleer bij iedere callback eerst of `state` overeenkomt met de opgeslagen
waarde. Breek de flow af als `state` ontbreekt of afwijkt. Behandel daarna een
eventuele `error`; wissel alleen een authorization code in bij een geslaagde
callback zonder `error`.

Vervang de lokaal opgeslagen WUL en tokens alleen na een succesvol verwerkte
tokenresponse. Het afbreken van de flow is geen deselectie van bestaande keuzes.

| Endpoint / response | `error` | Beschrijving en herstel |
| --- | --- | --- |
| PAR · HTTP `400` (OAuth) | `invalid_authorization_details` | Authorization request ongeldig of validatie mislukt, bijvoorbeeld doordat de WUL ontbreekt of niet aan het schema voldoet; `recipient_key` ontbreekt/is ongeldig, bevat private-keymateriaal of gebruikt een niet-ondersteund cryptografieprofiel. |
| `/authorize` · callback | `access_denied` | Burger breekt de bevestiging af, of er is geen actieve VAD-sessie; de VAD kan die twee niet onderscheiden. Bewaar de bestaande WUL en tokens. Geeft [sessie verlengen](sessie-verlengen.md) daarna `invalid_grant`, log dan opnieuw in en start een nieuwe confirm-flow. |
| `/authorize` · callback | `invalid_request` | De WUL is ongeldig, kan niet worden ontsleuteld, is niet gebonden aan de actieve VAD-sessie (`azp` of burger wijkt af) of bevat geen zorgaanbieders; start een nieuwe [create-flow](create.md). |
| `/authorize` · callback | `unauthorized_client` | VAD-sessie verlopen op het moment dat de burger de bevestiging verstuurt; client logt opnieuw in en start een nieuwe confirm-flow. |
| `/authorize` · callback | `invalid_request` | Het formulier van het bevestigscherm is ongeldig of verlopen (CSRF-controle mislukt); start een nieuwe confirm-flow. |
| `/authorize` · callback | `server_error` | Selectie kan niet veilig worden getoond of versleuteld; flow stopt. |
| `/authorize` · callback | `temporarily_unavailable` | VAD tijdelijk niet beschikbaar; start een nieuwe confirm-flow na herstel. |
| `/authorize` · HTTP `5xx` | — | Alleen als een veilige redirect niet mogelijk is; de VAD toont een foutpagina en de callback bevat geen `error` of `state`. |
| `/accesstoken` · HTTP `400` (OAuth) | `invalid_grant` | Authorization code ongeldig, verlopen, ingetrokken of niet aan deze client gebonden; volg het herstelpad hieronder voor de beschikbaarheid van de nieuwe WUL. |
| PAR met DPoP-header of `/accesstoken` · HTTP `400` (OAuth) | `use_dpop_nonce` | Bewaar de waarde uit de `DPoP-Nonce`-responseheader en herhaal de request met een nieuwe DPoP-proof die deze nonce bevat. Zie [DPoP-nonce](../protocollen/dpop.md#dpop-nonce). |
| `/accesstoken` · OAuth-fout | `invalid_dpop_proof` | Corrigeer de proof en gebruik een nieuwe proof voor de volgende poging. De VAD consumeert de authorization code niet bij deze fout. Zie [DPoP — Token endpoint](../protocollen/dpop.md#token-endpoint). |

Een WUL die de VAD niet kan valideren, kan niet worden bevestigd; de VAD geeft
dan callback-error `invalid_request` (zie de tabel hierboven). Wijzig de WUL
niet zelf; gebruik zo nodig de [create-flow](create.md) om een nieuwe selectie
voor te leggen.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

Op de proeftuin geldt bij confirm nog:

- Het bevestigscherm heeft alleen *Bevestigen*. De burger kan de bevestiging
  niet afbreken, dus `access_denied` door afbreken komt niet voor.
- Het bevestigscherm toont ook zorgaanbieders zonder toestemming en de burger
  kan die aanzetten. Toevoegen hoort via [create](create.md) te gaan.
- Een WUL die door een confirm of create is vervangen, wordt door confirm nog
  niet geweigerd. Bied daarom nooit een vervangen WUL aan; de VAD voorkomt dit
  nog niet. [WUB aanvragen](wub-aanvragen.md) weigert zo'n WUL wel met
  `400 invalid_request`.
:::

Na bevestiging vervangt de VAD de oude WUL; deze is niet meer bruikbaar.
Is de nieuwe WUL beschikbaar of teruggevonden, gebruik deze dan voor een
nieuwe confirm-flow; ook bij een ontsleutelfout van `care_providers` staat de
nieuwe WUL in `list_of_consent`. Is de nieuwe WUL niet beschikbaar, start dan een nieuwe
[create-flow](create.md), eventueel met eerder opgeslagen `care_providers` als
voorstel, en laat de burger de selectie opnieuw bevestigen.

## Gemeenschappelijke voorbereiding

Stap 1 en 2 gelden voor beide clientprofielen. Volg daarna stap 3 tot en met 6
voor een [confidential client](#confidential-client) of
[public client](#public-client).

Gebruik de endpoints en het RAR-schema uit [discovery](../discovery/gebruik.md).
Bewaar `state`, `code_verifier` en de recipient-private key per
confirm-transactie totdat de tokenresponse is verwerkt.

### Stap 1: haal discovery op

Haal het discovery-document op zoals beschreven in
[discovery](../discovery/gebruik.md). Gebruik vanaf de volgende stappen het
opgehaalde en gevalideerde document. Controleer dat
`minvws:vad:confirm:authorization:v1` voorkomt in
`discovery.authorization_details_types_supported` en gebruik het bijbehorende
RAR-schema.

### Stap 2: maak state-, PKCE- en confirm-waarden

Gebruik voor iedere confirm-transactie een nieuwe, cryptografisch willekeurige
`state`, een nieuwe [PKCE-verifier](../protocollen/pkce.md) en een nieuw [ephemeral recipient-sleutelpaar](../cryptografieprofiel/index.md#recipient-key).
Bereken de `code_challenge` met `S256`. De recipient-private key blijft bij de
client; stuur alleen de publieke sleutel mee.

Stel de `authorization_details` samen volgens het `confirm:v1`-schema uit
discovery:

- gebruik `minvws:vad:confirm:authorization:v1` als type;
- neem de volledige, ongewijzigde bestaande WUL op in het daarvoor bestemde veld;
- neem de publieke sleutel op als `recipient_key`.

Valideer het RAR-object tegen het discovery-schema. Verstuur PAR- en
tokenrequests als HTTP `POST` met
`Content-Type: application/x-www-form-urlencoded`. Serialiseer voor PAR de
`authorization_details`-array als JSON en neem die JSON-string op als
formulierveld.

## Confidential client

Een [confidential client](../protocollen/protocolprofiel.md#vad-clientprofielen)
gebruikt geen [DPoP](../protocollen/dpop.md), maar
[mTLS](../aansluiten/certificaten-en-mtls.md). Gebruik voor PAR en de
tokenrequest de mTLS-URL’s uit `discovery.mtls_endpoint_aliases`.

De mTLS-aliassen voor PAR en het token endpoint zijn verplicht. Ontbreekt een
van deze aliassen, stop dan de flow. Gebruik van het public-clientprofiel
vereist een public-clientregistratie.

### Stap 3: verstuur de PAR-request

Stuur de authorization parameters en de `authorization_details` voor
`confirm:v1` naar
`discovery.mtls_endpoint_aliases.pushed_authorization_request_endpoint`.
Gebruik hierbij het clientcertificaat voor mTLS.

Neem in de request ten minste `client_id`, `response_type=code`,
`redirect_uri`, `state`, `code_challenge`, `code_challenge_method=S256` en
`authorization_details` volgens het `confirm:v1`-schema op. Neem tijdelijk ook
`scope=openid` en `nonce` op, zie [Invoer](#invoer).

Controleer of de PAR-request is geslaagd en bewaar `request_uri` en
`expires_in`. Gebruik `request_uri` eenmaal en binnen de opgegeven
geldigheidsduur. Start een nieuwe confirm-transactie als de request is
afgewezen of verlopen.

### Stap 4: browserredirect en callback

Verwijs de browser naar `discovery.authorization_endpoint` met uitsluitend
`client_id` en `request_uri`, volgens het
[vervolg na PAR](../protocollen/par.md#vervolg-voor-alle-clients). De browser
stuurt de cookie van de actieve VAD-sessie mee.

De VAD controleert de sessie en de binding van de WUL aan de client en de
actieve gebruiker. De burger bevestigt de bestaande keuzes, eventueel na
deselectie, of breekt de flow af.

Na bevestiging verwijst de VAD de browser naar de exact geregistreerde
redirect-URI met `code` en `state`. Controleer `state` en behandel eventuele
fouten volgens [Foutscenario’s en herstel](#foutscenarios-en-herstel). Geef de
authorization code alleen bij een geslaagde callback door aan stap 5.

### Stap 5: wissel de authorization code in

Wissel de code server-side in bij
`discovery.mtls_endpoint_aliases.token_endpoint` met het clientcertificaat
voor mTLS. Verstuur de volgende formuliervelden:

- `grant_type=authorization_code`;
- `code`: de authorization code uit de callback;
- `client_id`: dezelfde client als bij PAR;
- `redirect_uri`: exact dezelfde waarde als in de PAR-request;
- `code_verifier`: de PKCE-verifier van deze transactie.

### Stap 6: valideer en bewaar

Verwerk de tokenresponse volgens [Tokenresponse en opslag](#tokenresponse-en-opslag).
Vervang de bestaande WUL en tokens pas nadat de nieuwe uitvoer succesvol is
verwerkt en opgeslagen.

## Public client

Een [public client](../protocollen/protocolprofiel.md#vad-clientprofielen)
gebruikt [DPoP](../protocollen/dpop.md) en geen mTLS. Gebruik de bestaande
DPoP-key waaraan het access token is gebonden en bewaar de private sleutel
lokaal. Dit sleutelpaar staat los van het ephemeral recipient-sleutelpaar.

### Stap 3: kies de DPoP-keybinding voor PAR

Bind de authorization code bij PAR aan de bestaande DPoP-key via een van de
onderstaande varianten. Gebruik
`discovery.pushed_authorization_request_endpoint`.

Neem in de request ten minste `client_id`, `response_type=code`,
`redirect_uri`, `state`, `code_challenge`, `code_challenge_method=S256` en
`authorization_details` op, aangevuld met de gekozen DPoP-keybinding. Neem
tijdelijk ook `scope=openid` en `nonce` op, zie [Invoer](#invoer).

Controleer of de PAR-request is geslaagd en bewaar `request_uri` en
`expires_in`. Gebruik `request_uri` eenmaal en binnen de opgegeven
geldigheidsduur. Start een nieuwe confirm-transactie als de request is
afgewezen of verlopen.

#### Variant A: `dpop_jkt`

Bereken de JWK-thumbprint van de publieke DPoP-sleutel en stuur deze als `dpop_jkt`
mee in de requestbody. Stuur bij PAR geen DPoP-header.

#### Variant B: DPoP-proof

Stuur een nieuwe [DPoP-proof](../protocollen/dpop.md#dpop-proof) mee in de
`DPoP`-header en laat `dpop_jkt` weg.

#### Variant C: `dpop_jkt` en DPoP-proof

Stuur zowel `dpop_jkt` in de requestbody als een DPoP-proof in de header. Gebruik
voor beide dezelfde DPoP-key. De VAD wijst de PAR-request af als de thumbprint
en de publieke sleutel uit de proof niet overeenkomen.

### Stap 4: browserredirect en callback

Verwijs de browser naar `discovery.authorization_endpoint` met uitsluitend
`client_id` en `request_uri`, volgens het
[vervolg na PAR](../protocollen/par.md#vervolg-voor-alle-clients). De browser
stuurt de cookie van de actieve VAD-sessie mee.

De VAD controleert de sessie en de binding van de WUL aan de client en de
actieve gebruiker. De burger bevestigt de bestaande keuzes, eventueel na
deselectie, of breekt de flow af.

Na bevestiging verwijst de VAD de browser naar de exact geregistreerde
redirect-URI met `code` en `state`. Controleer `state` en behandel eventuele
fouten volgens [Foutscenario’s en herstel](#foutscenarios-en-herstel). Geef de
authorization code alleen bij een geslaagde callback door aan stap 5.

### Stap 5: wissel de authorization code in met een DPoP-proof

Stuur een nieuwe [DPoP-proof](../protocollen/dpop.md#dpop-proof) in de
`DPoP`-header naar `discovery.token_endpoint`, met de volgende formuliervelden:

- `grant_type=authorization_code`;
- `code`: de authorization code uit de callback;
- `client_id`: dezelfde client als bij PAR;
- `redirect_uri`: exact dezelfde waarde als in de PAR-request;
- `code_verifier`: de PKCE-verifier van deze transactie.

Handel `use_dpop_nonce` en `invalid_dpop_proof` af volgens
[Foutscenario’s en herstel](#foutscenarios-en-herstel). De recipient-private
key wordt niet naar het token endpoint gestuurd.

### Stap 6: valideer en bewaar

Verwerk de tokenresponse volgens [Tokenresponse en opslag](#tokenresponse-en-opslag).
Vervang de bestaande WUL en tokens pas nadat de nieuwe uitvoer succesvol is
verwerkt en opgeslagen. Bewaar de DPoP-private key voor de nieuwe tokens;
verwijder alleen de ephemeral recipient-private key.
