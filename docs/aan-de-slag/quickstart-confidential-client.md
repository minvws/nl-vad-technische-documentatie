# Quickstart: confidential client

Een [confidential client](../protocollen/protocolprofiel.md#vad-clientprofielen)
is typisch een traditionele server-side applicatie. Alle backchannel requests
gaan via de server; De client authenticeert
zich met [mTLS](../aansluiten/certificaten-en-mtls.md),
gebruikt geen [DPoP](../protocollen/dpop.md), en gebruikt
[PAR](../protocollen/par.md) en [PKCE](../protocollen/pkce.md).

Elke stap verwijst naar de [flow](../flows/index.md) waarin de requests,
responses en foutafhandeling staan. Onbekende begrippen staan onder
[Begrippen](../begrippen/index.md) en [Artefacten](../artefacten/index.md).

```{include} ../_snippets/testomgeving.md
```

## Voorbereiding

1. Laat de client [registreren](../aansluiten/clientregistratie.md) met een exact overeenkomende
   [redirect-URL](../aansluiten/clientregistratie.md#gegevens-aanleveren) en de
   [hostname](../aansluiten/clientregistratie.md#gegevens-aanleveren) uit de
   `san_dns` van het PKIoverheid-certificaat.
2. Haal het [discovery-document](../discovery/index.md) van de
   [VAD](../begrippen/rollen-en-componenten.md#vad) op, zoals beschreven in
   [Discovery gebruiken](../discovery/gebruik.md). Voor PAR, het token endpoint
   en het WUB-endpoint worden de
   [mTLS-URL's uit `mtls_endpoint_aliases`](../discovery/index.md#mtls-endpointaliassen)
   gebruikt. Ontbreekt een benodigde alias, dan wordt de flow gestopt, zie
   [Discovery gebruiken, stap 6](../discovery/gebruik.md#stap-6-gebruik-mtls-voor-confidential-clients).
3. Zorg voor een certificaat volgens de
   [certificaateisen](../aansluiten/certificaten-en-mtls.md#certificaateisen)
   en gebruik dit voor alle backchannel requests. Alle tokens worden aan dit
   certificaat [gebonden](../protocollen/protocolprofiel.md#gemeenschappelijke-protocolafspraken).

## Stap 1: Inloggen

De burger logt in met [DigiD](https://www.digid.nl).

**Nodig:** [discovery-document](../discovery/index.md),
[PKIoverheid-certificaat](../aansluiten/certificaten-en-mtls.md#certificaateisen),
een nieuw [recipient-sleutelpaar](../cryptografieprofiel/index.md#recipient-key)
om de `sub` te [ontsleutelen](../artefacten/id-token.md#versleuteling-van-sub)

**Flow:** [login](../flows/login.md)

**Dit levert het op:**

- **Het [clientpseudoniem](../artefacten/niet-omkeerbaar-pseudoniem.md).** De
  `sub` van het [ID-token](../artefacten/id-token.md) bevat een pseudoniem dat
  voor de client altijd hetzelfde is voor dezelfde burger, ook in latere
  sessies. Het is niet herleidbaar naar de identiteit van de burger en voor
  iedere client anders. Het dient als vaste sleutel voor de gebruiker in de
  eigen applicatie.
- **Een [VAD-sessie](../begrippen/vad-sessie.md)**, met een
  [access token](../artefacten/access-token.md) en
  [refresh token](../artefacten/refresh-token.md) waarmee de volgende
  stappen worden uitgevoerd.

## Stap 2: Wilsuitingslijst aanmaken

De VAD-Afnemer stuurt de burger met een
[zorgaanbiederselectie](../begrippen/zorgaanbiederselectie.md) naar de VAD: de
zorgaanbieders die de burger vooraf in de applicatie heeft geselecteerd. De VAD
toont alleen die zorgaanbieders; de burger zoekt daar niet zelf naar
zorgaanbieders, maar bevestigt binnen deze selectie voor welke hij definitief
toestemming geeft.

**Nodig:** actieve [VAD-sessie](../begrippen/vad-sessie.md),
[PKIoverheid-certificaat](../aansluiten/certificaten-en-mtls.md#certificaateisen),
[zorgaanbiederselectie](../begrippen/zorgaanbiederselectie.md)

**Flow:** [create](../flows/create.md)

**Dit levert het op:**

- **Een nieuwe [wilsuitingslijst](../begrippen/wilsuitingslijst.md) (WUL)**: de door
  de burger bevestigde wilsuitingen. De VAD legt deze vast; je applicatie
  bewaart de WUL alleen en stuurt deze bij volgende flows mee. Sla de WUL
  volledig en ongewijzigd op, zie
  [Opslag en verwerking](../artefacten/wilsuitingslijst.md#opslag-en-verwerking).
- **Nieuwe tokens**, die het eerdere
  [access token](../artefacten/access-token.md) en
  [refresh token](../artefacten/refresh-token.md) vervangen.

## Stap 3: Wilsuitingslijst bevestigen

Komt de burger terug met een WUL uit een eerdere sessie, dan slaat de client
stap 2 over. De VAD toont de keuzes uit de bestaande WUL; de burger bevestigt
ze of zet zorgaanbieders uit. Zorgaanbieders toevoegen gaat via stap 2.

**Nodig:** actieve [VAD-sessie](../begrippen/vad-sessie.md),
[PKIoverheid-certificaat](../aansluiten/certificaten-en-mtls.md#certificaateisen), de bestaande
[WUL](../begrippen/wilsuitingslijst.md)

**Flow:** [confirm](../flows/confirm.md)

**Dit levert het op:**

- **Een nieuwe [wilsuitingslijst](../begrippen/wilsuitingslijst.md) (WUL)**, die
  de bestaande vervangt; de oude WUL is daarna niet meer bruikbaar. Sla ook
  deze volledig en ongewijzigd op.
- **Nieuwe tokens**, die het eerdere
  [access token](../artefacten/access-token.md) en
  [refresh token](../artefacten/refresh-token.md) vervangen.

## Stap 4: Wilsuitingsbewijzen aanvragen

De client wisselt de WUL bij de VAD in, om [wilsuitingsbewijzen](../begrippen/wilsuitingsbewijs.md) (WUB's) aan te vragen voor de geselecteerde zorgaanbieders.

**Nodig:** meest recente [WUL](../begrippen/wilsuitingslijst.md),
[access token](../artefacten/access-token.md),
[PKIoverheid-certificaat](../aansluiten/certificaten-en-mtls.md#certificaateisen)

**Flow:** [WUB aanvragen](../flows/wub-aanvragen.md)

**Dit levert het op:**

- **Eén [wilsuitingsbewijs](../begrippen/wilsuitingsbewijs.md) (WUB) per
  Gegevensuitwisselingspartner** van iedere zorgaanbieder met toestemming. Een WUB bewijst tegenover de
  [Gegevensuitwisselingspartner](../begrippen/rollen-en-componenten.md#gegevensuitwisselingspartner)
  dat de burger een wilsuiting heeft gedaan om gegevens uit te wisselen. De WUB bevat ook de identiteit van
  de burger in [versleutelde vorm](../artefacten/versleuteld-persoonsid.md),
  zodat de Gegevensuitwisselingspartner de burger herkent zonder dat de
  VAD-Afnemer deze identiteit ziet.

## Stap 5: Wilsuitingsbewijs inleveren

De client levert een WUB in bij de
[Gegevensuitwisselingspartner](../begrippen/rollen-en-componenten.md#gegevensuitwisselingspartner)
waarvoor de WUB is bestemd, zonder browserinteractie.

**Nodig:** [WUB](../begrippen/wilsuitingsbewijs.md)

**Flow:** [WUB inleveren](../flows/wub-inleveren.md)

**Dit levert het op:**

- **Een access token van de Gegevensuitwisselingspartner**, waarmee je de
  gezondheidsgegevens van de burger bij die zorgaanbieder ophaalt.

Een WUB is [kortlevend en eenmalig bruikbaar](../artefacten/wilsuitingsbewijs.md#eigenschappen).
Een WUB wordt niet bewaard; wanneer opnieuw gegevens nodig zijn, wordt via
stap 4 een nieuwe aangevraagd.

## Daarna

Zolang de burger actief is, mag de
[VAD-sessie](../begrippen/vad-sessie.md) verlengd worden door de
[sessie verlengen](../flows/sessie-verlengen.md) flow te gebruiken, zonder dat de burger opnieuw
inlogt. Na [maximaal 4 uur](../begrippen/vad-sessie.md#levenscyclus) logt de
burger opnieuw in; het clientpseudoniem blijft dan hetzelfde.

Logt de burger uit in de applicatie, beëindig dan de VAD-sessie met de flow
[uitloggen](../flows/logout.md).
