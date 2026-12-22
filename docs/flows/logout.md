# Uitloggen (`logout`)

- [Gemeenschappelijke voorbereiding](#gemeenschappelijke-voorbereiding)
- [Confidential client](#confidential-client)
- [Public client](#public-client)

## Doel

De client beëindigt de [VAD-sessie](../begrippen/vad-sessie.md) van de burger.
De VAD trekt daarbij het [refresh token](../artefacten/refresh-token.md) in en
maakt de [access tokens](../artefacten/access-token.md) ongeldig. Dit gebeurt
via een backchannel request naar het logout-endpoint van de VAD, zonder
browserinteractie.

### Wanneer uitloggen

De client start de logout:

- **verplicht**, wanneer de burger in de applicatie uitlogt;
- **best effort**, wanneer de burger het tabblad, de browser of de app sluit.
  Dit is technisch niet af te dwingen.

Bereikt geen logout de VAD, dan voert de client geen
[sessieverlenging](sessie-verlengen.md) meer uit. De VAD beëindigt de sessie
dan na de idle-timeout: uiterlijk 15 minuten na de laatste verlenging. Zie
[Levenscyclus](../begrippen/vad-sessie.md#levenscyclus).

## Precondities

- De [clientregistratie](../aansluiten/clientregistratie.md) is voltooid.
- De client heeft [discovery](../discovery/gebruik.md) opgehaald en gebruikt het hierin opgenomen logout-endpoint.
- De client beschikt over het [access token](../artefacten/access-token.md) van de actieve gebruiker.

## Invoer

Gebruik `POST` naar het logout-endpoint uit discovery.
Het logout-endpoint is een [beschermd endpoint](../protocollen/dpop.md#beschermde-endpoints):
stuur het access token mee in de `Authorization`-header. De request heeft geen
parameters.

## Uitvoer

| Gegeven | Inhoud |
| --- | --- |
| HTTP-status `204 No Content` | De VAD-sessie is beëindigd. De response heeft geen body. |

Na een geslaagde logout zijn de VAD-sessie, het refresh token en de access
tokens niet meer bruikbaar. Een VAD-sessiecookie die nog in de browser staat,
geeft geen toegang meer: bij een volgend bezoek aan de VAD moet de burger
opnieuw inloggen.

## Flow

Deze flow beschrijft hoe de DVP de VAD-sessie beëindigt. De flow geldt voor
beide clientprofielen: [confidential client](#confidential-client) en
[public client](#public-client).

```{mermaid}
sequenceDiagram
    autonumber

    participant UA as User-Agent
    participant DVP
    participant VAD

    UA->>DVP: Uitloggen, of tabblad, browser of app sluiten
    DVP->>VAD: Logout-request (access token)
    VAD->>VAD: Access token en clientbinding controleren
    VAD->>VAD: Gekoppelde VAD-sessie beëindigen
    VAD->>VAD: Refresh token intrekken en access tokens ongeldig maken
    VAD-->>DVP: HTTP 204
    DVP->>DVP: Tokens en lokale sessie verwijderen
    DVP-->>UA: Uitloggen afgerond
```

1. De User-Agent meldt de DVP dat de burger uitlogt, of dat het tabblad, de browser of de app wordt gesloten. Zie [Wanneer uitloggen](#wanneer-uitloggen).
2. De DVP stuurt het access token naar het logout-endpoint uit discovery. Een public client stuurt daarnaast een nieuwe DPoP-proof mee.
3. De VAD controleert het access token en de binding aan de client: het mTLS-clientcertificaat voor een confidential client, de DPoP-proof voor een public client.
4. De VAD zoekt de VAD-sessie die bij het access token hoort en beëindigt deze.
5. De VAD trekt het refresh token in en maakt de access tokens van de sessie ongeldig.
6. De VAD retourneert HTTP `204` zonder body aan de DVP.
7. De DVP verwijdert de tokens en de lokale sessie volgens [Response en opslag](#response-en-opslag).
8. Bij expliciet uitloggen bevestigt de DVP het uitloggen aan de User-Agent.

## Response en opslag

Verwerk de response voor beide clientprofielen in deze volgorde:

1. Controleer of de request is geslaagd (HTTP `204`).
2. Verwijder het access token en het refresh token van de gebruiker.
3. Beëindig de lokale sessie van de gebruiker in de applicatie.

Wat de client verder van de gebruiker bewaart, bepaalt de client zelf. De
[WUL](../begrippen/wilsuitingslijst.md) mag bewaard blijven, bijvoorbeeld om
de burger na een volgende login direct de bestaande keuzes te laten bevestigen
met login + confirm *(nog niet beschikbaar)*.

Een public client verwijdert ook de DPoP-private key. Die is alleen nodig
zolang de daaraan gebonden tokens nodig zijn. Zie
[DPoP — Sleutelpaar](../protocollen/dpop.md#sleutelpaar).

## Foutscenario’s en herstel

```{admonition} WIP: foutcontract
:class: warning

Deze foutafhandeling is nog in ontwikkeling. De specificatie en implementatie
kunnen nog wijzigen.
```

Foutresponses zijn JSON-objecten met `error` en `error_description`. Fouten in
het access token of de DPoP-proof volgen
[RFC 6750 §3](https://www.rfc-editor.org/rfc/rfc6750.html#section-3) en
[RFC 9449 §7](https://www.rfc-editor.org/rfc/rfc9449.html#section-7) en worden
ook in de `WWW-Authenticate`-header gemeld.

Verwijder bij iedere uitkomst de lokale tokens en voer geen sessieverlenging
meer uit. Een sessie die de VAD niet heeft beëindigd, verloopt na de
idle-timeout.

| Situatie | HTTP-status / `error` | Herstel |
| --- | --- | --- |
| Geldig access token, maar de VAD-sessie is al beëindigd | `204` | Logout is idempotent. Behandel de logout als afgerond. |
| Access token ontbreekt, is verlopen of ongeldig | `401` · `invalid_token` | De sessie is al beëindigd of verloopt na de idle-timeout. Behandel de logout als afgerond. |
| DPoP-nonce ontbreekt, is ongeldig of verlopen | `401` · `use_dpop_nonce` + `DPoP-Nonce` | Bewaar de nonce en herhaal de request met een nieuwe proof die deze nonce bevat. Zie [DPoP-nonce](../protocollen/dpop.md#dpop-nonce). |
| DPoP-proof ongeldig | `401` · `invalid_dpop_proof` | Corrigeer de proof en herhaal de request met een nieuwe proof. |
| Technische serverfout of VAD niet bereikbaar | `5xx` of geen response | De VAD beëindigt de sessie na de idle-timeout. |

## Gemeenschappelijke voorbereiding

Stap 1 en 2 gelden voor beide clientprofielen. Volg daarna stap 3 en 4 voor
een [confidential client](#confidential-client) of
[public client](#public-client).

### Stap 1: haal discovery op

Haal het discovery-document op zoals beschreven in
[discovery](../discovery/gebruik.md). Gebruik het logout-endpoint uit het
opgehaalde en gevalideerde document, in de property `vad_logout_endpoint`.

### Stap 2: selecteer het access token

Gebruik het laatst opgeslagen access token van de actieve gebruiker en deze
client.

## Confidential client

Een [confidential client](../protocollen/protocolprofiel.md#vad-clientprofielen)
authenticeert zich met [mTLS](../aansluiten/certificaten-en-mtls.md). Gebruik
`discovery.mtls_endpoint_aliases.vad_logout_endpoint` en het geregistreerde
clientcertificaat. Dit profiel gebruikt geen DPoP.

### Stap 3: verstuur de logout-request met mTLS

Verstuur de request server-side over een mTLS-backchannelverbinding naar de
URL uit `discovery.mtls_endpoint_aliases.vad_logout_endpoint`. Authenticeer de
client met het geregistreerde clientcertificaat en stuur het access token mee:

```text
Authorization: Bearer <access-token>
```

### Stap 4: valideer en verwerk

Controleer de response en verwerk deze volgens
[Response en opslag](#response-en-opslag).

## Public client

Een [public client](../protocollen/protocolprofiel.md#vad-clientprofielen)
gebruikt geen mTLS-clientauthenticatie. De client levert een [DPoP-proof](../protocollen/dpop.md#dpop-proof).

### Stap 3: verstuur de logout-request met een DPoP-proof

Gebruik `discovery.vad_logout_endpoint`. Stuur het access token en een
nieuwe [DPoP-proof](../protocollen/dpop.md#dpop-proof) mee:

```text
Authorization: DPoP <access-token>
DPoP: <dpop-proof-with-ath>
```

### Stap 4: valideer en verwerk

Controleer de response en verwerk deze volgens
[Response en opslag](#response-en-opslag). Verwerk ook een eventuele
`DPoP-Nonce`-responseheader. Zie [DPoP-nonce](../protocollen/dpop.md#dpop-nonce).
