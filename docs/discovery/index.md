# Discovery

Discovery is een first-class onderdeel van de integratie. De afnemer gebruikt het OIDC Discovery-document als bron voor endpoints, capabilities, publieke sleutels, mTLS-aliassen en VAD-specifieke JSON Schema-links.

```{toctree}
:maxdepth: 1

gebruik
```

## Discovery-keys

| Discovery-property | Gebruik |
| --- | --- |
| `issuer` | Unieke issuer van de VAD en basis voor validatie van ID-tokens. |
| `authorization_endpoint` | Browserstart van de Authorization Code Flow. |
| `token_endpoint` | Inwisselen van authorization code en refresh token. |
| `pushed_authorization_request_endpoint` | PAR-request met de authorization parameters. |
| `require_pushed_authorization_requests` | Geeft aan dat PAR verplicht is. |
| `response_types_supported` | Ondersteunde OAuth/OIDC response types. |
| `subject_types_supported` | Ondersteunde typen subject identifiers. |
| `id_token_signing_alg_values_supported` | Algoritmen waarmee ID-tokens worden ondertekend. |
| `grant_types_supported` | Ondersteunde grant types, onder meer `authorization_code` en `refresh_token`. Nodig voor [sessie verlengen](../flows/sessie-verlengen.md). |
| `token_endpoint_auth_methods_supported` | Ondersteunde methoden voor clientauthenticatie. |
| `dpop_signing_alg_values_supported` | Algoritmen die voor DPoP-proofs worden ondersteund. Public clients gebruiken deze lijst. |
| `authorization_details_types_supported` | De ondersteunde VAD-RAR-typen. |
| `jwks_uri` | Publieke signing keys voor ID-tokenvalidatie. |
| `mtls_endpoint_aliases` | mTLS-varianten van backchannel-endpoints. |
| `vad_logout_endpoint` | Beëindigen van de VAD-sessie via [uitloggen](../flows/logout.md). |
| `proof_of_consent_endpoint` | Aanvragen van wilsuitingsbewijzen via [WUB aanvragen](../flows/wub-aanvragen.md). |
| `authorization_details_schemas` | Per RAR-type (`type`) de link naar het JSON Schema (`schema_endpoint`). |

De endpoints worden per omgeving via discovery geleverd. De URL’s in voorbeelden zijn uitsluitend illustratief.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

Het discovery-document van de proeftuin wijkt af van deze tabel:

- `dpop_signing_alg_values_supported` en `mtls_endpoint_aliases` ontbreken,
  omdat DPoP en mTLS nog niet beschikbaar zijn.
- `token_endpoint_auth_methods_supported` bevat `none` en `private_key_jwt`.
  `private_key_jwt` is niet beschreven in deze handleiding; gebruik `none`.
  `token_endpoint_auth_signing_alg_values_supported` ontbreekt.
:::

## Schema’s en versies

Discovery verwijst naar de JSON Schema’s van de ondersteunde RAR-types.

Iedere ondersteunde flow krijgt een eigen RAR-type en schema. Gebruik de gepubliceerde schema-link in plaats van veldnamen zelf te reconstrueren.

## mTLS-endpointaliassen

Confidential clients gebruiken de mTLS-URL uit `mtls_endpoint_aliases` voor geauthenticeerd backchannelverkeer.

De onderstaande JSON is een voorbeeld van hoe de `mtls_endpoint_aliases` eruit kunnen zien en is puur indicatief, de daadwerkelijke waardes worden geleverd via discovery.

```json
{
  "mtls_endpoint_aliases": {
    "token_endpoint": "https://mtls.vad.example.nl/accesstoken",
    "pushed_authorization_request_endpoint": "https://mtls.vad.example.nl/par",
    "proof_of_consent_endpoint": "https://mtls.vad.example.nl/wilsuitingsbewijzen",
    "vad_logout_endpoint": "https://mtls.vad.example.nl/logout"
  }
}
```

Gebruik het geregistreerde PKIoverheid-certificaat voor de TLS-clientauthenticatie. Een public client gebruikt deze aliassen niet.

## Caching

De VAD cachet de discovery-documenten zelf niet. Afnemers mogen discovery-documenten cachen, maar cachen ze niet langer dan 15 minuten. De bedoelde cache-headers met een cacheduratie van 15 minuten ontbreken nog op de proeftuin; houd de 15 minuten dan zelf aan. De VAD kan discovery-documenten op elk moment wijzigen, bijvoorbeeld bij het uitbrengen van nieuwe versies van RAR-schema’s of bij het toevoegen van nieuwe endpoints.

## Voorbeeld

:::{note}
Het volgende discovery-document is een voorbeeld. De waardes voor de URL’s zijn fictief en illustratief.
:::

```json
{
  "issuer": "https://vad.example.nl",
  "authorization_endpoint": "https://vad.example.nl/authorize",
  "token_endpoint": "https://vad.example.nl/accesstoken",
  "pushed_authorization_request_endpoint": "https://vad.example.nl/par",
  "jwks_uri": "https://vad.example.nl/.well-known/openid-configuration/jwks.json",
  "response_types_supported": ["code"],
  "subject_types_supported": ["pairwise"],
  "id_token_signing_alg_values_supported": ["RS256"],
  "dpop_signing_alg_values_supported": ["ES256"],
  "require_pushed_authorization_requests": true,
  "authorization_details_types_supported": [
    "minvws:vad:login:authorization:v1",
    "minvws:vad:create:authorization:v1",
    "minvws:vad:confirm:authorization:v1",
    "minvws:vad:confirm+create:v1"
  ],
  "token_endpoint_auth_methods_supported": ["tls_client_auth", "none"],
  "code_challenge_methods_supported": ["S256"],
  "mtls_endpoint_aliases": {},
  "vad_logout_endpoint": "https://vad.example.nl/logout",
  "proof_of_consent_endpoint": "https://vad.example.nl/wilsuitingsbewijzen",
  "authorization_details_schemas": [
    {
      "type": "minvws:vad:login:authorization:v1",
      "schema_endpoint": "https://vad.example.nl/schemas/wilsuitingslijst-login-v1.json"
    },
    {
      "type": "minvws:vad:create:authorization:v1",
      "schema_endpoint": "https://vad.example.nl/schemas/wilsuitingslijst-create-v1.json"
    }
  ]
}
```
