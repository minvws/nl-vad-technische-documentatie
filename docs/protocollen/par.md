# Pushed Authorization Requests (PAR)

PAR is verplicht voor alle authorization requests. Een PAR-request bevat de
authorization parameters en levert een kortlevende, eenmalig te gebruiken
`request_uri` op. De browser krijgt daarna alleen `client_id` en `request_uri`
mee.

Voor public clients die [DPoP](./dpop.md) gebruiken, zijn er drie manieren om de authorization code te binden aan de DPoP-sleutel:

- via de JWK-thumbprint in `dpop_jkt` [RFC 9449 §10.1.1](https://www.rfc-editor.org/rfc/rfc9449.html#section-10.1)
- via een DPoP-proof in de `DPoP`-header [RFC 9449 §10.1.2](https://www.rfc-editor.org/rfc/rfc9449.html#name-dpop-proof-jwts)
- Allebeide methoden tegelijk, waarbij de VAD de PAR-request afwijst als de JWK-thumbprint en de public key uit de DPoP-proof niet overeenkomen.

```{admonition} Opmerking
:class: warning

De URLs in deze handleiding zijn indicatief. Voor de exacte URLs moet het Discovery-document van de gekozen omgeving worden geraadpleegd.
```

## Confidential client

Een confidential client gebruikt geen DPoP en volgt het mTLS-clientprofiel.

```http
POST /par HTTP/1.1
Content-Type: application/x-www-form-urlencoded

client_id=dvp-client&
response_type=code&
redirect_uri=https%3A%2F%2Fdvp.example%2Fcallback&
scope=openid&
state=...&
nonce=...&
code_challenge=...&
code_challenge_method=S256&
authorization_details=...
```

## Public client (dpop_jkt)

Een public client genereert vóór PAR een DPoP-sleutelpaar en bindt de
authorization code aan die key via de JWK-thumbprint in `dpop_jkt`.

```http
POST /par HTTP/1.1
Content-Type: application/x-www-form-urlencoded

client_id=dvp-client&
response_type=code&
redirect_uri=https%3A%2F%2Fdvp.example%2Fcallback&
scope=openid&
state=...&
nonce=...&
code_challenge=...&
code_challenge_method=S256&
dpop_jkt=<jwk-thumbprint>&
authorization_details=...
```

## Public client (DPoP proof)

Een public client kan de authorization code ook binden via een DPoP-proof in
de `DPoP`-header. Laat `dpop_jkt` in dat geval weg.

```http
POST /par HTTP/1.1
Content-Type: application/x-www-form-urlencoded
DPoP: <dpop-proof-for-par>

client_id=dvp-client&
response_type=code&
redirect_uri=https%3A%2F%2Fdvp.example%2Fcallback&
scope=openid&
state=...&
nonce=...&
code_challenge=...&
code_challenge_method=S256&
authorization_details=...
```

Als een public client beide methoden gebruikt, wijst de VAD de PAR-request af
wanneer de JWK-thumbprint en de public key uit de DPoP-proof niet overeenkomen.

## PAR Response

Na het ontvangen en valideren van de PAR-request stuurt de VAD een response terug naar de client met een `request_uri` en een `expires_in` parameter.

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "request_uri": "urn:ietf:params:oauth:request_uri:a1b2b3c4",
  "expires_in": 60
}
```

## Vervolg voor alle clients

Na het ontvangen van de `request_uri` in de PAR-response, gebruikt de client deze in een authorization request, samen met haar client_id.

```http
GET /authorize?client_id=dvp-client&
request_uri=urn%3Aietf%3Aparams%3Aoauth%3Arequest_uri%3Aa1b2b3c4 HTTP/1.1
```

Het corresponderende request is aan client en geldigheidsduur gekoppeld. Het
authorization endpoint accepteert de `request_uri` totdat de flow is afgerond,
dus totdat de VAD de authorization response naar de client stuurt, of totdat de
geldigheidsduur verloopt. Daarna kan de `request_uri` niet opnieuw worden
gebruikt. Gebruik de `request_uri` daarom voor één authorization request. Een
afgewezen of verlopen request kan niet worden hergebruikt; de client zal een
nieuwe PAR-request moeten doen.

```{admonition} Externe norm
:class: status externe-norm

PAR volgt RFC 9126, de combinatie met DPoP volgt RFC 9449 §10.1 en de
VAD-specifieke RAR-inhoud volgt de schema’s die via discovery worden gepubliceerd.
```
