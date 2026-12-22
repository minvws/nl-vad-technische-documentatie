# Cryptografieprofiel

Dit profiel beschrijft de cryptografische standaarden voor het versleutelen en
ondertekenen van gegevens in de communicatie tussen de VAD en de client.

## JWE

Op alle plekken waar beschreven wordt dat een JWE gebruikt wordt, gelden de volgende specificaties, tenzij expliciet anders vermeld.

| Onderdeel | Waarde |
| --- | --- |
| JWE-serialisatie | Compacte serialisatie |
| Key agreement | `ECDH-ES` |
| Content-encryptie | `A256GCM` |
| Recipient key | EC-sleutel op curve `P-256` |
| Plaintext | UTF-8-gecodeerde waarde volgens het betreffende responsecontract |

De protected JOSE-header bevat minimaal:

- `alg`: `ECDH-ES`;
- `enc`: `A256GCM`;
- `epk`: de tijdelijke EC-public key van de VAD op curve `P-256`.

De JWE wordt versleuteld met de publieke `recipient_key` uit de authorization
request. De client ontsleutelt de JWE met de bijbehorende private key.

## Recipient key

De `recipient_key` is een ephemeral public JWK waarvoor de client de
bijbehorende private key bezit. De client genereert voor iedere
authorization-transactie een nieuw sleutelpaar. De private key verlaat de
client niet en wordt verwijderd nadat de client de tokenresponse heeft
verwerkt.

```json
{
  "kty": "EC",
  "crv": "P-256",
  "x": "<base64url-coordinate>",
  "y": "<base64url-coordinate>",
  "use": "enc"
}
```

- `kty` is `EC`.
- `crv` is `P-256`.
- `x` en `y` zijn de base64url-gecodeerde publieke coördinaten, zonder padding.
- `use` is `enc`.
- Alleen `kty`, `crv`, `x`, `y`, `use` en optioneel `kid` zijn toegestaan. Laat
  velden weg die een library bij het exporteren toevoegt, zoals `key_ops` en
  `ext`; de VAD wijst onbekende velden af.
- Private-keymateriaal zoals `d`, `k`, `p`, `q`, `dp`, `dq` en `qi` mag niet
  worden meegestuurd

De recipient key staat los van de [DPoP-key](#dpop).

## DPoP

Voor de [DPoP-key en DPoP-proofs](../protocollen/dpop.md) van public clients
gelden de volgende specificaties.

| Onderdeel | Waarde |
| --- | --- |
| Signingalgoritme | `ES256`; nooit `none` of een symmetrisch algoritme |
| DPoP-key | EC-sleutel op curve `P-256` |
| Serialisatie van de proof | Compacte JWS-serialisatie |
| JWK-thumbprint (`dpop_jkt`) | SHA-256 volgens [RFC 7638](https://www.rfc-editor.org/rfc/rfc7638), base64url zonder padding |
| Access-token-hash (`ath`) | SHA-256 over de ASCII-waarde van het access token, base64url zonder padding |

Controleer dat `ES256` voorkomt in `dpop_signing_alg_values_supported` uit
[discovery](../discovery/index.md).

De public key staat als `jwk` in de JOSE-header van iedere proof:

```json
{
  "kty": "EC",
  "crv": "P-256",
  "x": "<base64url-coordinate>",
  "y": "<base64url-coordinate>"
}
```

- `kty` is `EC`.
- `crv` is `P-256`.
- `x` en `y` zijn de base64url-gecodeerde publieke coördinaten, zonder padding.
- Private-keymateriaal zoals `d` mag niet worden meegestuurd.
