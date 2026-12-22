# Versleuteld Persoons-ID (VPID)

## Totstandkoming

Het Versleuteld Persoons-ID (VPID) wordt gegenereerd door de PRS en bevat het versleutelde persoonsnummer wat bij een gebruiker hoort.

## Gebruik

Het VPID wordt gebruikt om een gebruiker op een veilige manier over een gebruiker te communiceren, zonder dat het persoonsnummer zelf wordt blootgesteld aan de tussenliggende partijen.

Het artefact is opgenomen in het uiteindelijk voor de DVA bestemde [wilsuitingsbewijs](../begrippen//wilsuitingsbewijs.md). Een client hoeft deze niet te interpreteren maar alleen door te geven aan de DVA.

## Sleutel voor de versleuteling

De PRS versleutelt het persoonsnummer voor de ontvanger in de claim
[`scope`](#claims) van het VPID. Welke ontvanger dat is, hangt af van de
[WUB-aanvraag](../flows/wub-aanvragen.md#invoer):

- `medmij:intermediary`: de hostname van de Gegevensuitwisselingspartner, zoals
  de client die opgeeft in `hosts`. De PRS gebruikt de publieke sleutel die bij
  de PRS voor die hostname is geregistreerd. Die hostname moet bij de PRS
  geregistreerd zijn, of er moet een wildcardsleutel beschikbaar zijn.
- `medmij:direct` en een
  [formencoded request](../flows/wub-aanvragen.md#formencoded-request): het
  OIN van de zorgaanbieder waarvoor de WUB wordt aangevraagd.

De VAD haalt de zorgaanbieder uit de [wilsuitingslijst](wilsuitingslijst.md).

Is er voor de hostname geen eigen sleutel en ook geen wildcardsleutel, dan
weigert de PRS. Bij een JSON-request krijgt dat object in de response
`error: "prs_refused_request"`; bij een formencoded request mislukt de hele
request. Zie [Response en opslag](../flows/wub-aanvragen.md#response-en-opslag).

De zorgaanbieder, of een gemachtigde leverancier, registreert de
Gegevensuitwisselingspartners op basis van hostname bij de PRS. De PRS
versleutelt het persoonsnummer met de publieke sleutel uit het certificaat dat
bij die hostname hoort. Zie
[Koppeling met PRS](../interne-werking/prs-koppeling.md#meerdere-dvas-per-zorgaanbieder)
voor de registratie en de interactie tussen de VAD en de PRS.

## Eigenschappen

Het VPID is de `sub` van het [wilsuitingsbewijs](wilsuitingsbewijs.md#claims): een
compact JWE met vijf door punten gescheiden delen. De PRS maakt het voor de
zorgaanbieder in `aud` en versleutelt het voor de Gegevensuitwisselingspartner
met de hostname of het OIN in `scope`. Die ontsleutelt het met de eigen private key. Zie
voor het ontsleutelen en de controles die de ontvanger uitvoert
[JWE ontvangen en controleren](https://minvws.github.io/gfmodules-technische-documentatie/latest/integration/prs/#jwe-contract)
in de PRS-documentatie.

### Header

De beschermde header bevat:

| Header | Waarde |
| --- | --- |
| `alg` | `RSA-OAEP` |
| `enc` | `A256GCM` |
| `cty` | `application/json` |
| `kid` | De `kid` van de geregistreerde publieke ontvangstsleutel. |

### Claims

Het ontsleutelde JSON-object bevat de volgende claims:

| Claim | Betekenis |
| --- | --- |
| `subject` | `NL:bsn:<waarde>`. |
| `aud` | Ontvanger als `oin:<oin>`. In een WUB is dit het OIN van de zorgaanbieder waarvoor de WUB is uitgegeven. |
| `scope` | Hostname van de Gegevensuitwisselingspartner waarvoor het VPID is bedoeld. Bij een WUB voor `medmij:direct` of uit een formencoded request: het OIN van de zorgaanbieder. |
| `version` | Payloadformaat `"1.1"`. Dit is geen berekeningssleutelversie. |
| `iat` | Uitgiftetijd als Unix-timestamp in seconden. |
| `exp` | Vervaltijd, 300 seconden na `iat`. |

### Voorbeeld

Voorbeeld van het ontsleutelde object in een WUB:

```json
{
  "subject": "NL:bsn:999990019",
  "aud": "oin:00000099000000001000",
  "scope": "dva.example.nl",
  "version": "1.1",
  "iat": 1775746800,
  "exp": 1775747100
}
```
