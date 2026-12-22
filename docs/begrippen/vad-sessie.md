# VAD-sessie en tokens

Na succesvolle authenticatie middels een [login flow](../flows/login) ontstaat één centrale VAD-sessie. Deze sessie wordt tweeledig gerepresenteerd: een session-bound access token voor backchannel verkeer en een browser cookie voor frontchannel verkeer.

## Begrippen

| Artefact | Functie |
| --- | --- |
| VAD-sessie | Centrale authenticatiesessie bij de VAD. |
| Browser cookie | User-agent sessie-representatie van de VAD-sessie. |
| [Access token](../artefacten/access-token.md) | Backchannel representatie van de VAD-sessie. |
| [Refresh token](../artefacten/refresh-token.md) | Verkrijgt een nieuw access token via de sessie-verlengen-flow. |
| [ID-token](../artefacten/id-token.md) | OIDC-claims over de geauthenticeerde gebruiker. |
| Authorization code | Eenmalige autorisatie-grant tussen browserredirect en tokenrequest. |

## Relaties

```{mermaid}
graph TD
    A[Access token] --> M[VAD-sessie]
    B[Browser cookie] --> M[VAD-sessie]
    C[WUL] --> M[VAD-sessie]
```

## Levenscyclus

De VAD-sessie is na totstandkoming 15 minuten geldig. De sessie mag verlengd worden zolang de gebruiker actief is in de VAD-Afnemer.
De sessie kan backchannel verlengd worden via de [sessie-verlengen flow](../flows/sessie-verlengen).

Hiervoor bepaalt de client of de gebruiker nog actief is en roept alleen dan de
sessie-verlengen-flow aan. De sessie-TTL wordt verlengd door een geslaagde refresh.

Een geslaagde refresh verlengt de resterende sessieduur tot maximaal 15 minuten
vanaf het moment van verlengen, begrensd door een totale levensduur van 4 uur.

Er geldt geen maximumaantal verlengingen. Na 4 uur moet de gebruiker altijd
opnieuw inloggen. Een verlopen sessie kan niet met een refresh token opnieuw
actief worden gemaakt. De browsercookie wordt bij deze backchannel request
niet vernieuwd. Dat hoeft ook niet: de VAD zet de verlooptijd van de cookie op
het einde van de sessie, 4 uur na het inloggen.

De client beëindigt de sessie actief met de flow [uitloggen](../flows/logout.md), bijvoorbeeld wanneer de burger in de applicatie uitlogt.

Een geslaagde [login:v1](../flows/login)-, [create:v1](../flows/create)- of
[confirm:v1](../flows/confirm)-flow geeft een nieuw access token en een nieuw
refresh token uit. De client vervangt de eerder opgeslagen tokens nadat de
nieuwe tokenresponse succesvol is verwerkt. Create en confirm geven geen
ID-token uit.

Een geslaagde refresh retourneert altijd een geldig refresh token. Dit kan een
nieuw token zijn of hetzelfde token dat is meegestuurd. De client slaat alle
ontvangen tokens op en gebruikt die voor de volgende requests. Volledige refresh-tokenrotatie en
de bijbehorende regels voor hergebruik worden later toegevoegd.
