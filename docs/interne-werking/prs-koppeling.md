# Koppeling met PRS

:::{admonition} Beoogde werking
:class: warning

Deze pagina beschrijft de beoogde werking met de PRS. Op de proeftuin haalt de
VAD de pseudoniemen bij de PRS op, maar versleutelt de VAD het clientpseudoniem
zelf en is er geen PRS-signatuur om te controleren. Volg voor de implementatie de
[login-flow](../flows/login.md).
:::

## Overzicht

Dit hoofdstuk beschrijft de interactie met de
[DVP](../begrippen/rollen-en-componenten.md#dvp),
[DVA](../begrippen/rollen-en-componenten.md#dva),
[VAD](../begrippen/rollen-en-componenten.md#vad) en
[PRS](../begrippen/rollen-en-componenten.md#prs) in twee afzonderlijke flows.
De eerste flow toont hoe de DVP tijdens de [loginflow](../flows/login.md) een
`NPDN(3)` verkrijgt. De tweede flow toont hoe een
[wilsuitingsbewijs (WUB)](../begrippen/wilsuitingsbewijs.md) tijdens de
[WUB-aanvraagflow](../flows/wub-aanvragen.md) wordt uitgegeven en gebruikt.

## Clientpseudoniem (`NPDN(3)`) ophalen

Deze flow beschrijft hoe de DVP via de VAD het
[clientpseudoniem](../artefacten/id-token.md#betekenis-van-sub--clientpseudoniem)
(`NPDN(3)`) ophaalt. Het clientpseudoniem wordt gebruikt in alle
OIDC-gerelateerde flows.

```{mermaid}
sequenceDiagram
    autonumber

    participant DVP
    participant VAD
    participant PRS

    DVP->>VAD: Publieke sleutel van de DVP in JWK-formaat versturen
    VAD->>PRS: SAML omzetten in OPDN (SAML-response + doelorg(VAD) + domein(VAD) + pdn-type(OPDN))
    PRS-->>VAD: OPDN(1)
    VAD->>PRS: OPDN(1) omzetten in NPDN (OPDN(1) + doelorg(VAD) + domein(VAD) + pdn-type(NPDN))
    PRS-->>VAD: NPDN(2)
    VAD->>PRS: OPDN(1) omzetten in NPDN (OPDN(1) + doelorg(VAD) + domein(client_id) + pdn-type(NPDN)) + publieke sleutel van de DVP in JWK-formaat
    PRS-->>VAD: Versleuteld NPDN(3)
    VAD-->>DVP: Versleuteld NPDN(3)
    DVP->>DVP: Signatuur van de VAD-response controleren met de JWK-set van de VAD
    DVP->>DVP: NPDN(3) ontsleutelen
    DVP->>DVP: Signatuur van NPDN(3) controleren met de JWK-set van de PRS
```

1. De DVP genereert een [ephemeral sleutelpaar](../cryptografieprofiel/index.md#recipient-key) en stuurt de publieke sleutel in JWK-formaat naar de VAD; de bijbehorende private sleutel blijft bij de DVP.
2. De VAD vraagt de [PRS](../begrippen/rollen-en-componenten.md#prs) om een omkeerbaar pseudoniem ([`OPDN(1)`](../artefacten/omkeerbaar-pseudoniem.md)) te genereren. Daarbij stuurt de VAD de [TVS SAML `ArtifactResponse`](../artefacten/saml-artifact-response.md) en de pseudonimiseringsparameters `doelorg(VAD)`, `domein(VAD)` en `pdn-type(OPDN)` mee.
3. De [PRS](../begrippen/rollen-en-componenten.md#prs) genereert [`OPDN(1)`](../artefacten/omkeerbaar-pseudoniem.md) en retourneert `OPDN(1)` aan de VAD.
4. De VAD vraagt de [PRS](../begrippen/rollen-en-componenten.md#prs) om `OPDN(1)` om te zetten in een niet-omkeerbaar pseudoniem voor het domein van de VAD ([`NPDN(2)`](../artefacten/niet-omkeerbaar-pseudoniem.md)). Daarbij stuurt de VAD `OPDN(1)` en de pseudonimiseringsparameters `doelorg(VAD)`, `domein(VAD)` en `pdn-type(NPDN)` mee.
5. De [PRS](../begrippen/rollen-en-componenten.md#prs) zet `OPDN(1)` om in [`NPDN(2)`](../artefacten/niet-omkeerbaar-pseudoniem.md) en retourneert `NPDN(2)` aan de VAD.
6. De VAD vraagt de [PRS](../begrippen/rollen-en-componenten.md#prs) om `OPDN(1)` om te zetten in een niet-omkeerbaar pseudoniem voor het domein van de DVP-client ([`NPDN(3)`](../artefacten/niet-omkeerbaar-pseudoniem.md)). Daarbij stuurt de VAD `OPDN(1)`, de pseudonimiseringsparameters `doelorg(VAD)`, `domein(client_id)` en `pdn-type(NPDN)`, en de publieke sleutel van de DVP in JWK-formaat mee.
7. De [PRS](../begrippen/rollen-en-componenten.md#prs) zet `OPDN(1)` om in [`NPDN(3)`](../artefacten/niet-omkeerbaar-pseudoniem.md), versleutelt `NPDN(3)` met de publieke sleutel van de DVP in JWK-formaat en retourneert het versleutelde `NPDN(3)` aan de VAD.
8. De VAD retourneert het versleutelde [`NPDN(3)`](../artefacten/niet-omkeerbaar-pseudoniem.md) aan de DVP.
9. De DVP controleert de signatuur van de VAD-response met de [JWK-set](../discovery/index.md#discovery-keys) van de VAD, opgehaald via het JWKS-endpoint van de VAD.
10. De DVP ontsleutelt [`NPDN(3)`](../artefacten/niet-omkeerbaar-pseudoniem.md) met de bijbehorende private sleutel.
11. De DVP controleert de signatuur van [`NPDN(3)`](../artefacten/niet-omkeerbaar-pseudoniem.md) met de JWK-set van de [PRS](../begrippen/rollen-en-componenten.md#prs), opgehaald via het JWKS-endpoint van de PRS.

## Wilsuitingsbewijs ophalen en gebruiken

Deze flow gaat uit van een actieve [VAD-sessie](../begrippen/vad-sessie.md)
waarin `OPDN(1)` beschikbaar is.

```{mermaid}
sequenceDiagram
    autonumber

    participant DVP
    participant VAD
    participant PRS
    participant DVA

    DVP->>VAD: Wilsuitingsbewijs aanvragen met wilsuitingslijst
    VAD->>PRS: OPDN(1) omzetten in VPID (OPDN(1) + doelorg(zorgaanbieder_oin) + domein(DVA_host) + pdn-type(VPID))
    PRS-->>VAD: VPID
    VAD->>VAD: Wilsuitingsbewijs genereren op basis van VPID
    VAD-->>DVP: Wilsuitingsbewijs
    DVP->>DVA: Wilsuitingsbewijs als JWT bearer grant versturen
    DVA->>DVA: Signatuur van het wilsuitingsbewijs controleren met de JWK-set van de VAD
    DVA-->>DVP: Access token van de DVA
```

1. De DVP vraagt de VAD om een [wilsuitingsbewijs](../begrippen/wilsuitingsbewijs.md) voor een specifieke zorgaanbieder te genereren en stuurt daarbij een [wilsuitingslijst](../begrippen/wilsuitingslijst.md) mee die bij de actieve [VAD-sessie](../begrippen/vad-sessie.md) hoort.
2. De VAD vraagt de [PRS](../begrippen/rollen-en-componenten.md#prs) om [`OPDN(1)`](../artefacten/omkeerbaar-pseudoniem.md) om te zetten in een Versleuteld Persoons-ID ([`VPID`](../artefacten/versleuteld-persoonsid.md)) voor de betreffende DVA. Daarbij stuurt de VAD `OPDN(1)` en de pseudonimiseringsparameters `doelorg(zorgaanbieder_oin)`, `domein(DVA_host)` en `pdn-type(VPID)` mee.
3. De [PRS](../begrippen/rollen-en-componenten.md#prs) zet `OPDN(1)` om in [`VPID`](../artefacten/versleuteld-persoonsid.md) en retourneert `VPID` aan de VAD.
4. De VAD genereert op basis van het [`VPID`](../artefacten/versleuteld-persoonsid.md) een [wilsuitingsbewijs](../begrippen/wilsuitingsbewijs.md).
5. De VAD retourneert het [wilsuitingsbewijs](../begrippen/wilsuitingsbewijs.md) aan de DVP.
6. De DVP stuurt het [wilsuitingsbewijs](../begrippen/wilsuitingsbewijs.md) als [JWT bearer grant](../begrippen/wilsuitingsbewijs.md#gebruik) naar het token endpoint van de DVA; zie [WUB inleveren](../flows/wub-inleveren.md).
7. De DVA controleert de signatuur van het wilsuitingsbewijs met de [JWK-set](../discovery/index.md#discovery-keys) van de VAD, opgehaald via het JWKS-endpoint van de VAD.
8. De DVA retourneert het access token van de DVA aan de DVP.

### Meerdere DVA's per zorgaanbieder

Hieronder wordt beschreven hoe meerdere DVA's per zorgaanbieder worden afgehandeld bij het uitgeven en valideren van wilsuitingsbewijzen.

### Registratie van DVA's per zorgaanbieder

De zorgaanbieder blijft zelf verantwoordelijk voor het registreren van de DVA's die met de zorgaanbieder samenwerken. Dit omvat het aanleveren van de benodigde certificaten zodat de DVA's public keys bij de PRS kunnen worden gevalideerd.

### Ondersteuning voor meerdere gegevensuitwisselingspartners per zorgaanbieder

Omdat er meerdere DVA's voor een zorgaanbieder actief kunnen zijn, en deze allemaal hun eigen sleutelmateriaal kunnen beheren, moet er een mechanisme zijn om de DVA's voor een Zorgaanbieder te bepalen.
In principe wordt hier in medmij context een zorgaanbiederlijst gebruikt. Deze zorgaanbiederlijst bevat per zorgaanbieder de gegevensdiensten (en hun authorisatie-endpoints) waar de zorgaanbieder mee samenwerkt.
Zo kan een DVP vinden welke gegevensdiensten een zorgaanbieder beschikbaar heeft en wat de endpoints zijn voor deze gegevensdiensten.

De term ZAL duidt op de zorgaanbiederlijst die gebruikt wordt om de actieve gegevensdiensten per zorgaanbieder bij te houden.

```{mermaid}
sequenceDiagram
    autonumber
    participant PRS
    participant VAD
    participant DVP
    participant DVA1 as DVA 1
    participant DVA2 as DVA 2
    participant DVA3 as DVA 3
    participant ZA as Zorgaanbieder
    participant ZAL

    rect white
        Note over ZA,PRS: De zorgaanbieder registreert voor iedere actieve DVA de bijbehorende publieke sleutel bij de PRS.
        ZA->>PRS: Publieke sleutel 1 registreren (dva-host, PKIO-certificaat leverancier of UZI-certificaat zorgaanbieder)
        ZA->>PRS: Publieke sleutel 2 registreren (dva-host, PKIO-certificaat leverancier of UZI-certificaat zorgaanbieder)
        ZA->>PRS: Publieke sleutel 3 registreren (dva-host, PKIO-certificaat leverancier of UZI-certificaat zorgaanbieder)
    end

    DVP->>ZAL: Zoek gegevensdiensten voor Zorgaanbieder
    ZAL-->>DVP: Lijst met identifiers (hosts) voor zorgaanbieder

    DVP->>VAD: Wilsuitingsbewijzen aanvragen voor identifiers (hosts)
    
    VAD->>PRS: VPID’s aanvragen voor host DVA 1
    PRS->>PRS: VPID genereren voor publieke sleutel 1
    PRS-->>VAD: VPID voor publieke sleutel 1


    VAD->>PRS: VPID’s aanvragen voor host DVA 2
    PRS->>PRS: VPID genereren voor publieke sleutel 2
    PRS-->>VAD: VPID voor publieke sleutel 2

    VAD->>PRS: VPID’s aanvragen voor host DVA 3
    PRS->>PRS: VPID genereren voor publieke sleutel 3
    PRS-->>VAD: VPID voor publieke sleutel 3

    %% Deze regels zijn nu verplaatst naar boven, direct na de aanvragen voor DVA 2 en DVA 3

        Note over VAD,DVP: Dit is 1 gebundelde response
    rect white
        VAD-->>DVP: Wilsuitingsbewijs 1 met VPID versleuteld voor publieke sleutel 1
        VAD-->>DVP: Wilsuitingsbewijs 2 met VPID versleuteld voor publieke sleutel 2
        VAD-->>DVP: Wilsuitingsbewijs 3 met VPID versleuteld voor publieke sleutel 3
    end

    rect white
        DVP->>DVA1: Wilsuitingsbewijs 1 als JWT bearer grant versturen
        activate DVA1
        DVA1->>DVA1: VPID ontsleutelen met private sleutel 1
        DVA1->>ZA: BSN versturen
        deactivate DVA1
    end

    rect white
        DVP->>DVA2: Wilsuitingsbewijs 2 als JWT bearer grant versturen
        activate DVA2
        DVA2->>DVA2: VPID ontsleutelen met private sleutel 2
        DVA2->>ZA: BSN versturen
        deactivate DVA2
    end

    rect white
        DVP->>DVA3: Wilsuitingsbewijs 3 als JWT bearer grant versturen
        activate DVA3
        DVA3->>DVA3: VPID ontsleutelen met private sleutel 3
        DVA3->>ZA: BSN versturen
        deactivate DVA3
    end
```
