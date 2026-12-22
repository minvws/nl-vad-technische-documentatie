# Wilsuitingsbewijs (proof_of_consent)

## Totstandkoming

Het [wilsuitingsbewijs (WUB)](../begrippen/wilsuitingsbewijs.md) wordt door de
VAD uitgegeven aan de client via de [WUB aanvragen](../flows/wub-aanvragen.md)
flow, in het veld `proof_of_consent`. De client bepaalt in de request voor
welke ontvangers de VAD een WUB maakt, voor zorgaanbieders met toestemming op
de [wilsuitingslijst](../begrippen/wilsuitingslijst.md):

- `medmij:intermediary`: één WUB per opgegeven hostname van een
  Gegevensuitwisselingspartner van die zorgaanbieder.
- `medmij:direct`, en het [formencoded request](../flows/wub-aanvragen.md#formencoded-request):
  één WUB voor de zorgaanbieder zelf.

Iedere WUB bevat een [Versleuteld Persoons-ID (VPID)](versleuteld-persoonsid.md)
dat de VAD via de [PRS](../begrippen/rollen-en-componenten.md#prs) laat
genereren, versleuteld voor de Gegevensuitwisselingspartner waarvoor de WUB is
bestemd. Een WUB bevat alle handelingen waarvoor de burger bij die
zorgaanbieder toestemming heeft gegeven.

## Gebruik

De client levert de WUB als JWT bearer grant
([RFC 7523](https://www.rfc-editor.org/rfc/rfc7523.html)) in bij het token
endpoint van de
[Gegevensuitwisselingspartner](../begrippen/rollen-en-componenten.md) waarvoor
de WUB is bestemd, via de [WUB inleveren](../flows/wub-inleveren.md) flow. De Gegevensuitwisselingspartner valideert de WUB en geeft een eigen
access token uit.

## Eigenschappen

De WUB is een door de VAD ondertekende JWS. De Gegevensuitwisselingspartner
controleert de signatuur met de [JWK-set](../discovery/index.md#discovery-keys)
van de VAD. De VAD-Afnemer hoeft de WUB niet te interpreteren: de ontvanger
staat ook in `provider` van de response van
[WUB aanvragen](../flows/wub-aanvragen.md#response-en-opslag). De VAD-Afnemer geeft de WUB altijd ongewijzigd
door.

De WUB is kortlevend en eenmalig te gebruiken. Sla de WUB niet langdurig op;
vraag een nieuwe WUB aan als deze is verlopen of al is gebruikt. Een
ingetrokken toestemming blijft voor een al uitgegeven WUB maximaal 5 minuten
bruikbaar.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

De WUB van de proeftuin wijkt af van de onderstaande beschrijving:

- `client_id` in `minvws:vad` is de client-id uit de registratie en niet de
  hostname van de VAD-Afnemer. (WIP vad#654)
:::

### Header

| Header | Inhoud |
| --- | --- |
| `alg` | `RS256`. De Gegevensuitwisselingspartner ondersteunt in elk geval `RS256`. |
| `typ` | `consent-proof+jwt`. Hiermee is een WUB te onderscheiden van andere JWT's van de VAD, zoals het [ID-token](id-token.md). |
| `kid` | De sleutel uit de [JWK-set](../discovery/index.md#discovery-keys) van de VAD waarmee de WUB is ondertekend. |
| `x5t` | Thumbprint van het certificaat bij de sleutel waarmee de WUB is ondertekend ([RFC 7515 §4.1.7](https://www.rfc-editor.org/rfc/rfc7515.html#section-4.1.7)). Alleen informatief: de Gegevensuitwisselingspartner haalt de sleutel via `kid` uit de JWK-set. |

### Claims

Alle claims zijn verplicht, tenzij anders vermeld.

| Claim | Inhoud |
| --- | --- |
| `iss` | De issuer van de VAD zoals in de [discovery](../discovery/index.md) opgenomen. |
| `sub` | Het [Versleuteld Persoons-ID (VPID)](versleuteld-persoonsid.md): het BSN van de burger, door de PRS versleuteld voor de Gegevensuitwisselingspartner in `aud`. Zie [Eigenschappen van het VPID](versleuteld-persoonsid.md#eigenschappen) voor de inhoud en een voorbeeld. |
| `aud` | De ontvanger van de WUB. Bij `medmij:intermediary`: de hostname van de Gegevensuitwisselingspartner, gelijk aan `provider.host` in de response. Bij `medmij:direct` en bij een formencoded request: het OIN van de zorgaanbieder. Zie [Invoer van WUB aanvragen](../flows/wub-aanvragen.md#invoer). Tot en met VAD v2.4.1 was dit het URA-nummer van de zorgaanbieder. |
| `iat` | Tijdstip van uitgifte. |
| `exp` | Einde van de geldigheid: maximaal 300 seconden (5 minuten) na `iat`, gelijk aan de geldigheid van het [VPID](versleuteld-persoonsid.md#claims) in `sub`. |
| `jti` | Unieke identifier van de WUB, waarmee de Gegevensuitwisselingspartner hergebruik detecteert. |
| `auth_time` | Tijdstip waarop de burger zich bij de VAD heeft geauthenticeerd |
| `acr` | Het betrouwbaarheidsniveau van de authenticatie als eIDAS-niveau: `http://eidas.europa.eu/LoA/low`, `http://eidas.europa.eu/LoA/substantial` of `http://eidas.europa.eu/LoA/high`. De VAD leidt het niveau af uit de `AuthnContextClassRef` in de [SAML Artifact Response](saml-artifact-response.md) van TVS. |
| `minvws:vad` | Object met de VAD-specifieke claims hieronder. |

#### Claims in `minvws:vad`

| Claim | Inhoud |
| --- | --- |
| `provider` | De zorgaanbieder als identifier met `system` en `value`, zoals in de [zorgaanbiederselectie (`care_providers`)](zorgaanbiederselectie.md). |
| `actions` | Lijst van handelingen waarvoor de burger toestemming heeft gegeven: `retrieve` (Verzamelen) en/of `share` (Delen). Bevat ten minste één waarde. Voorlopig bevat `actions` altijd alleen `retrieve`; `share` volgt. Abonneren op notificaties komt later als waarde in deze lijst. |
| `consent_iat` | Tijdstip waarop de burger de wilsuitingslijst heeft bevestigd: de `iat` van de wilsuitingslijst. |
| `client_id` | De hostname van de VAD-Afnemer die de WUB heeft aangevraagd, gelijk aan de geregistreerde [hostname](../aansluiten/clientregistratie.md#gegevens-aanleveren) van de VAD-Afnemer. Nog niet geïmplementeerd, zie [Tijdelijk: testathon-dag](#eigenschappen). (WIP vad#654) |
| `authn_authority` | De identity provider zoals deze is teruggegeven uit TVS. |

### Voorbeeld

JOSE-header:

```json
{
  "typ": "consent-proof+jwt",
  "alg": "RS256",
  "kid": "<kid-uit-de-jwk-set>",
  "x5t": "<thumbprint-van-het-certificaat>"
}
```

Payload:

```json
{
  "iss": "https://vad.example.nl",
  "sub": "<VPID>",
  "aud": "dva.example.nl",
  "iat": 1775746800,
  "exp": 1775747100,
  "jti": "5b0e7c2a-9d41-4f6e-8a13-2c7d9e0f1b34",
  "auth_time": 1775746500,
  "acr": "http://eidas.europa.eu/LoA/substantial",
  "minvws:vad": {
    "provider": {
      "system": "http://fhir.nl/fhir/NamingSystem/ura",
      "value": "12345678"
    },
    "client_id": "pgo.example.nl",
    "actions": ["retrieve"],
    "consent_iat": 1775746770,
    "authn_authority": "https://idp.example.nl"
  }
}
```

## Validatie door de Gegevensuitwisselingspartner

De Gegevensuitwisselingspartner verwerkt de WUB als JWT bearer grant volgens
[RFC 7523 §3](https://www.rfc-editor.org/rfc/rfc7523.html#section-3), aangevuld
met de onderstaande controles. Een access token wordt alleen uitgegeven als
alle controles slagen. Anders volgt `invalid_grant`, of `invalid_client` als de
client niet overeenkomt.

1. **Authenticiteit**
   - `typ` is `consent-proof+jwt` en `alg` is een toegestaan algoritme. `none`
     en symmetrische algoritmen worden altijd geweigerd.
   - De signatuur van de WUB is geldig met een sleutel uit de
     [JWK-set](../discovery/index.md#discovery-keys) van de VAD. De sleutel
     wordt uitsluitend uit de JWK-set gehaald, nooit uit headers als `jku`,
     `x5u`, `jwk` of `x5c`.
   - `iss` is de VAD.
2. **Bestemming en geldigheid**
   - `aud` is de eigen hostname van deze Gegevensuitwisselingspartner, of bij
     een WUB voor de zorgaanbieder zelf het OIN van de zorgaanbieder waarvoor
     de Gegevensuitwisselingspartner optreedt.
   - `provider` is een zorgaanbieder waarvoor de Gegevensuitwisselingspartner
     optreedt.
   - `exp` is niet verstreken, met een clock skew van maximaal 60 seconden.
   - `iat` ligt niet meer dan 60 seconden in de toekomst, en `exp` min `iat` is
     niet groter dan 300 seconden.
   - `jti` is nog niet eerder gebruikt. De Gegevensuitwisselingspartner
     registreert `jti` ten minste tot `exp`.
3. **Autorisatie**
   - `client_id` komt overeen met een in het certificaat (CN of SAN) van de geauthenticeerde client van de
     mTLS-verbinding.
   - `sub` is te ontsleutelen met de private key van de
     Gegevensuitwisselingspartner en voldoet aan de controles uit de
     [PRS-documentatie](https://minvws.github.io/gfmodules-technische-documentatie/latest/integration/prs/#jwe-contract),
     onder meer op `aud`, `scope`, `version` en de tijdclaims. Het BSN bepaalt
     de burger voor wie het access token geldt.
   - `actions` dekt de toegang die wordt gevraagd.
   - `acr` is ten minste het betrouwbaarheidsniveau dat de
     Gegevensuitwisselingspartner voor deze gegevens vereist.
   - Het access token geeft geen ruimere toegang dan tot de gegevens van deze
     zorgaanbieder over deze burger, binnen de handelingen uit `actions`.
