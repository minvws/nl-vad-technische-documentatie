# ID-Token

## Totstandkoming

De ID-Token is het resultaat van de OIDC flows:

- login flow (`login:v1`)

Het wordt door de VAD uitgegeven aan de client. De ID-token is een JWT die de identiteit van de burger bevat. De ID-token is bedoeld voor de client en wordt niet doorgegeven aan andere partijen.

## Gebruik

De ID-token wordt gebruikt door de client om de burger te identificeren. De belangrijkste waarde in de ID-Token is de `sub`-claim, die het client-specifieke (pairwise) pseudoniem van de burger bevat.

## Inhoud

De ID-token bevat de volgende claims:

- `iss`: de issuer van de ID-token (de VAD).
- `sub`: het voor de client versleutelde, client-specifieke (pairwise) pseudoniem van de burger.
- `aud`: de audience waarvoor de ID-token bedoeld is (de client).
- `exp`: de vervaltijd van de ID-token. Een ID-token is 10 minuten (600 seconden)
  geldig na `iat`.
- `iat`: het tijdstip waarop de ID-token is uitgegeven.
- `nonce`: de nonce die door de client is meegegeven in de authorization request.
- `at_hash`: de hash van het access token uit dezelfde tokenresponse
  ([OIDC Core §3.1.3.6](https://openid.net/specs/openid-connect-core-1_0.html#CodeIDToken)).

## Versleuteling van `sub`

De `sub`-claim in de ID-token is versleuteld met de ephemeral public JWK die door de client is meegegeven in de authorization request.
Alleen de client kan de `sub` ontsleutelen met de bijbehorende private key.

:::{admonition} Tijdelijk: testathon-dag
:class: warning

`recipient_key` is bij login nog optioneel. Stuurt de client geen
`recipient_key` mee, dan is de `sub` in het ID-token niet versleuteld. Zie de
[foutscenario's van login](../flows/login.md#foutscenarios-en-herstel).
:::

## Betekenis van `sub` / clientpseudoniem

De `sub`-claim in de ID-token bevat het client-specifieke (pairwise) pseudoniem van de burger. Dit pseudoniem is een sessie-overstijgende gebruikersidentifier welke voor het client-id altijd uniek is en niet herleidbaar is naar de daadwerkelijke identiteit van de burger. Het is een [Niet-omkeerbaar pseudoniem](niet-omkeerbaar-pseudoniem.md).

### Voorbeeld

```json
{
  "iss": "https://vad.example.nl",
  "sub": "<JWE>",
  "aud": "client_id",
  "exp": 1716239622,
  "iat": 1716239022,
  "nonce": "random_nonce_value",
  "at_hash": "<base64url-hash>"
}
```

Wanneer er in een later stadium gebruik gemaakt kan worden van digid-machtigingen, kan de ID-token uitgebreid worden met een `act`-claim die het pseudoniem van de gemachtigde bevat.
