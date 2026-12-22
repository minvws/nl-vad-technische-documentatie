# Flows

```{toctree}
:maxdepth: 1
:hidden:

login
create
confirm
wub-aanvragen
wub-inleveren
sessie-verlengen
logout
```

Een DVP doorloopt de flows meestal in deze volgorde: inloggen, de
wilsuitingslijst (WUL) aanmaken of bevestigen, wilsuitingsbewijzen (WUB's)
aanvragen en die inleveren bij de Gegevensuitwisselingspartner. Zie
[Artefacten](../artefacten/index.md) voor de betekenis van de in- en output.

Elke authorization request loopt via `POST /par`. De browser gaat
daarna alleen met `client_id` en `request_uri` naar het authorization endpoint.

```{include} ../_snippets/testomgeving.md
```

## Sessie

| Flow | Wat doet het | Input | Output |
| --- | --- | --- | --- |
| [Login](login.md) | Brengt een [VAD-sessie](../begrippen/vad-sessie.md) tot stand. | — | access token, refresh token, ID-token |
| [Sessie verlengen](sessie-verlengen.md) | Haalt een nieuw access token op zonder dat de gebruiker opnieuw inlogt. | refresh token | access token, refresh token |
| [Uitloggen](logout.md) | Beëindigt de VAD-sessie en maakt de tokens ongeldig. | access token | — |

## Wilsuitingslijst

| Flow | Wat doet het | Input | Output |
| --- | --- | --- | --- |
| [Create](create.md) | Maakt een nieuwe WUL met de gekozen zorgaanbieders. | zorgaanbieders | WUL, access token, refresh token |
| [Confirm](confirm.md) | Laat de gebruiker bestaande keuzes bevestigen of deselecteren. | WUL | WUL, access token, refresh token |
| Login + confirm *(nog niet beschikbaar)* | Stuurt de gebruiker na het inloggen direct naar het confirmscherm. | WUL | WUL, access token, refresh token, ID-token |
| Create + confirm *(nog niet beschikbaar)* | Zoals create, met de zorgaanbieders van de meegestuurde WUL al aangevinkt. | zorgaanbieders, WUL | WUL, access token, refresh token |

## Wilsuitingsbewijs

| Flow | Wat doet het | Input | Output |
| --- | --- | --- | --- |
| [WUB aanvragen](wub-aanvragen.md) | Wisselt de meest recente WUL in voor WUB's: bij een JSON-request één per gevraagde hostname of per zorgaanbieder met `medmij:direct`, bij een formencoded request één per zorgaanbieder met toestemming. | WUL, access token | WUB's |
| [WUB inleveren](wub-inleveren.md) | Levert een WUB als JWT bearer grant ([RFC 7523](https://www.rfc-editor.org/rfc/rfc7523)) in bij de Gegevensuitwisselingspartner. | WUB | access token van de Gegevensuitwisselingspartner |
