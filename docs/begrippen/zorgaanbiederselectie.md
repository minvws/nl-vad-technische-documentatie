# Zorgaanbiederselectie

De zorgaanbiederselectie is een lijst van zorgaanbieders die door de burger zijn geselecteerd door middel van lokalisatie. Het dient als een voorstel van de [Wilsuitingslijst](./wilsuitingslijst.md) wat de [VAD-afnemer](./rollen-en-componenten.md#vad-afnemer) kan gebruiken.

Zie het artefact [Zorgaanbiederselectie](../artefacten/zorgaanbiederselectie.md) voor de technische eigenschappen.

## Totstandkoming

De term zorgaanbiederselectie duidt op het transportartefact waarvan de vulling op twee manieren tot stand kan komen:

- Handmatige lokalisatie: de burger zoekt in de applicatie van de [VAD-afnemer](./rollen-en-componenten.md#vad-afnemer) zelf de zorgaanbieders op die in de zorgaanbiederselectie moeten komen. De VAD-afnemer is er zelf verantwoordelijk voor om iedere gevonden zorgaanbieder te vertalen naar een [URA-nummer](./rollen-en-componenten.md#ura).
- Automatische lokalisatie *(nog niet beschikbaar)*: de zorgaanbieders worden automatisch gelokaliseerd door een [DVL](./rollen-en-componenten.md#dvl) en de burger kan deze lijst vervolgens gebruiken om een selectie te maken. Dit is toekomstig werk.

## Gebruik

De zorgaanbiederselectie wordt gebruikt als invoer voor de [create:v1](../flows/create.md) flow. De VAD gebruikt de aangeleverde zorgaanbiederselectie om het selectiescherm te tonen waarin de burger de definitieve selectie kan bevestigen. Op basis van deze definitieve selectie wordt de [Wilsuitingslijst](./wilsuitingslijst.md) gegenereerd en wordt deze teruggegeven aan de VAD-afnemer.

## Opslag en verwerking

Het staat de VAD-afnemer vrij om de zorgaanbiederselectie op te slaan, maar dit is niet verplicht. Na de [create:v1](../flows/create.md) flow ontvangt de VAD-afnemer per zorgaanbieder of de burger toestemming heeft gegeven. Gebruik die uitkomst om de definitieve selectie aan de burger te tonen, niet de opgeslagen zorgaanbiederselectie.
