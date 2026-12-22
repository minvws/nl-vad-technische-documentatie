# Discovery gebruiken

Discovery is het startpunt van een integratie. De [VAD-afnemer](../begrippen/rollen-en-componenten.md#vad-afnemer) gebruikt het
document om per omgeving de juiste endpoints, mogelijkheden en schema’s te
vinden. Neem deze gegevens niet over uit voorbeelden of uit vaste configuratie.

## Stap 1: bepaal de issuer

Configureer voor iedere omgeving de issuer van de VAD. Een issuer is de vaste
identiteit van de VAD, bijvoorbeeld:

```text
https://vad.example.nl
```

Gebruik de issuer alleen als vertrekpunt voor discovery. De overige URL’s leid
je niet zelf af uit de hostnaam of uit een URL-conventie.

## Stap 2: haal discovery op

Haal het document op via de standaardlocatie onder de issuer:

```http
GET /.well-known/openid-configuration HTTP/1.1
Host: vad.example.nl
Accept: application/json
```

## Stap 3: controleer het document

Controleer voordat je gegevens uit het document gebruikt dat het document:

1. de HTTP-response status 200 en content-type `application/json` heeft;
2. de property `issuer` aanwezig is;
3. de waarde van `issuer` exact gelijk is aan de geconfigureerde issuer;
4. de benodigde properties voor de gekozen flow aanwezig zijn.

Gebruik het document niet wanneer de issuer ontbreekt of niet overeenkomt.
Gebruik in dat geval ook geen endpoints uit het document.

## Stap 4: gebruik de gepubliceerde properties

Gebruik de properties om de volgende onderdelen van de flow te configureren:

| Property | Gebruik in de flow |
| --- | --- |
| `pushed_authorization_request_endpoint` | PAR-request versturen. |
| `authorization_endpoint` | Browser naar de VAD sturen. |
| `token_endpoint` | Authorization code of refresh token inwisselen. |
| `jwks_uri` | Publieke sleutels ophalen voor ID-tokenvalidatie. |
| `grant_types_supported` | Controleren of `refresh_token` wordt ondersteund voor [sessie verlengen](../flows/sessie-verlengen.md). |
| `dpop_signing_alg_values_supported` | Voor public clients het signingalgoritme voor DPoP kiezen. |
| `require_pushed_authorization_requests` | Bepalen of PAR verplicht is. |
| `authorization_details_types_supported` | Controleren welk RAR-type gebruikt mag worden. |

Een fragment van zo’n document kan er als volgt uitzien:

```json
{
  "authorization_endpoint": "https://vad.example.nl/authorize",
  "token_endpoint": "https://vad.example.nl/accesstoken",
  "pushed_authorization_request_endpoint": "https://vad.example.nl/par",
  "require_pushed_authorization_requests": true,
  "jwks_uri": "https://vad.example.nl/.well-known/openid-configuration/jwks.json"
}
```

Gebruik bijvoorbeeld de waarde van `token_endpoint` voor de tokenrequest. Zet
zelf geen `/accesstoken` achter de issuer en gebruik geen URL uit dit voorbeeld in
een andere omgeving.

## Stap 5: valideer RAR-requests tegen het schema voor verzending

Kies het RAR-type uit `authorization_details_types_supported`. Zoek vervolgens
in `authorization_details_schemas` het object met hetzelfde `type`; de
schema-link staat in `schema_endpoint`.
Valideer de `authorization_details` in uw request tegen die in het met het RAR-type overeenkomende gepubliceerde schema.

Reconstrueer de RAR-velden niet zelf op basis van een voorbeeld of een andere
omgeving.

Een public client controleert dat het DPoP-algoritme uit het
[cryptografieprofiel](../cryptografieprofiel/index.md#dpop) voorkomt in
`dpop_signing_alg_values_supported` en gebruikt geen mTLS-alias. Een confidential client gebruikt geen DPoP en
volgt stap 6.

## Stap 6: gebruik mTLS voor confidential clients

Een confidential client gebruikt voor geauthenticeerd backchannelverkeer
verplicht de mTLS-aliassen uit `mtls_endpoint_aliases`:

```json
{
    "token_endpoint": "https://mtls.vad.example.nl/accesstoken",
    "pushed_authorization_request_endpoint": "https://mtls.vad.example.nl/par",
    "proof_of_consent_endpoint": "https://mtls.vad.example.nl/wilsuitingsbewijzen",
    "vad_logout_endpoint": "https://mtls.vad.example.nl/logout"
}
```

In dit voorbeeld gebruikt de client de mTLS-URL voor tokenrequests en PAR.
Ontbreekt een benodigde mTLS-alias, stop dan de flow. Gebruik van het
public-clientprofiel vereist een public-clientregistratie. Een public client
gebruikt de mTLS-aliassen niet.
