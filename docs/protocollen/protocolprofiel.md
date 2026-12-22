# Protocolprofiel

De VAD maakt zoveel mogelijk gebruik van open standaarden om de implementatie te standaardiseren en interoperabiliteit te bevorderen.
Op sommige plekken is gekozen om gebruik te maken van extensies of aanvullende mechanismen om de beveiliging te verbeteren of om de implementatie te vereenvoudigen.

Een specificatie of standaard beschrijft het basisprotocol, een extensie voegt
mechanismen aan dat protocol toe en een parameter of data-object vervoert de
gegevens binnen een request of response. De VAD-profielen leggen vervolgens
vast hoe deze onderdelen binnen de VAD worden gecombineerd.

## Specificaties en standaarden

| Onderdeel | Gebruik in de VAD | Referentie |
| --- | --- | --- |
| OAuth 2.0 Authorization Code Grant | Basisflow waarbij de client eerst een authorization code ontvangt en die daarna bij het token endpoint inwisselt. | [Authorization Code Grant (§4.1)](https://www.rfc-editor.org/rfc/rfc6749#section-4.1) |
| OpenID Connect Authorization Code Flow | Alleen de login-flow gebruikt OIDC; daarin worden het ID-token en access token via het token endpoint uitgegeven. | [Authorization Code Flow (§3.1)](https://openid.net/specs/openid-connect-core-1_0.html#CodeFlowAuth) |

## Extensies op OAuth 2.0

| Extensie | Gebruik in de VAD | Referentie |
| --- | --- | --- |
| [PAR](par) | Iedere authorization request wordt vooraf vanaf de client naar het PAR-endpoint ge-POST. De browser gebruikt daarna alleen `client_id` en `request_uri`. | [RFC 9126 §2](https://www.rfc-editor.org/rfc/rfc9126#section-2) |
| [PKCE](pkce) | Verplicht voor public en confidential clients met `code_challenge_method=S256`. | [RFC 7636 §4](https://www.rfc-editor.org/rfc/rfc7636#section-4) |
| [RAR](rar) | Gebruikt `authorization_details` om het gewenste VAD-flowtype en de bijbehorende autorisatieparameters te beschrijven. | [RFC 9396 §2](https://www.rfc-editor.org/rfc/rfc9396#section-2) |
| [OAuth mTLS](../aansluiten/certificaten-en-mtls) | Alleen voor confidential clients; wordt gebruikt voor clientauthenticatie en om access tokens aan het clientcertificaat te binden. | [RFC 8705 §2](https://www.rfc-editor.org/rfc/rfc8705#section-2) en [§3](https://www.rfc-editor.org/rfc/rfc8705#section-3) |
| [DPoP](dpop) | Alleen voor public clients; bindt access- en refresh-tokens aan een client-key. | [RFC 9449 §4](https://www.rfc-editor.org/rfc/rfc9449#section-4) |

## Parameters en data-objecten

| Onderdeel | Betekenis in de VAD | Referentie |
| --- | --- | --- |
| OAuth authorization request | [`response_type=code`](https://www.rfc-editor.org/rfc/rfc6749#section-4.1.1), [`client_id`](https://www.rfc-editor.org/rfc/rfc6749#section-4.1.1) en [`redirect_uri`](https://www.rfc-editor.org/rfc/rfc6749#section-4.1.1) zijn de kernparameters voor de OAuth-flow. | [OAuth authorization request (§4.1.1)](https://www.rfc-editor.org/rfc/rfc6749#section-4.1.1) |
| OIDC Authentication Request | Alleen de login-flows gebruiken [`scope=openid`](https://openid.net/specs/openid-connect-core-1_0.html#AuthRequest) en de OIDC `nonce`; create en confirm gebruiken deze OIDC-scope niet. Tijdelijk zijn `scope` en `nonce` op de proeftuin ook bij create verplicht, zie [create](../flows/create.md#invoer). | [OIDC Authentication Request](https://openid.net/specs/openid-connect-core-1_0.html#AuthRequest) |
| `code` / `authorization_code` | De tijdelijke authorization code uit de authorization response; `authorization_code` is de `grant_type` waarmee de client deze bij het token endpoint inwisselt. | [Authorization Code (§1.3.1)](https://www.rfc-editor.org/rfc/rfc6749#section-1.3.1) en [Access Token Request (§4.1.3)](https://www.rfc-editor.org/rfc/rfc6749#section-4.1.3) |
| `request_uri` | Opaque verwijzing naar de vooraf via PAR aangeleverde authorization request. | [PAR successful response (§2.2)](https://www.rfc-editor.org/rfc/rfc9126#section-2.2) |
| OAuth `state` | Opaque waarde die de authorization request aan de authorization response bindt; OIDC gebruikt dezelfde OAuth-parameter. | [OAuth authorization request (§4.1.1)](https://www.rfc-editor.org/rfc/rfc6749#section-4.1.1) en [response (§4.1.2)](https://www.rfc-editor.org/rfc/rfc6749#section-4.1.2) |
| OIDC `nonce` | Alleen in de login-flows: OIDC-waarde die aan de login-ID-token wordt teruggegeven en replay van een eerder ID-token helpt voorkomen. Deze waarde staat in de authorization request en als claim in het ID-token. | [OIDC Authentication Request (§3.1.2.1)](https://openid.net/specs/openid-connect-core-1_0.html#AuthRequest) en [Nonce-notes (§15.5.2)](https://openid.net/specs/openid-connect-core-1_0.html#NonceNotes) |
| `authorization_details` | JSON-array met RAR-objecten. De VAD gebruikt het `type`-veld voor het flowtype; de concrete objecten staan bij de [RAR-contracten](rar.md#rar-contracten) en worden via discovery gepubliceerd. | [RFC 9396 §2](https://www.rfc-editor.org/rfc/rfc9396#section-2) |
| `id_token` | Alleen in de login-flows: OIDC-token met claims over de geauthenticeerde gebruiker. | [OIDC ID Token (§2)](https://openid.net/specs/openid-connect-core-1_0.html#IDToken) en [validatie (§3.1.3.7)](https://openid.net/specs/openid-connect-core-1_0.html#IDTokenValidation) |
| `access_token` en `refresh_token` | OAuth-tokens voor respectievelijk toegang tot beschermde endpoints en het verlengen van de sessie. | [Access Token (§1.4)](https://www.rfc-editor.org/rfc/rfc6749#section-1.4) en [Refresh Token (§1.5)](https://www.rfc-editor.org/rfc/rfc6749#section-1.5) |
| `dpop_jkt` | JWK-thumbprint van de public client-key in de PAR-body. Dit is een van de twee ondersteunde manieren om de authorization code aan de DPoP-key te binden; de andere is een DPoP-header op PAR. | [DPoP — PAR](dpop.md#par), [RFC 9449 §10](https://www.rfc-editor.org/rfc/rfc9449#section-10) en [§10.1](https://www.rfc-editor.org/rfc/rfc9449#section-10.1) |
| DPoP-proof | Asymmetrisch ondertekend JWT in de `DPoP`-header bij tokenrequests (public clients) en beschermde endpoints, en bij PAR wanneer de DPoP-header wordt gebruikt voor de keybinding. | [DPoP — DPoP-proof](dpop.md#dpop-proof), [RFC 9449 §4](https://www.rfc-editor.org/rfc/rfc9449#section-4) en [§10.1](https://www.rfc-editor.org/rfc/rfc9449#section-10.1) |
| DPoP `nonce` | Serverchallenge die via `DPoP-Nonce` wordt verstrekt en als `nonce`-claim in een nieuwe DPoP-proof wordt opgenomen. Dit is een andere waarde dan de OIDC `nonce` hierboven. | [DPoP — token endpoint](dpop.md#token-endpoint) en [RFC 9449 §4.3](https://www.rfc-editor.org/rfc/rfc9449#section-4.3) |

## Tokenbinding

Alle VAD-access tokens zijn sender-constrained. Een access token kan dus niet
alleen op basis van het token zelf worden gebruikt; de client moet ook het
bewijs van bezit leveren dat bij het clientprofiel hoort. Een VAD-access token
kan binnen dit profiel daarom niet zonder het bijbehorende clientbewijs worden
gebruikt.

| Clientprofiel | Binding van het access token | Bewijs van bezit bij beschermd endpoint |
| --- | --- | --- |
| Confidential client | Aan het mTLS-clientcertificaat. | mTLS met hetzelfde certificaat. |
| Public client | Aan de DPoP-public key. | `Authorization: DPoP <access-token>` plus een DPoP-proof. |

## Gemeenschappelijke protocolafspraken

Alle clientprofielen:

- gebruiken de OAuth 2.0 Authorization Code Grant;
- sturen iedere authorization request eerst via PAR;
- gebruiken RAR met `authorization_details`;
- gebruiken PKCE met `S256`;
- ontvangen sender-constrained access-/refresh-tokens.

OIDC en het ID-token worden alleen in de login-flows gebruikt. De manier waarop
een access token sender-constrained is, verschilt per clientprofiel.

De sender-constraining geldt ook voor refresh tokens. Bij public clients zijn
access- en refresh tokens aan dezelfde DPoP-key gebonden. Een confidential client
kan een refresh token alleen gebruiken als de geregistreerde client zich via
mTLS authenticeert. Beide tokentypen zijn dus sender-constrained: bij access
tokens wordt de binding bij gebruik voor resources gecontroleerd en bij refresh
tokens tijdens de tokenrequest bij de VAD.

## VAD-clientprofielen

| Clientprofiel | Profielspecifieke afspraken | Referentie |
| --- | --- | --- |
| Confidential client | Gebruikt mTLS met een PKIoverheid-certificaat, geen DPoP, en de mTLS-URL’s uit `mtls_endpoint_aliases`. | [OAuth mTLS (§2)](https://www.rfc-editor.org/rfc/rfc8705#section-2) en [mTLS voor confidential clients](../discovery/gebruik.md#stap-6-gebruik-mtls-voor-confidential-clients) |
| Public client | Gebruikt DPoP, geen mTLS-clientauthenticatie en een exact geregistreerde redirect-URI. | [DPoP](dpop) en [redirect URI (§3.1.2.3)](https://www.rfc-editor.org/rfc/rfc6749#section-3.1.2.3) |

De authorization response is een normale redirect met `code` en `state`.

```{mermaid}
sequenceDiagram
  autonumber
  participant B as Browser
  participant C as Client
  participant D as VAD - Discovery interface
  participant A as VAD - Authorization interface
  participant T as VAD - Token interface


  C->>D: Discovery-document aanvragen
  C->>A: PAR-request versturen (authorization_details + DPoP-keybinding voor public clients)
  A-->>C: request_uri
  C->>B: Doorverwijzen naar het authorization endpoint (client_id + request_uri)
  B->>A: Doorverwijzing volgen (client_id + request_uri)
  A-->>B: Doorverwijzen naar de callback van de client (code + state)
  C->>T: Authorization code inwisselen met PKCE-verifier (confidential: mTLS / public: DPoP-proof)
  T-->>C: Tokenresponse
```
