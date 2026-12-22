# Sessie verlengen (`refresh_token`)

- [Gemeenschappelijke voorbereiding](#gemeenschappelijke-voorbereiding)
- [Confidential client](#confidential-client)
- [Public client](#public-client)

## Doel

De client verkrijgt met een [refresh token](../artefacten/refresh-token.md)
een nieuw [access token](../artefacten/access-token.md), zonder dat de burger
opnieuw hoeft in te loggen. De VAD verlengt daarbij de bestaande
[VAD-sessie](../begrippen/vad-sessie.md). Dit gebeurt via een backchannel
request naar het token endpoint, zonder browserinteractie.

De response bevat altijd een geldig refresh token. Dit kan een nieuw token
zijn of hetzelfde token dat de client heeft meegestuurd. De client slaat het
teruggegeven token op voor de volgende refresh. Volledige refresh-tokenrotatie,
met regels voor hergebruik, wordt later toegevoegd.

## Precondities

- De [clientregistratie](../aansluiten/clientregistratie.md) is voltooid.
- De client heeft [discovery](../discovery/gebruik.md) opgehaald en gebruikt het hierin opgenomen token endpoint.
- De client beschikt over het refresh token van de actieve gebruiker.
- De bijbehorende VAD-sessie is nog actief en heeft haar maximale levensduur niet bereikt.
- De burger is actief in de VAD-afnemer; verleng de sessie alleen zolang de gebruikersactiviteit voortduurt.

### Activiteit van de burger

De client dient zelf te bepalen of de burger nog actief is. Start geen periodieke refreshes die onafhankelijk
van gebruikersactiviteit de sessie blijven verlengen.

## Invoer

Gebruik `POST` naar het token endpoint uit discovery.
Gebruik `application/x-www-form-urlencoded` als `Content-Type`.

| Parameter | Inhoud en voorwaarden |
| --- | --- |
| `grant_type` | Verplicht. Gebruik `refresh_token`. |
| `refresh_token` | Verplicht. Het bestaande refresh token. Behandel het token als een opaak artefact en stuur het ongewijzigd mee. |
| `client_id` | Verplicht. De geregistreerde clientidentifier, in de requestbody. |

De formbody bevat bijvoorbeeld:

```text
grant_type=refresh_token&
refresh_token=<refresh_token>&
client_id=<client_id>
```

Encodeer de parameterwaarden als formwaarden.
Deze flow gebruikt geen PAR, authorization code, PKCE-verifier of nieuwe `recipient_key`.

## Uitvoer

De tokenresponse bevat de volgende gegevens.

| Gegeven | Inhoud |
| --- | --- |
| [Access Token](../artefacten/access-token.md) | Een nieuw access token voor de bestaande VAD-sessie. |
| [Refresh Token](../artefacten/refresh-token.md) | Een geldig refresh token voor de volgende refresh; nieuw of gelijk aan het meegestuurde token. |
| `token_type` | Het type van het access token. `Bearer` voor mTLS-bound access tokens, `DPoP` voor DPoP-bound access tokens. |
| `expires_in` | De resterende geldigheidsduur van het access token in seconden. |

De bestaande wilsuitingslijst blijft ongewijzigd.

## Flow

Deze flow beschrijft hoe de DVP via de VAD de bestaande VAD-sessie verlengt
en een nieuw access token en een geldig refresh token ontvangt. De flow geldt
voor beide clientprofielen: [confidential client](#confidential-client) en
[public client](#public-client).

```{mermaid}
sequenceDiagram
    autonumber

    participant DVP
    participant VAD

    DVP->>VAD: Refresh token inwisselen (grant_type=refresh_token + refresh_token + client_id)
    VAD->>VAD: Refresh token en binding aan de client controleren
    VAD->>VAD: Nieuw access token genereren
    VAD->>VAD: Actieve VAD-sessie verlengen binnen de maximale levensduur
    VAD-->>DVP: Nieuw access token + geldig refresh token + token_type + expires_in
    DVP->>DVP: Access token en refresh token opslaan
```

1. De DVP wisselt het bestaande refresh token in bij het `token_endpoint` uit discovery en stuurt `grant_type=refresh_token`, het refresh token en `client_id` mee. Een public client stuurt daarnaast een nieuwe DPoP-proof mee.
2. De VAD controleert of het refresh token bekend, niet verlopen en aan deze client gebonden is. Voor een confidential client controleert de VAD de mTLS-clientauthenticatie; voor een public client controleert de VAD de DPoP-proof en de binding aan de DPoP-key.
3. De VAD genereert een nieuw access token voor de sessie die hoort bij het refresh token.
4. De VAD controleert of de bij het refresh token behorende sessie nog actief is en verlengt de resterende sessieduur tot maximaal 15 minuten, begrensd door de maximale levensduur van 4 uur. Als de verlenging mislukt, ontvangt de client een foutresponse. Zie [Foutscenario’s en herstel](#foutscenarios-en-herstel).
5. De VAD retourneert de tokenresponse met het nieuwe access token en een geldig refresh token aan de DVP. Het refresh token kan nieuw of ongewijzigd zijn.
6. De DVP controleert en bewaart de tokenresponse volgens [Tokenresponse en opslag](#tokenresponse-en-opslag).

## Tokenresponse en opslag

Het onderstaande voorbeeld toont de tokenresponse voor een confidential client.
`expires_in` is de geldigheidsduur van het nieuwe access token in seconden

```json
{
  "access_token": "<nieuw_access_token>",
  "token_type": "Bearer",
  "expires_in": 900,
  "refresh_token": "<geldig_refresh_token>"
}
```

Volgens het [protocolprofiel](../protocollen/protocolprofiel.md#tokenbinding)
is `token_type` voor een confidential client `Bearer` en voor een public
client `DPoP`.

Verwerk de tokenresponse voor beide clientprofielen in deze volgorde:

1. Controleer of de tokenrequest is geslaagd en de response aan het geldende responsecontract voldoet.
2. Sla het nieuwe access token, het teruggegeven refresh token, `token_type` en de geldigheidsinformatie op voor de actieve gebruiker. Vervang de eerder opgeslagen tokens pas nadat de nieuwe response succesvol is verwerkt. Gebruik voortaan het refresh token uit deze response.

Een public client bewaart de bestaande DPoP-private key zolang de daaraan
gebonden tokens nodig zijn. Genereer bij een refresh geen vervangende DPoP-key.
Zie [DPoP — Sleutelpaar](../protocollen/dpop.md#sleutelpaar).

Verwerk voor een public client ook een eventuele `DPoP-Nonce`-responseheader,
zowel bij een foutresponse als bij HTTP `200`. Bewaar de nonce voor volgende
DPoP-proofs en blijf deze gebruiken totdat de VAD een nieuwe verstrekt.
Zie [DPoP-nonce](../protocollen/dpop.md#dpop-nonce).

## Foutscenario’s en herstel

```{admonition} Opmerking
:class: warning

Deze foutafhandeling is nog in ontwikkeling. De specificatie en implementatie kunnen nog wijzigen.

```

De onderstaande tabel beschrijft het beoogde OAuth-foutcontract volgens
[RFC 6749 §5.2](https://www.rfc-editor.org/rfc/rfc6749.html#section-5.2),
[mTLS-clientauthenticatie](https://www.rfc-editor.org/rfc/rfc8705.html#section-2)
en [DPoP](https://www.rfc-editor.org/rfc/rfc9449.html#section-5).

| Situatie | HTTP-status / `error` | Herstel |
| --- | --- | --- |
| Formbody onvolledig of ongeldig, bijvoorbeeld zonder `refresh_token` of `client_id` | `400` · `invalid_request` | Corrigeer de request. |
| Refresh token onbekend, verlopen, ingetrokken of aan een andere client gebonden | `400` · `invalid_grant` | Start een nieuwe [login-flow](login.md). |
| Bijbehorende sessie verlopen of beëindigd, waardoor de grant ongeldig is | `400` · `invalid_grant` | Start een nieuwe login-flow; refresh kan een verlopen sessie niet herstellen. |
| Clientauthenticatie mislukt, bijvoorbeeld door een ontbrekend of afwijkend mTLS-clientcertificaat | `400` of `401` · `invalid_client` | Controleer de clientregistratie en authenticatie. De status volgt de gebruikte authenticatiemethode en RFC 6749 §5.2. |
| DPoP-nonce ontbreekt, is ongeldig of verlopen | `400` · `use_dpop_nonce` + `DPoP-Nonce` | Bewaar de nonce en herhaal de request met een nieuwe proof die deze nonce bevat. |
| DPoP-proof ongeldig | `400` · `invalid_dpop_proof` | Corrigeer de proof en gebruik een nieuwe proof met dezelfde gebonden key. |
| Technische serverfout | `5xx` · geen vaste OAuth-foutcode | Vervang de opgeslagen tokens niet; volg [Gelijktijdige refreshes en onzekere uitkomsten](#gelijktijdige-refreshes-en-onzekere-uitkomsten). |

:::{admonition} Tijdelijk: testathon-dag
:class: warning

Op de proeftuin geldt bij sessie verlengen nog:

- De VAD controleert nog niet dat het refresh token aan de meegestuurde
  `client_id` is gebonden. Verstuur nooit het refresh token van een andere
  client; de handleiding schrijft `400 invalid_grant` voor, maar de
  proeftuin dwingt dat nog niet af.
- Een onbekende `client_id` geeft `400` met `unauthorized_client`, niet
  `invalid_client`.
:::

### Gelijktijdige refreshes en onzekere uitkomsten

Voer per gebruiker en client één refresh tegelijk uit. Laat andere aanroepen
wachten totdat de response is verwerkt en de tokens zijn opgeslagen.

Bij een timeout, verbroken verbinding of tijdelijke serverfout kan de
refresh herhaald worden met het laatst opgeslagen refresh token. Een public client
maakt voor iedere poging een nieuwe DPoP-proof met dezelfde key. Volg bij een afwijzing het
[foutcontract](#foutscenarios-en-herstel).

## Gemeenschappelijke voorbereiding

Stap 1 en 2 gelden voor beide clientprofielen. Volg daarna stap 3 en 4 voor
een [confidential client](#confidential-client) of
[public client](#public-client).

### Stap 1: haal discovery op

Haal het discovery-document op zoals beschreven in
[discovery](../discovery/gebruik.md). Controleer dat `refresh_token` voorkomt
in `discovery.grant_types_supported`. Gebruik voor de volgende stappen het
opgehaalde en gevalideerde document.

### Stap 2: selecteer het refresh token

Gebruik het laatst succesvol opgeslagen refresh token van de actieve gebruiker
en deze client. Stuur het token volledig en ongewijzigd mee. Controleer dat de
burger nog actief is in de VAD-afnemer en de sessie nog mag worden verlengd.

## Confidential client

Een [confidential client](../protocollen/protocolprofiel.md#vad-clientprofielen)
authenticeert zich met [mTLS](../aansluiten/certificaten-en-mtls.md). Gebruik
`discovery.mtls_endpoint_aliases.token_endpoint` en het geregistreerde
clientcertificaat. Dit profiel gebruikt geen DPoP.

### Stap 3: verstuur de refresh-request met mTLS

Verstuur de request server-side over een mTLS-backchannelverbinding naar de URL uit `discovery.mtls_endpoint_aliases.token_endpoint`.
Authenticeer de client met het geregistreerde clientcertificaat. Neem
`grant_type=refresh_token`, `refresh_token` en `client_id` op in de POST-body. Gebruik `application/x-www-form-urlencoded` als `Content-Type`

De VAD controleert de clientauthenticatie en of het refresh token bij deze
client hoort.

### Stap 4: valideer en bewaar

Controleer de geslaagde response en `token_type: Bearer`. Verwerk de response
volgens [Tokenresponse en opslag](#tokenresponse-en-opslag): sla het nieuwe
access token en het teruggegeven geldige refresh token op. Het refresh token
kan nieuw zijn of gelijk zijn aan het meegestuurde token.

## Public client

Een [public client](../protocollen/protocolprofiel.md#vad-clientprofielen)
gebruikt geen mTLS-clientauthenticatie. De client identificeert zich met
`client_id` en levert met een [DPoP-proof](../protocollen/dpop.md#dpop-proof)
bewijs van bezit van de private key waaraan het refresh token is gebonden.

### Stap 3: verstuur de refresh-request met een DPoP-proof

Gebruik `discovery.token_endpoint`. Stuur een nieuwe
[DPoP-proof](../protocollen/dpop.md#dpop-proof) mee in de `DPoP`-header en neem `grant_type=refresh_token`,
`refresh_token` en `client_id` op in de POST-body. Gebruik `application/x-www-form-urlencoded` als `Content-Type`

### Stap 4: valideer en bewaar

Controleer de geslaagde response en `token_type: DPoP`. Verwerk de response
volgens [Tokenresponse en opslag](#tokenresponse-en-opslag): sla het nieuwe
access token en het teruggegeven geldige refresh token op. Het refresh token
kan nieuw zijn of gelijk zijn aan het meegestuurde token. Bewaar de bestaande
DPoP-private key voor het gebruik van de tokens en de volgende refresh.
