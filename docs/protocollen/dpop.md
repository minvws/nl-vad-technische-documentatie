# DPoP

DPoP wordt uitsluitend gebruikt door public clients. Confidential clients
gebruiken geen DPoP en blijven mTLS gebruiken volgens het confidential-
clientprofiel.

DPoP is een proof-of-possessionmechanisme. Het is geen clientauthenticatie en
vervangt ook PKCE niet.

## Sleutelpaar

De public client genereert een sleutelpaar volgens het
[cryptografieprofiel](../cryptografieprofiel/index.md#dpop) en houdt de private
key lokaal. Bind de public key bij PAR via de JWK-thumbprint als `dpop_jkt` in
de requestbody of via een DPoP-header.

Dezelfde key moet beschikbaar blijven voor refresh-tokenrequests. Verlies van
de private key betekent dat het gebonden refresh token niet meer kan worden
gebruikt; in dit geval moet er een nieuwe loginflow worden uitgevoerd.

## PAR

Een public client bindt de authorization code aan de DPoP-key via een van deze
methoden:

- de JWK-thumbprint als `dpop_jkt` in de PAR POST-body;
- een DPoP-proof in de `DPoP`-header.

Als een request beide methoden gebruikt, wijst de VAD
het request af wanneer de keys niet overeenkomen. Bij de tokenrequest
controleert de VAD dat de DPoP-proof dezelfde public key bevat.

### JWK-thumbprint in de PAR POST-body

De client neemt de JWK-thumbprint op als `dpop_jkt` in de
`application/x-www-form-urlencoded` body van de PAR-request:

```http
POST /par HTTP/1.1
Content-Type: application/x-www-form-urlencoded

client_id=dvp-client&
redirect_uri=https%3A%2F%2Fdvp.example%2Fcallback&
dpop_jkt=%3Cjwk-thumbprint%3E
```

### DPoP-proof in de header

De client laat `dpop_jkt` weg en neemt de DPoP-proof op in de `DPoP`-header van
de PAR-request. De proof bevat voor deze request onder andere `htm=POST` en de
PAR-URI als `htu`:

```http
POST /par HTTP/1.1
Content-Type: application/x-www-form-urlencoded
DPoP: <dpop-proof-for-par>

client_id=dvp-client&
redirect_uri=https%3A%2F%2Fdvp.example%2Fcallback
```

De VAD valideert de DPoP-proof en gebruikt de thumbprint van de public key uit
de proof voor de binding.

## DPoP-proof

Iedere DPoP-proof is een nieuw, ondertekend JWT in de `DPoP`-header, volgens
het [cryptografieprofiel](../cryptografieprofiel/index.md#dpop). Maak voor iedere request, ook bij een nieuwe poging, een nieuwe
proof met de [DPoP-key](#sleutelpaar) waaraan de authorization code of tokens
zijn gebonden. Het gebruik van een JOSE-library wordt aanbevolen voor het maken van de proof.

### De JOSE-header bevat minimaal

| Veld | Waarde |
| --- | --- |
| `typ` | `dpop+jwt` |
| `alg` | Het signingalgoritme uit het [cryptografieprofiel](../cryptografieprofiel/index.md#dpop). |
| `jwk` | De public key, volgens het [cryptografieprofiel](../cryptografieprofiel/index.md#dpop). |

### De payload bevat minimaal

| Claim | Betekenis |
| --- | --- |
| `jti` | Unieke identifier van deze proof. |
| `htm` | HTTP-methode van de request. |
| `htu` | Endpoint-URI uit discovery, zonder querystring en fragment. |
| `iat` | Aanmaaktijd van de proof. |
| `ath` | Alleen bij een request met access token: de hash van het access token, berekend volgens het [cryptografieprofiel](../cryptografieprofiel/index.md#dpop). |
| `nonce` | De laatst ontvangen [DPoP-nonce](#dpop-nonce), zodra de VAD er een heeft verstrekt. |

### Voorbeeld

Een DPoP-proof is een compact geserialiseerd JWT. Voor een request naar het
token endpoint kunnen de JOSE-header en payload er bijvoorbeeld zo uitzien.

JOSE-header:

```json
{
  "typ": "dpop+jwt",
  "alg": "ES256",
  "jwk": {
    "kty": "EC",
    "crv": "P-256",
    "x": "<base64url-x>",
    "y": "<base64url-y>"
  }
}
```

Payload:

```json
{
  "jti": "550e8400-e29b-41d4-a716-446655440000",
  "htm": "POST",
  "htu": "https://vad.example/accesstoken",
  "iat": 1767225600
}
```

Voor een request naar het WUB-endpoint bevat de payload daarnaast `ath`, omdat
de request een access token bevat. Heeft de VAD eerder een nonce verstrekt, dan
staat die in `nonce`:

```json
{
  "jti": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "htm": "POST",
  "htu": "https://vad.example/proof-of-consent",
  "iat": 1767225660,
  "ath": "<base64url-sha256-van-access-token>",
  "nonce": "<laatst-ontvangen-nonce>"
}
```

De `DPoP`-header bevat vervolgens de compact geserialiseerde vorm van de
DPoP-proof:

```text
DPoP: <base64url-header>.<base64url-payload>.<base64url-signature>
```

### Waarden per request

`jti`, `iat` en `htm` vul je bij iedere proof op dezelfde manier in, en `nonce`
is altijd de laatst ontvangen nonce. Alleen `htu` en `ath` hangen af van de
request:

| Request naar | `htu` = waarde van | Access-token-hash (`ath`) meesturen? |
| --- | --- | --- |
| PAR (alleen bij gebruik van de DPoP-header) | `discovery.pushed_authorization_request_endpoint` | Nee |
| Token endpoint (code inwisselen, sessie verlengen) | `discovery.token_endpoint` | Nee |
| WUB-endpoint en andere [beschermde endpoints](#beschermde-endpoints) | `discovery.proof_of_consent_endpoint` of de URI van het betreffende endpoint | Ja |

## DPoP-nonce

De VAD gebruikt DPoP-nonces om de geldigheidsduur van DPoP-proofs verder te
beperken en vooraf gegenereerde proofs tegen te gaan. Heeft de client nog geen
nonce van de VAD, dan kan deze de eerste DPoP-proof zonder `nonce` versturen. De
VAD verstrekt een nonce via de `DPoP-Nonce`-responseheader:

```text
DPoP-Nonce: nonce
```

De client blijft de laatst ontvangen nonce gebruiken totdat de VAD een nieuwe
verstrekt. Verwerk de `DPoP-Nonce`-header ook bij een geslaagde tokenresponse
(HTTP `200`) en gebruik die nonce voor volgende DPoP-proofs, volgens
[RFC 9449 §8.2](https://www.rfc-editor.org/rfc/rfc9449.html#section-8.2).
Als een nonce ontbreekt, ongeldig of verlopen is, verstrekt de VAD
een nieuwe nonce en herhaalt de client het request met een nieuwe DPoP-proof:

- PAR met DPoP-header en token endpoint: `400 Bad Request` met
  `use_dpop_nonce` en `DPoP-Nonce`;
- beschermd resource endpoint: `401 Unauthorized` met `WWW-Authenticate`,
  `use_dpop_nonce` en `DPoP-Nonce`.

De VAD gebruikt één nonce voor alle endpoints: de client bewaart alleen de
laatst ontvangen nonce en gebruikt die voor iedere volgende DPoP-proof, ongeacht
het endpoint. Bij PAR gebruikt de client `dpop_jkt` in de
requestbody óf stuurt deze een DPoP-proof mee in de `DPoP`-header. Alleen bij de
tweede methode kan de VAD een DPoP-nonce vereisen.

## Token endpoint

Public clients sturen bij iedere authorization-code- en refresh-tokenrequest
een geldige DPoP-proof mee. Bij een geldige request retourneert de VAD voor een
public client `token_type: DPoP`. Het access token en refresh token zijn aan de
public key gebonden.

Bij `use_dpop_nonce` bewaart de client de waarde
uit `DPoP-Nonce`, maakt een nieuwe proof en probeert de request opnieuw.

Bij `invalid_dpop_proof` corrigeert de client de fout en maakt voor een nieuwe
poging een nieuwe DPoP-proof aan.
De VAD consumeert de authorization code niet wanneer de tokenrequest wordt
afgewezen vanwege een ongeldige DPoP-proof.

## Beschermde endpoints

Een public client gebruikt voor een DPoP-gebonden access token beide headers:

```text
Authorization: DPoP <access-token>
DPoP: <dpop-proof-with-ath>
```

De proof bevat hierbij ook [`ath`](#de-payload-bevat-minimaal). De server controleert de proof, de `ath` en de overeenkomst tussen
de public key in de proof en de key waaraan het access token is gebonden.

Dit geldt binnen het VAD-profiel voor onder andere het [WUB-endpoint](../flows/wub-aanvragen.md) en het [logout-endpoint](../flows/logout.md).

```{admonition} Externe norm
:class: status externe-norm

DPoP volgt RFC 9449 en moet altijd in combinatie met HTTPS worden gebruikt.
PKCE en de overige OAuth- en OpenID Connect-eisen blijven daarnaast van
toepassing.
```
