```{admonition} Wat werkt op de proeftuin
:class: warning

Deze versie van de handleiding beschrijft **VAD v2.5.0** op de
[proeftuin](/aansluiten/omgevingen.md) (`https://vad.proeftuin.irealisatie.nl`).
Zie [Wijzigingen](/wijzigingen.md) voor wat er per versie verandert. De
testomgeving draait nog VAD v2.3.0-RC1 en wijkt verder af; gebruik de
proeftuin.

De proeftuin ondersteunt:

- de flows [login](/flows/login.md), [create](/flows/create.md),
  [confirm](/flows/confirm.md), [sessie verlengen](/flows/sessie-verlengen.md),
  [WUB aanvragen](/flows/wub-aanvragen.md), [WUB inleveren](/flows/wub-inleveren.md)
  en [uitloggen](/flows/logout.md); een aantal flows heeft nog
  [tijdelijke afwijkingen](/flows/create.md#invoer), gemarkeerd als
  *Tijdelijk: testathon-dag*;
- clientauthenticatie `none`: de client stuurt alleen `client_id` mee, zonder
  clientcertificaat of DPoP-proof. Access tokens hebben `token_type: Bearer`.

Nog niet beschikbaar: DPoP, mTLS (`mtls_endpoint_aliases`) en de gecombineerde
flows login + confirm en create + confirm. Gebruik de endpoints zonder mTLS uit
discovery en sla de DPoP- en mTLS-stappen in de voorbeelden over.

Stuur bij backchannel-requests exact de header `Accept: application/json` mee,
zonder andere mediatypes of parameters. Bij elke andere waarde, ook
`application/json, */*`, geeft de VAD foutresponses als HTML-pagina in plaats
van als JSON.
```
