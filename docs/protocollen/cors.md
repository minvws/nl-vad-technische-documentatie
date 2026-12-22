# CORS

Een public client die in de browser draait, zoals een Single Page Application,
roept de endpoints van de VAD rechtstreeks vanuit de browser aan. De VAD staat
daarvoor cross-origin requests toe. Een confidential client verstuurt zijn
requests server-side en heeft geen CORS nodig.

```{admonition} Opmerking
:class: warning

Dit is een Work in progress. De specificatie en implementatie kunnen nog wijzigen.
```

## Proeftuin

Op de [proeftuin](../aansluiten/omgevingen.md) sturen discovery, de JWK-set,
de RAR-schema's en de backchannel-endpoints de volgende CORS-headers mee:

| Header | Waarde |
| --- | --- |
| `Access-Control-Allow-Origin` | De `Origin` van de request |
| `Access-Control-Expose-Headers` | `Date` |

Een preflight-request (`OPTIONS`) krijgt `200` met daarnaast:

| Header | Waarde |
| --- | --- |
| `Access-Control-Allow-Methods` | `HEAD, POST, GET, OPTIONS` |
| `Access-Control-Allow-Headers` | `Authorization, Content-Type` |
| `Access-Control-Max-Age` | `600` |

Het authorization endpoint is een browserredirect en valt niet onder CORS.
