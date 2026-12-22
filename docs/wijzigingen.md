# Wijzigingen per VAD-versie

Wijzigingen in het gedrag van de VAD die een VAD-Afnemer kan merken, per
release. Nieuwe versies staan bovenaan.

## VAD v2.5.0

Op de proeftuin vanaf: 26 november 2026.

### Nieuw

- [WUB aanvragen](flows/wub-aanvragen.md#json-request) accepteert een
  JSON-request (`Content-Type: application/json`). Daarin geeft de client per
  zorgaanbieder `providers` op, met `type` `medmij:intermediary` (een WUB per
  opgegeven hostname van een Gegevensuitwisselingspartner) of `medmij:direct`
  (een WUB voor de zorgaanbieder zelf).
- De [response op een JSON-request](flows/wub-aanvragen.md#response-op-een-json-request)
  bevat per WUB `provider` (`type`, `identifier`, `host`). Kan de VAD één WUB
  niet uitgeven, dan geeft hij de overige wel uit en bevat het object `error`
  (`prs_refused_request` of `prs_failure`) in plaats van `proof_of_consent`.

### Gewijzigd

Voor een VAD-Afnemer die de formencoded request van v2.4.1 gebruikt, blijven
request en response gelijk, met de volgende uitzonderingen:

| Wat | Tot en met v2.4.1 | Vanaf v2.5.0 | Actie |
| --- | --- | --- | --- |
| Formbody met andere velden dan `list_of_consent` | Velden genegeerd | `400 invalid_request` | Stuur alleen `list_of_consent`. |
| `Content-Type: multipart/form-data` | Geaccepteerd | `415` | Gebruik `application/x-www-form-urlencoded`. |
| Claim [`aud`](artefacten/wilsuitingsbewijs.md#claims) in de WUB | URA-nummer van de zorgaanbieder | OIN van de zorgaanbieder | Geen, als de client de WUB alleen ongewijzigd doorgeeft. Gebruik je `aud` om het token endpoint in de ZAL op te zoeken, zoals eerder in deze handleiding stond, gebruik dan `identifier` uit de response; zie [WUB inleveren](flows/wub-inleveren.md). |

### Uitfasering

- Het [formencoded request](flows/wub-aanvragen.md#formencoded-request) van
  WUB aanvragen is bevroren op het contract van v2.4.1 en wordt uitgefaseerd.
  De einddatum volgt.

### Bekende afwijkingen

- De VAD geeft foutresponses alleen als JSON bij exact
  `Accept: application/json`, zonder andere mediatypes of parameters. Bij elke
  andere waarde, ook `application/json, */*`, krijgt de client een HTML-pagina.
  De `415` van WUB aanvragen heeft niet de vorm van een OAuth-fout. Zie
  [Foutscenario's](flows/wub-aanvragen.md#foutscenarios-en-herstel).
- Er is nog geen DPoP en geen mTLS (vad#600). Access tokens zijn niet aan de
  client gebonden en hebben `token_type: Bearer`; stuur ze als
  `Authorization: Bearer <access-token>`. Een `Authorization: DPoP …`-header
  geeft `401 invalid_token`.
- `client_id` in `minvws:vad` van de WUB is de client-id uit de registratie en
  nog niet de hostname van de VAD-Afnemer (vad#654). Zie
  [WUB](artefacten/wilsuitingsbewijs.md#eigenschappen).
