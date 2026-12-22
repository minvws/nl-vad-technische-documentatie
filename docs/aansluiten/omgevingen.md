# Omgevingen

## VAD-omgevingen

De VAD stelt drie omgevingen beschikbaar:

| Omgeving | `issuer` | Identity provider | OpenAPI-specificatie |
| --- | --- | --- | --- |
| Testomgeving (VAD v2.3.0-RC1) | `https://vad.test.mgo.irealisatie.nl` | Statische IdP-mock | [OpenAPI-specificatie](https://vad.test.mgo.irealisatie.nl/openapi.json) |
| Proeftuin (VAD v2.5.0) | `https://vad.proeftuin.irealisatie.nl` | Statische IdP-mock | [OpenAPI-specificatie](https://vad.proeftuin.irealisatie.nl/openapi.json) |
| Productie | N.t.b. | TVS productie | N.t.b. |

Voor iedere omgeving krijgt de afnemer een afzonderlijke clientregistratie. De test- en proeftuinomgeving gebruiken een statische IdP-mock in plaats van DigiD; een DVP heeft daarom geen eigen DigiD-aansluiting nodig.

:::{warning}
Gebruik nooit productiecredentials of productiecertificaten in preproductie.
:::
