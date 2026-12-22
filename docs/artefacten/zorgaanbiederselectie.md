# Zorgaanbiederselectie (care_providers)

## Totstandkoming

De client stelt de [zorgaanbiederselectie](../begrippen/zorgaanbiederselectie.md)
samen na lokalisatie en stuurt deze mee in de [create:v1](../flows/create.md)-flow,
in het veld `care_providers` van de [`authorization_details`](../protocollen/rar.md).

## Gebruik

De VAD toont de zorgaanbieders uit `care_providers` op het selectiescherm. De
burger bevestigt daar de definitieve selectie; de uitkomst staat in de
[wilsuitingslijst](wilsuitingslijst.md).

## Eigenschappen

- `care_providers` is een lijst met ten minste één zorgaanbieder.
- Iedere zorgaanbieder is een identifier met een `system` en een `value`.
- `system` is de URL van het codesysteem. Voor een
  [URA-nummer](../begrippen/rollen-en-componenten.md#ura) is dat
  `http://fhir.nl/fhir/NamingSystem/ura`.

Het voorbeeld hieronder is indicatief; het `create:v1`-schema uit
[discovery](../discovery/gebruik.md) is leidend.

```json
[
  {"system": "http://fhir.nl/fhir/NamingSystem/ura", "value": "<ura-zorgaanbieder-1>"},
  {"system": "http://fhir.nl/fhir/NamingSystem/ura", "value": "<ura-zorgaanbieder-2>"}
]
```

Zie [create](../flows/create.md#invoer) voor de plaats van `care_providers` in
de `authorization_details`.
