# WUB inleveren (`use_proof_of_consent`)

## Doel

De client levert een [wilsuitingsbewijs (WUB)](../begrippen/wilsuitingsbewijs.md)
in bij het token endpoint van de
[Gegevensuitwisselingspartner](../begrippen/rollen-en-componenten.md) en
ontvangt daarvoor een access token van de Gegevensuitwisselingspartner. De WUB
is een JWT bearer grant volgens
[RFC 7523](https://www.rfc-editor.org/rfc/rfc7523.html). Dit gebeurt via een
backchannel request, zonder browserinteractie.

## Precondities

- De client heeft via [WUB aanvragen](wub-aanvragen.md) een geldige, nog niet gebruikte WUB ontvangen voor de betreffende Gegevensuitwisselingspartner.
- De client voldoet aan de MedMij-eisen voor uitwisseling met een Gegevensuitwisselingspartner. Zie [Uitwisseling met een Gegevensuitwisselingspartner](../aansluiten/certificaten-en-mtls.md#uitwisseling-met-een-gegevensuitwisselingspartner).

Deze flow valt onder het MedMij-afsprakenstelsel. De client gebruikt mTLS met
een PKIoverheid-certificaat en zoekt het token endpoint van de
Gegevensuitwisselingspartner op in de Aanbiederslijst (ZAL):

- WUB voor `medmij:intermediary`: het token endpoint waarvan de host gelijk is
  aan `provider.host` uit de response van
  [WUB aanvragen](wub-aanvragen.md#response-en-opslag). Die hostname staat ook
  in de claim [`aud`](../artefacten/wilsuitingsbewijs.md#claims) van de WUB.
- WUB voor `medmij:direct`, of uit een
  [formencoded request](wub-aanvragen.md#formencoded-request): het token
  endpoint van de zorgaanbieder uit `provider.identifier` of `identifier`.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

`client_id` in `minvws:vad` is nog de client-id uit de registratie en niet de
hostname van de VAD-Afnemer; vergelijk hem dus nog niet met het certificaat van
de mTLS-verbinding. (WIP vad#654) Zie de
[afwijkingen in de WUB](../artefacten/wilsuitingsbewijs.md#eigenschappen).
:::

## Invoer

Gebruik `POST` naar het token endpoint van de Gegevensuitwisselingspartner.
Gebruik `application/x-www-form-urlencoded` als `Content-Type`.

| Parameter | Inhoud en voorwaarden |
| --- | --- |
| `grant_type` | Verplicht. `urn:ietf:params:oauth:grant-type:jwt-bearer`. |
| `assertion` | Verplicht. De `proof_of_consent` (WUB) voor deze Gegevensuitwisselingspartner, volledig en ongewijzigd. |

```{admonition} Scope
:class: note

De toegestane handelingen staan als
[`actions`](../artefacten/wilsuitingsbewijs.md#claims) in de
ondertekende WUB. De tokenrequest bevat geen `scope`-parameter: een
losse parameter is door de client aan te passen, terwijl de
Gegevensuitwisselingspartner de toegestane rechten uitsluitend uit de WUB
afleidt.
```

De formbody bevat bijvoorbeeld:

```text
grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&
assertion=<wub_jws>
```

Encodeer de parameterwaarden als formwaarde.

## Uitvoer

De tokenresponse volgt
[RFC 6749 §5.1](https://www.rfc-editor.org/rfc/rfc6749.html#section-5.1).

| Gegeven | Inhoud |
| --- | --- |
| Access Token | Het access token van de Gegevensuitwisselingspartner. |

## Flow

```{mermaid}
sequenceDiagram
    autonumber

    participant DVP
    participant Gegevensuitwisselingspartner

    DVP->>Gegevensuitwisselingspartner: Tokenrequest (grant_type=jwt-bearer + assertion=WUB)
    Gegevensuitwisselingspartner->>Gegevensuitwisselingspartner: WUB valideren
    Gegevensuitwisselingspartner-->>DVP: Access token van de Gegevensuitwisselingspartner
```

1. De DVP stuurt de WUB als `assertion` met `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer` naar het token endpoint van de Gegevensuitwisselingspartner, zoals hierboven opgezocht in de ZAL.
2. De Gegevensuitwisselingspartner valideert de WUB op authenticiteit, bestemming en geldigheid, en autorisatie. Zie [Validatie door de Gegevensuitwisselingspartner](../artefacten/wilsuitingsbewijs.md#validatie-door-de-gegevensuitwisselingspartner).
3. De Gegevensuitwisselingspartner retourneert een access token aan de DVP.

Lever iedere WUB alleen in bij de Gegevensuitwisselingspartner waarvoor hij is
bestemd en gebruik iedere WUB eenmaal. Sla de WUB niet
langdurig op; vraag een nieuwe WUB aan als deze is verlopen of al is gebruikt.

## Foutscenario’s en herstel

Foutresponses volgen
[RFC 6749 §5.2](https://www.rfc-editor.org/rfc/rfc6749.html#section-5.2) en
[RFC 7523 §3.1](https://www.rfc-editor.org/rfc/rfc7523.html#section-3.1).

| Situatie | HTTP-status / `error` | Herstel |
| --- | --- | --- |
| Formbody onvolledig of ongeldig, bijvoorbeeld zonder `assertion` | `400` · `invalid_request` | Corrigeer de request. |
| WUB verlopen, al gebruikt, signatuur of `typ` ongeldig, bestemd voor een andere partij of `client_id` komt niet overeen met de client | `400` · `invalid_grant` | Vraag een nieuwe WUB aan via [WUB aanvragen](wub-aanvragen.md). |
| Clientauthenticatie mislukt | `401` · `invalid_client` | Controleer het PKIoverheid-certificaat en de MedMij-registratie van de client. |
| Technische serverfout | `5xx` · geen vaste foutcode | Herhaal de request later met dezelfde WUB, zolang deze niet is verlopen. |
