# Certificaten en mTLS

Confidential clients gebruiken mTLS op alle backchannel-endpoints met een
PKIO-certificaat. Hetzelfde PKIoverheid-certificaat wordt voor alle verschillende
backchannel-endpoints gebruikt. De mTLS-URL’s worden via de `mtls_endpoint_aliases`
key in de [Discovery metadata](../discovery/index.md) beschikbaar gesteld.

Public clients gebruiken geen mTLS. Voor deze clients zijn de backchannel-endpoints
bereikbaar via standaard HTTPS zonder clientcertificaat.

## Certificaateisen

Voor het connectie-certificaat van een confidential client volgt de VAD de MedMij-eisen
[core.tls.307 en core.tls.311](https://afsprakenstelsel.medmij.nl/asverplicht/mmverplicht/verantwoordelijkheden-core).

| Onderdeel | Eis |
| --- | --- |
| Certificaattype | PKIoverheid-services-servercertificaat (private machine-to-machine) |
| G1-root | Staat der Nederlanden Private Root CA - G1 |
| G4-root | Staat der Nederlanden - G4 Root Priv G-TLS - 2024 |
| Vertrouwensanker | Root CA, niet uitsluitend een intermediate CA |
| Maximale geldigheid | 3 jaar, begrensd door de geldigheid van de hiërarchie |

Een certificaat dat aan deze eisen voldoet, mag ook worden gebruikt voor de
[uitwisseling met een Gegevensuitwisselingspartner](#uitwisseling-met-een-gegevensuitwisselingspartner).
Dit is niet verplicht.

## Uitwisseling met een Gegevensuitwisselingspartner

De uitwisseling tussen een VAD-Afnemer en een
[Gegevensuitwisselingspartner](../begrippen/rollen-en-componenten.md#gegevensuitwisselingspartner),
zoals het [inleveren van een WUB](../flows/wub-inleveren.md), valt (wanneer dit [DVP's](../begrippen/rollen-en-componenten.md#dvp) en [DVA's](../begrippen/rollen-en-componenten.md#dva) betreft) onder het
[MedMij-afsprakenstelsel](https://afsprakenstelsel.medmij.nl/asverplicht/mmverplicht/verantwoordelijkheden-core).
Daarvoor gelden de MedMij-eisen, los van het VAD-clientprofiel:

- **Endpoints:** de VAD-Afnemer vindt de endpoints van de gegevensdiensten van een zorgaanbieder via de [Aanbiederslijst](https://afsprakenstelsel.medmij.nl/asverplicht/mmverplicht/opvragen-aanbiederslijst) (ZAL).
- **Certificaten en TLS:** backchannelverkeer gebruikt altijd tweezijdige TLS-authenticatie met PKIoverheid-certificaten. Zie de sectie *TLS en certificaten* in [Verantwoordelijkheden core](https://afsprakenstelsel.medmij.nl/asverplicht/mmverplicht/verantwoordelijkheden-core).
- **Whitelist:** beide partijen controleren of de hostname van de andere partij op de MedMij-[Whitelist](https://afsprakenstelsel.medmij.nl/asverplicht/mmverplicht/opvragen-whitelist) staat.

Het MedMij-afsprakenstelsel is hierin leidend.
