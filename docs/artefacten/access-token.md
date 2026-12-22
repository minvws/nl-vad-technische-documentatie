# Access Token

## Totstandkoming

De VAD geeft een nieuw access token uit na elke geslaagde RAR-flow ([login:v1](../flows/login), [create:v1](../flows/create) en [confirm:v1](../flows/confirm)) en bij [sessie verlengen](../flows/sessie-verlengen.md). Een nieuw access token vervangt het vorige. Het access token is een [JWT](https://datatracker.ietf.org/doc/html/rfc7519) die de VAD voor zichzelf versleutelt (een [JWE](https://datatracker.ietf.org/doc/html/rfc7516)), en bevat de claims die nodig zijn voor de VAD om de client te autoriseren bij het uitvoeren van backchannel requests. Behandel het access token als opaak.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

Op de proeftuin blijft het vorige access token geldig nadat de VAD een nieuw heeft
uitgegeven. Gebruik altijd het laatst ontvangen access token.
:::

## Gebruik

Het access token wordt vooralsnog alleen gebruikt bij [WUB aanvragen](../flows/wub-aanvragen.md) en [uitloggen](../flows/logout.md), en is verbonden aan de [VAD-Sessie](../begrippen/vad-sessie.md). Andere backchannel requests, zoals naar het PAR- en token endpoint, gebruiken geen access token.

## Eigenschappen

Het Access Token bevat de claims die nodig zijn voor de VAD om de client te autoriseren bij het uitvoeren van backchannel requests. Het is session-bound en gekoppeld aan de [VAD-Sessie](../begrippen/vad-sessie.md).
Het is een kortlevend token wat de verlengingsduur van de VAD-sessie als levensduur heeft.
Na het verlopen van de VAD-sessie of na [uitloggen](../flows/logout.md) is het access token niet meer bruikbaar.

Er kan op basis van een geldig [Refresh Token](refresh-token.md) een nieuw access token worden verkregen zonder dat de gebruiker opnieuw hoeft in te loggen.
