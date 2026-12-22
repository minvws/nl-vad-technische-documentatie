# Login (`login:v1`)

- [Gemeenschappelijke voorbereiding](#gemeenschappelijke-voorbereiding)
- [Confidential client](#confidential-client)
- [Public client](#public-client)

## Doel

`login:v1` authenticeert de burger en start een [VAD-sessie](../begrippen/vad-sessie.md).

## Precondities

- De [clientregistratie](../aansluiten/clientregistratie.md) is voltooid.
- De client heeft [discovery](../discovery/gebruik.md) opgehaald.

## Invoer

| Parameter | Inhoud en voorwaarden |
| --- | --- |
| [`scope`](../protocollen/protocolprofiel.md#parameters-en-data-objecten) | `openid`. |
| [`state`](../protocollen/protocolprofiel.md) | Willekeurige string waarmee de client de authorization response aan de transactie koppelt. De VAD retourneert dezelfde waarde. Lengte: 8 tot en met 1024 tekens, URL-encoded. |
| [`nonce`](../protocollen/protocolprofiel.md#parameters-en-data-objecten) | Willekeurige string waarmee de client replay-aanvallen voorkomt. De VAD retourneert dezelfde waarde in het [ID-token](../artefacten/id-token.md). Lengte: 8 tot en met 512 tekens, URL-encoded. |
| [`code_challenge`](../protocollen/pkce.md) | Base64url-gecodeerde SHA-256-hash van de [`code_verifier`](../protocollen/pkce.md). Lengte bij `S256`: exact 43 tekens, zonder padding. Verstuur de waarde URL-encoded. |
| [`code_challenge_method`](../protocollen/pkce.md) | Alleen `S256` is toegestaan. |
| [`authorization_details`](../protocollen/rar.md) | `login:v1`-object volgens het schema uit [discovery](../discovery/gebruik.md), met de publieke [`recipient_key`](../cryptografieprofiel/index.md#recipient-key). |

## Uitvoer

Na het succesvol uitvoeren van de flow ontvangt de client de onderstaande uitvoer:

| Gegeven | Inhoud |
| --- | --- |
| [Access Token](../artefacten/access-token.md) | Autoriseert backchannel requests van de client naar de VAD. |
| [Refresh Token](../artefacten/refresh-token.md) | Hiermee verkrijgt de client een nieuw access token zonder dat de burger opnieuw hoeft in te loggen. |
| [ID Token](../artefacten/id-token.md) | JWT voor de client met de claims van de geauthenticeerde burger, waaronder het versleutelde clientpseudoniem in `sub`. |

## Gebruikersinteractie en response

Deze flow beschrijft hoe de DVP via de VAD de burger authenticeert en een
VAD-sessie start. Het diagram toont de interactie met de PRS op hoofdlijnen.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

De VAD negeert bij login een bestaande VAD-sessie: de burger moet altijd
opnieuw inloggen met DigiD, ook als er al een actieve VAD-sessie is.
:::

```{mermaid}
sequenceDiagram
    autonumber

    participant DVP
    participant VAD
    participant PRS
    participant Browser

    DVP->>DVP: Benodigd sleutelmateriaal genereren
    DVP->>VAD: PAR-request versturen (login:v1 + publieke sleutel van de DVP in JWK-formaat)
    VAD-->>DVP: request_uri + expires_in
    DVP->>Browser: Doorverwijzen naar het authorization endpoint (client_id + request_uri)
    Browser->>VAD: Doorverwijzing volgen en DigiD-authenticatie doorlopen
    VAD->>PRS: VAD-pseudoniem en clientpseudoniem aanvragen met de publieke sleutel van de DVP in JWK-formaat
    PRS-->>VAD: VAD-pseudoniem + versleuteld clientpseudoniem
    VAD->>VAD: VAD-sessie en authorization code genereren
    VAD-->>Browser: VAD-sessiecookie instellen en doorverwijzen naar de callback van de DVP (code + state)
    Browser->>DVP: Doorverwijzing volgen (code + state)
    DVP->>VAD: Authorization code inwisselen met PKCE-verifier
    VAD-->>DVP: Access token + refresh token + ID-token
    DVP->>DVP: ID-token controleren met de JWK-set van de VAD
    DVP->>DVP: Clientpseudoniem ontsleutelen met de bijbehorende private sleutel
```

1. De DVP genereert per authorization-transactie een ephemeral encryptiesleutelpaar. De bijbehorende private sleutel blijft bij de DVP totdat de tokenresponse is verwerkt. Een public client genereert daarnaast een afzonderlijk DPoP-sleutelpaar en bewaart dit zolang de daaraan gebonden tokens nodig zijn.
2. De DVP stuurt een [PAR-request](../protocollen/par.md) naar de VAD met [RAR](../protocollen/rar.md) `login:v1` en de publieke sleutel van de DVP in JWK-formaat. De publieke sleutel staat in het veld `recipient_key` van de `authorization_details`. De request bevat ook `scope=openid`, `state`, de OIDC-`nonce` en de PKCE-parameters.
3. De VAD retourneert `request_uri` en `expires_in` aan de DVP en bewaart de publieke sleutel van de DVP onveranderlijk in de authorization-context.
4. De DVP verwijst de browser door naar het `authorization_endpoint` uit [discovery](../discovery/index.md), met `client_id` en `request_uri`.
5. De browser volgt de doorverwijzing naar de VAD. De burger doorloopt de DigiD-authenticatie.
6. De VAD vraagt de PRS om het VAD-pseudoniem en het clientpseudoniem en stuurt de publieke sleutel van de DVP in JWK-formaat mee.
7. De PRS retourneert het VAD-pseudoniem en het met de publieke sleutel van de DVP versleutelde clientpseudoniem aan de VAD.
8. De VAD genereert een [VAD-sessie](../begrippen/vad-sessie.md) en een [authorization code](../protocollen/protocolprofiel.md). De VAD verwerkt het clientpseudoniem niet als plaintext.
9. De VAD stelt de VAD-sessiecookie in bij de browser en verwijst de browser door naar de geregistreerde callback van de DVP, met de authorization code in `code` en de oorspronkelijke `state`.
10. De browser volgt de doorverwijzing naar de callback van de DVP. De DVP controleert `state` tegen de opgeslagen waarde en breekt de flow af bij een afwijking.
11. De DVP wisselt de authorization code met de [PKCE-verifier](../protocollen/pkce.md) in bij het `token_endpoint` uit discovery, met mTLS of een DPoP-proof volgens het clientprofiel.
12. De VAD retourneert een access token, een refresh token en een [ID-token](../artefacten/id-token.md) aan de DVP. Het ID-token bevat het versleutelde clientpseudoniem in `sub`.
13. De DVP controleert de signatuur van het ID-token met de JWK-set van de VAD en valideert issuer, audience en de OIDC-`nonce`, zoals hieronder beschreven.
14. De DVP ontsleutelt het clientpseudoniem in `sub` met de bijbehorende private sleutel, slaat de uitvoer op zoals hieronder beschreven en verwijdert daarna de ephemeral private sleutel.

## Tokenresponse en opslag

Valideer dat de volgende voorwaarden gelden:

- [issuer](../discovery/gebruik.md#stap-1-bepaal-de-issuer) is de issuer zoals deze in het [discovery-document](../discovery/gebruik.md#stap-1-bepaal-de-issuer) staat beschreven.
- audience is het client_id wat gebruikt is bij deze authorization-transactie.
- [signatie](#controleren-signatie) in het [ID-token](../artefacten/id-token) is geldig.
- `nonce` komt overeen met de in de [invoer](#invoer) aangeleverde waarde.

[Ontsleutel](#ontsleutelen-van-sub) daarna de versleutelde `sub` om het [clientpseudoniem](../artefacten/id-token.md#betekenis-van-sub--clientpseudoniem) te verkrijgen.
Sla dit clientpseudoniem op, gekoppeld aan de gebruiker die momenteel is ingelogd bij de client.

Een public client bewaart daarnaast de [DPoP-private key](../protocollen/dpop.md#sleutelpaar)
veilig en gebruikt dezelfde key zolang het gebonden [refresh token](../begrippen/vad-sessie) nodig is.
De ephemeral recipient-private key wordt verwijderd nadat de tokenresponse is
verwerkt.

### Controleren signatie

De signatuur in de [ID-token](../artefacten/id-token.md) kan worden gecontroleerd met de [JWK-set](../discovery/index.md#discovery-keys) die via de URL in `discovery.jwks_uri` beschikbaar is.
De `kid` in de header van het ID-token geeft aan welke sleutel uit de JWK-set gebruikt moet worden voor de verificatie. Deze correspondeert met een van de `"use": "sig"`-sleutels in de JWK-set.

### Ontsleutelen van `sub`

De versleutelde `sub` in de tokenresponse moet worden ontsleuteld met de private key die hoort bij de `recipient_key`.
Het resultaat wordt gebruikt als [clientpseudoniem](../artefacten/id-token.md#betekenis-van-sub--clientpseudoniem).

## Foutscenario’s en herstel

```{admonition} Opmerking
:class: warning

Dit is een Work in progress. De specificatie en implementatie kunnen nog wijzigen.
```

| HTTP-status / `error` | Omschrijving |
| ------ | -------------- |
| 400 | De burger annuleert de DigiD-authenticatie |
| 400 | De DigiD-authenticatie is mislukt |
| 400 · `invalid_authorization_details` | De [PAR-request](../protocollen/par.md) is ongeldig |
| 400 · `invalid_authorization_details` | De `recipient_key` ontbreekt, is ongeldig of bevat private-keymateriaal |
| 400 · `invalid_authorization_details` | De `recipient_key` gebruikt een niet-ondersteund cryptografieprofiel |
| 400 · `invalid_request` | De client is onbekend bij de VAD |
| 400 · `invalid_request` | De redirect_uri is onbekend bij de VAD |
| 400 | De [authorization code](../protocollen/protocolprofiel.md) is ongeldig of verlopen |
| 400 | De [PKCE-verifier](../protocollen/pkce.md) is ongeldig |
| 400 | De [DPoP-proof](../protocollen/dpop.md#dpop-proof) is ongeldig of verlopen |
| 400 | De [`dpop_jkt`](../protocollen/dpop.md#par) is ongeldig |
| 429 · `temporarily_unavailable` | Te veel requests naar `/authorize` vanaf hetzelfde IP-adres; probeer het later opnieuw |
| 503 · `temporarily_unavailable` | De VAD of een dienst waarvan de VAD afhankelijk is, is tijdelijk niet beschikbaar of overbelast; probeer het later opnieuw |
| — | De client kan de versleutelde `sub` niet ontsleutelen; verwerk de tokenresponse niet en start een nieuwe login-flow |

:::{admonition} Tijdelijk: testathon-dag
:class: warning

Op de proeftuin geldt voor login, create en confirm nog:

- `recipient_key` is bij login nog optioneel. Zonder `recipient_key` is `sub`
  in het ID-token niet versleuteld.
- De minimale lengte van 8 tekens voor `state` en `nonce` wordt nog niet
  afgedwongen.
- `code_challenge_method=plain` wordt geweigerd met `406` in plaats van
  `400 invalid_request`.
- Een onbekende `grant_type` geeft `400` met alleen een `detail`-veld en niet
  `unsupported_grant_type`.
:::

Ondersteun ten minste een geannuleerde of mislukte authenticatie, een
ongeldige code, een verlopen [VAD-sessie](../begrippen/vad-sessie.md) en een
ongeldig PKCE-verzoek.

## Gemeenschappelijke voorbereiding

Vanaf hier wordt de loginflow stap voor stap uitgevoerd. Stap 1 en 2 gelden voor
beide clientprofielen. Kies daarna het confidential- of public-clientprofiel.
Kies bij een public client hoe de DPoP-key bij PAR wordt doorgegeven: via
`dpop_jkt`, een DPoP-proof of beide.

Gebruik de endpoints en het RAR-schema uit [discovery](../discovery/gebruik.md);
de URL’s hieronder zijn alleen voorbeelden.

Bewaar 'state', 'nonce', 'code_verifier' en de recipient-private key per
logintransactie tot de tokenresponse is gevalideerd en `sub` is ontsleuteld.

### Stap 1: haal discovery op

Haal het Discovery document op zoals beschreven in [discovery](../discovery/gebruik). Gebruik vanaf de volgende stappen het opgehaalde en gevalideerde document in de variabele `discovery`.

### Stap 2: maak state, nonce, PKCE- en recipient-keywaarden

Gebruik voor iedere logintransactie nieuwe, cryptografisch willekeurige waarden
en een nieuw ephemeral recipient-sleutelpaar. De recipient-private key blijft
alleen bij de client. Gebruik voor de recipient-key hetzelfde cryptografieprofiel
als in de PAR-validatie; de DPoP-key blijft een afzonderlijke signing-key.
De `code_challenge` is de base64url-gecodeerde SHA-256-hash van de
`code_verifier`.

Stel de publieke `recipient_key` samen volgens het
[cryptografieprofiel](../cryptografieprofiel/index.md#recipient-key).
`authorization_details` is een JSON-array met precies één object, bijvoorbeeld:

```json
[
  {
    "type": "minvws:vad:login:authorization:v1",
    "recipient_key": {
      "kty": "EC",
      "crv": "P-256",
      "x": "<base64url-x>",
      "y": "<base64url-y>",
      "use": "enc"
    }
  }
]
```

## Confidential client

Een [confidential client](../protocollen/protocolprofiel.md#vad-clientprofielen)
gebruikt geen [DPoP](../protocollen/dpop.md), maar [mTLS](../aansluiten/certificaten-en-mtls.md).
Verstuur deze requests server-side; mTLS hoort niet in browsercode.
Gebruik voor PAR en tokenrequests de mTLS-URL’s uit `mtls_endpoint_aliases`.

### Stap 3: verstuur de PAR-request

Gebruik in `authorization_details` het RAR-object voor `minvws:vad:login:authorization:v1`.
Controleer dat dit type voorkomt in `discovery.authorization_details_types_supported`
en valideer het object tegen het bijbehorende schema uit Discovery.
`authorization_details` is de URL-encoded array uit stap 2.

```http
POST /par HTTP/1.1
Content-Type: application/x-www-form-urlencoded

client_id=dvp-client&
response_type=code&
redirect_uri=https%3A%2F%2Fdvp.example%2Fcallback&
scope=openid&
state=...&
nonce=...&
code_challenge=...&
code_challenge_method=S256&
authorization_details=...
```

### Stap 4: browserredirect en callback

Volg het [vervolg na PAR](../protocollen/par.md#vervolg-voor-alle-clients). Dit start de DigiD-authenticatie.

Na succesvolle DigiD-authenticatie stuurt de VAD de browser terug naar de exact
geregistreerde redirect-URI met `code` en `state`. Controleer `state` tegen de
eerder gegenereerde waarde en breek de flow af bij een afwijking.

### Stap 5: wissel de authorization code in

Gebruik dezelfde `redirect_uri` als in de PAR-request.

```http
POST /accesstoken HTTP/1.1
Content-Type: application/x-www-form-urlencoded

grant_type=authorization_code&
code=<code-from-callback>&
client_id=dvp-client&
redirect_uri=https%3A%2F%2Fdvp.example%2Fcallback&
code_verifier=...
```

### Stap 6: valideer en bewaar

Valideer issuer, audience, handtekening en 'nonce' in het
[ID-token](../artefacten/id-token.md). Bewaar de tokenresponse server-side
volgens [Tokenresponse en opslag](#tokenresponse-en-opslag). Ontsleutel daarna de
versleutelde `sub` met de recipient-private key, gebruik het resultaat als
clientpseudoniem en verwijder de ephemeral recipient-private key.

## Public client

Een [public client](../protocollen/protocolprofiel.md#vad-clientprofielen)
gebruikt geen mTLS. Genereer vóór PAR een
[DPoP-sleutelpaar](../protocollen/dpop.md#sleutelpaar) en een afzonderlijk
ephemeral recipient-sleutelpaar. Bewaar beide private keys lokaal. Bind de
authorization code bij PAR via `dpop_jkt` in de requestbody of via een
DPoP-proof in de header, of via beide. Bij gebruik van beide moeten ze naar
dezelfde DPoP-key verwijzen; `recipient_key` blijft daarvan losstaan.

### Stap 3: kies de DPoP-keybinding voor PAR

Gebruik een van de onderstaande varianten.

#### Variant A: `dpop_jkt`

Bereken de JWK-thumbprint van de DPoP-public key. Stuur deze als `dpop_jkt` in
de requestbody en stuur bij PAR geen DPoP-header.

```http
POST /par HTTP/1.1
Content-Type: application/x-www-form-urlencoded

client_id=dvp-client&
response_type=code&
redirect_uri=https%3A%2F%2Fdvp.example%2Fcallback&
scope=openid&
state=...&
nonce=...&
code_challenge=...&
code_challenge_method=S256&
dpop_jkt=<jwk-thumbprint>&
authorization_details=...
```

#### Variant B: DPoP-proof

Stuur een nieuwe [DPoP-proof](../protocollen/dpop.md#dpop-proof) mee in de
`DPoP`-header en laat `dpop_jkt` weg.

```http
POST /par HTTP/1.1
Content-Type: application/x-www-form-urlencoded
DPoP: <dpop-proof-for-par>

client_id=dvp-client&
response_type=code&
redirect_uri=https%3A%2F%2Fdvp.example%2Fcallback&
scope=openid&
state=...&
nonce=...&
code_challenge=...&
code_challenge_method=S256&
authorization_details=...
```

#### Variant C: `dpop_jkt` en DPoP-proof

Stuur zowel `dpop_jkt` in de requestbody als een DPoP-proof in de header.
Gebruik voor beide dezelfde DPoP-key. De VAD wijst de PAR-request af wanneer de
thumbprint niet overeenkomt met de public key uit de proof.

```http
POST /par HTTP/1.1
Content-Type: application/x-www-form-urlencoded
DPoP: <dpop-proof-for-par>

client_id=dvp-client&
response_type=code&
redirect_uri=https%3A%2F%2Fdvp.example%2Fcallback&
scope=openid&
state=...&
nonce=...&
code_challenge=...&
code_challenge_method=S256&
dpop_jkt=<jwk-thumbprint>&
authorization_details=...
```

### Stap 4: browserredirect en callback

Volg het [vervolg na PAR](../protocollen/par.md#vervolg-voor-alle-clients).

Na succesvolle DigiD-authenticatie stuurt de VAD de browser terug naar de exact
geregistreerde redirect-URI met `code` en `state`. Controleer `state` tegen de
opgeslagen waarde en stop bij een afwijking. Geef de authorization code daarna
door aan stap 5.

### Stap 5: wissel de authorization code in met een DPoP-proof

Stuur een nieuwe [DPoP-proof](../protocollen/dpop.md#dpop-proof) mee in de
`DPoP`-header. De recipient-private key wordt niet naar het token endpoint
gestuurd.

```http
POST /accesstoken HTTP/1.1
Content-Type: application/x-www-form-urlencoded
DPoP: <dpop-proof-for-token-request>

grant_type=authorization_code&
code=<code-from-callback>&
client_id=dvp-client&
redirect_uri=https%3A%2F%2Fdvp.example%2Fcallback&
code_verifier=...
```

### Stap 6: valideer en bewaar

Valideer de tokenresponse en het ID-token. Ontsleutel de versleutelde `sub` met
de recipient-private key, gebruik het resultaat als clientpseudoniem en verwijder
daarna de ephemeral recipient-private key. Bewaar access token, refresh token
en de DPoP-private key volgens [Tokenresponse en opslag](#tokenresponse-en-opslag).
