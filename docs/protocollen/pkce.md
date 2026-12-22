# PKCE

PKCE is verplicht voor public en confidential clients en gebruikt `S256`.
DPoP voor public clients is aanvullende sender-constraining en vervangt PKCE
niet.

De client:

1. genereert een willekeurige `code_verifier`;
2. berekent de `code_challenge` met `S256`;
3. stuurt de challenge in PAR;
4. bewaart de verifier tot het tokenrequest;
5. stuurt de verifier bij het inwisselen van de authorization code.

```text
code_challenge_method=S256&
code_challenge=<base64url(SHA-256(code_verifier))>
```

De authorization code blijft gekoppeld aan client, redirect-URI, PKCE-challenge en toegekende autorisatie.
