# Clientregistratie

Clientregistratie voor een [VAD-afnemer](../begrippen/rollen-en-componenten.md#vad-afnemer)
vindt handmatig plaats door een functioneel beheerder van de VAD. Een
functioneel beheerder voert de registratie uit op basis van informatie van de
afnemer. Na de registratie ontvangt de afnemer de `client_id`.

Er dient zowel een organisatie als een client te worden geregistreerd. De
client wordt gekoppeld aan de organisatie.

## Gegevens aanleveren

De onderstaande gegevens moeten minimaal worden aangeleverd.

### Organisatie

:::{note}
Indien een organisatie al geregistreerd is, hoeft deze niet opnieuw te worden
geregistreerd.
:::

| Gegeven | Eis |
| --- | --- |
| Officiële naam van de organisatie | — |
| Naam van de hoofdcontactpersoon | — |
| E-mailadres van de hoofdcontactpersoon | — |
| KvK-nummer | Exact acht cijfers |

### Client

| Gegeven | Eis |
| --- | --- |
| Organisatie | De naam van de organisatie waaraan de client gekoppeld moet worden |
| Redirect URL | Minimaal één volledige redirect URL. Redirect URL’s moeten geldig en onderling uniek zijn, mogen geen wildcards bevatten, en `http://`-redirect URL’s zijn niet toegestaan. Custom URI-schemes, bijvoorbeeld voor native mobiele applicaties, zijn toegestaan. |
| Hostname | De hostname waaronder de client draait. Voor een confidential client is dit een `san_dns` uit het geregistreerde X509-certificaat. De VAD neemt deze hostname op als `client_id` in het [wilsuitingsbewijs](../artefacten/wilsuitingsbewijs.md#claims). Op de proeftuin is dit nog niet zo; zie de [afwijkingen in de WUB](../artefacten/wilsuitingsbewijs.md#eigenschappen). |

:::{admonition} Tijdelijk: testathon-dag
:class: warning

Voor de testathon-dag zijn op de proeftuin tijdelijk ook `http://`- en
`localhost`-redirect-URL’s toegestaan, bijvoorbeeld
`http://localhost:3000/callback`.
:::
