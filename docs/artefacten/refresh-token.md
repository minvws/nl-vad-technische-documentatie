# Refresh Token

## Totstandkoming

De VAD geeft een nieuw refresh token uit na elke geslaagde RAR-flow ([login:v1](../flows/login), [create:v1](../flows/create) en [confirm:v1](../flows/confirm)). Een nieuw refresh token vervangt het vorige.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

Op de proeftuin blijft het vorige refresh token geldig nadat de VAD een nieuw heeft
uitgegeven. Gebruik altijd het laatst ontvangen refresh token.
:::


## Gebruik

Het Refresh Token wordt gebruikt om een nieuw access token te verkrijgen zonder dat de gebruiker opnieuw hoeft in te loggen.
Dit gebeurt via de [sessie-verlengen-flow](../flows/sessie-verlengen.md): een backchannel request naar de VAD, waarbij het refresh token wordt meegezonden.

## Eigenschappen

- Een geslaagde refresh retourneert altijd een geldig refresh token. Dit kan een nieuw token zijn of hetzelfde token dat is meegestuurd. De client slaat alle ontvangen tokens op, het access token én het refresh token, en gebruikt die voor de volgende requests. Volledige refresh-tokenrotatie en regels voor hergebruik worden later toegevoegd.
- Het Refresh Token is gebonden aan de [VAD-Sessie](../begrippen/vad-sessie.md). Het token is niet meer bruikbaar na het verlopen van de VAD-sessie of na [uitloggen](../flows/logout.md).
