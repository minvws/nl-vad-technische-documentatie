% VAD technische documentatie

# Vertrouwde Authenticatiedienst

```{admonition} Conceptversie
:class: warning

Deze documentatie is nog geen volledige productiehandleiding. De specificatie en implementatie kunnen nog wijzigen.
```

Technische documentatie voor organisaties en softwareleveranciers die aansluiten op de Vertrouwde Authenticatiedienst.

De documentatie is geschreven vanuit het perspectief van de VAD-Afnemer: doorgaans een DVP. Gebruik discovery als actuele bron voor endpoints, mogelijkheden en schema’s; open ontwerpkeuzes zijn in deze eerste versie zichtbaar gemarkeerd.

```{include} _snippets/testomgeving.md
```

## Aan de slag

Clientregistratie, omgevingen, architectuur en quickstarts voor public en confidential clients.

[Start met integreren](aan-de-slag/index)

## Flows

Login, create, confirm, WUB aanvragen en inleveren, sessieverlenging en logout.

[Bekijk de flows](flows/index)

## OAuth & OpenID Connect

Discovery, PAR, PKCE, RAR, DPoP, tokens, mTLS en CORS.

[Naar protocollen](protocollen/protocolprofiel)

## Wijzigingen

Wat er per VAD-versie verandert voor een VAD-Afnemer.

[Bekijk de wijzigingen](wijzigingen)

## Documentstatus

```{admonition} Documentstatus
:class: status vad-besluit

Dit is versie 0.5.0 van de handleiding. Ze sluit aan op VAD v2.5.0 op de proeftuin; zie [Wijzigingen](wijzigingen.md) voor wat er per versie verandert. Afwijkingen van de proeftuin staan als *Tijdelijk: testathon-dag* in de tekst. Definitieve veldnamen, schema’s, enkele TTL’s, exacte foutcodes en delen van het aansluit- en versiebeleid moeten nog normatief worden vastgesteld.
```

## Inhoud

```{toctree}
:maxdepth: 3
:caption: Documentatie

aan-de-slag/index
aansluiten/index
artefacten/index
begrippen/index
discovery/index
openapi
cryptografieprofiel/index
flows/index
interne-werking/index
protocollen/index
wijzigingen
```
