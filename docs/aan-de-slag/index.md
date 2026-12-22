# Aan de slag

De [VAD](../begrippen/rollen-en-componenten.md#vad) authenticeert een burger
met [DigiD](https://www.digid.nl), legt de toestemming van de burger voor gegevensuitwisseling vast en
geeft daarvoor bewijzen af zodat de gegevensuitwisseling kan plaatsvinden. Dit gebeurt via OAuth 2.0 en OpenID Connect. De VAD
verwerkt zelf geen medische gegevens.

## Wat levert de integratie op

Na integratie heeft de applicatie:

- **een vaste identifier per gebruiker**, het
  [clientpseudoniem](../artefacten/niet-omkeerbaar-pseudoniem.md), waarmee een
  terugkerende burger wordt herkend zonder ooit het BSN te zien;
- **vastgelegde toestemming voor gegevensuitwisseling** van de burger voor gekozen
  [zorgaanbieders](../begrippen/zorgaanbiederselectie.md)
- **toegang tot gezondheidsgegevens** van de zorgaanbieders bij de
  [Gegevensuitwisselingspartners](../begrippen/rollen-en-componenten.md#gegevensuitwisselingspartner)
  waarvoor de burger toestemming heeft gegeven.

## Clientprofiel kiezen

Het [clientprofiel](../protocollen/protocolprofiel.md#vad-clientprofielen)
bepaalt hoe de client zich bij de VAD bewijst en wat bij de
[registratie](../aansluiten/clientregistratie.md) wordt aangeleverd. Het profiel
wordt vóór de registratie gekozen.

| | Public client | Confidential client |
| --- | --- | --- |
| Typische applicatie | Single Page Application of native mobiele applicatie | Traditionele server-side applicatie |
| Quickstart | [Quickstart: public client](quickstart-public-client.md) | [Quickstart: confidential client](quickstart-confidential-client.md) |

:::{important}
Een MedMij-deelnemer registreert zich bij de VAD als confidential client, tenzij
er speciale voorwaarden zijn waaronder een public client is toegestaan.
:::

:::{admonition} Tijdelijk: pre-productie
:class: note

Zolang de VAD actief in ontwikkeling is, is er nog een tijdelijke quickstart
voor pre-productie:

- **Testathon-dag client**: volgt de
  [confidential quickstart](quickstart-confidential-client.md) zonder
  mTLS-aliassen en mTLS-verbinding, of de
  [public quickstart](quickstart-public-client.md) zonder DPoP.
:::

## Na de quickstart

- Voor iedere [omgeving](../aansluiten/omgevingen.md) is een afzonderlijke
  clientregistratie nodig.
- De fout- en herstelpaden worden in pre-productie getest. Iedere
  [flow](../flows/index.md) beschrijft de foutscenario's.

```{toctree}
:maxdepth: 1
:hidden:

quickstart-public-client
quickstart-confidential-client
```
