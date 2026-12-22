# Wilsuitingsbewijs (WUB)

Een WUB is het bewijs voor een Gegevensuitwisselingspartner wat de VAD afgeeft dat een persoon een bepaalde wilsuiting heeft gedaan.

Zie het artefact [Wilsuitingsbewijs](../artefacten/wilsuitingsbewijs.md) voor de technische eigenschappen en claims.

## Totstandkoming

De VAD geeft een WUB af op basis van de [wilsuitingslijst](./wilsuitingslijst.md) van de persoon: één WUB per Gegevensuitwisselingspartner van iedere zorgaanbieder waarvoor de persoon toestemming heeft gegeven. Zie de [WUB aanvragen](../flows/wub-aanvragen.md) flow.

## Gebruik

Met een WUB bewijst de [VAD-Afnemer](./rollen-en-componenten.md#vad-afnemer) aan de [Gegevensuitwisselingspartner](./rollen-en-componenten.md#gegevensuitwisselingspartner) waarvoor de WUB is bestemd dat de persoon toestemming heeft gegeven voor een gegevensuitwisseling. Op basis daarvan krijgt de VAD-Afnemer toegang tot de gegevens bij die Gegevensuitwisselingspartner. Zie de [WUB inleveren](../flows/wub-inleveren.md) flow.

## Opslag en verwerking

Een WUB is maar kort geldig en kan maar één keer worden gebruikt. Bewaar de WUB daarom niet, maar vraag een nieuwe aan wanneer dat nodig is.
