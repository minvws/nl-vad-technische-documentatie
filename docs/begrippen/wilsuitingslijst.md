# Wilsuitingslijst (WUL)

Een WUL is de door de burger in de VAD bevestigde selectie van zorgaanbieders waarvoor de burger toestemming geeft.

Zie het artefact [Wilsuitingslijst](../artefacten/wilsuitingslijst.md) voor de technische eigenschappen.

## Kenmerken

- Hoort bij één burger en één [VAD-Afnemer](./rollen-en-componenten.md#vad-afnemer).
- Vertegenwoordigt de selectie zoals de burger die in de VAD heeft bevestigd.
- Dient als basis voor het aanvragen van een [wilsuitingsbewijs (WUB)](./wilsuitingsbewijs.md).
- Is bruikbaar binnen de actieve [VAD-sessie](./vad-sessie.md), en kan in een latere sessie opnieuw worden bevestigd met [confirm:v1](../flows/confirm.md), bijvoorbeeld via login + confirm.
- Kan bij [confirm:v1](../flows/confirm.md) worden gebruikt om de eerder gemaakte selectie vooraf in te vullen.

## Totstandkoming

De burger bevestigt in de VAD een selectie van zorgaanbieders. Dat gebeurt in de flows:

- [create:v1](../flows/create.md): op basis van een [zorgaanbiederselectie](./zorgaanbiederselectie.md) uit de VAD-Afnemer;
- [confirm:v1](../flows/confirm.md): bevestigen of deselecteren van bestaande keuzes.

## Gebruik

De VAD-Afnemer gebruikt de WUL om bij de VAD wilsuitingsbewijzen aan te vragen via de [WUB aanvragen](../flows/wub-aanvragen.md) flow, en om bestaande keuzes later te laten bevestigen of aanpassen via de [confirm:v1](../flows/confirm.md) flow. Elke wijziging in de selectie, en ook elke bevestiging, levert een nieuwe WUL op.

## Opslag en verwerking

De VAD-Afnemer bewaart de meest recente WUL van de burger, zodat deze bij volgende flows kan worden meegestuurd.
