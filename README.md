# VAD technische documentatie

Technische documentatie voor organisaties en softwareleveranciers die aansluiten op de Vertrouwde Authenticatiedienst (VAD).

## Documentatie lokaal bouwen

Vereist Python 3.11 of nieuwer en npm. Gebruik bijvoorbeeld Python 3.12 en de geïsoleerde docs-dependencies:

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r docs/requirements.txt
make docs
```

Open daarna `docs/_build/html/index.html`. Voor automatisch herbouwen tijdens het schrijven:

```bash
make docs-serve
```

Mermaid-diagrammen worden in de browser gerenderd met Mermaid en d3 uit npm,
zonder CDN. De versies en integriteitshashes staan in `package-lock.json`;
`make docs` installeert ze met `npm ci` en kopieert de scripts naar
`docs/_static`. Dependabot houdt npm-, pip- en GitHub Actions-dependencies bij.

## Disclaimer

This documentation and the accompanying code examples serve solely to
illustrate potential system communication patterns and architectures.

The material in this repository:

- Is NOT intended for production use
- Does NOT represent a final specification
- Should NOT be considered feature-complete or secure
- May contain errors, omissions, or oversimplified implementations
- Has NOT been tested or hardened for real-world scenarios

The code examples are only meant to help understand concepts and demonstrate
possibilities.

By using or referencing this documentation or its code examples, you
acknowledge that you do so at your own risk and that the authors assume no
liability for any consequences of their use.

## Bijdragen en hergebruik

Zie [Bijdragen](CONTRIBUTING.md) voor verbeteringen en [Beveiliging](SECURITY.md)
voor het melden van kwetsbaarheden. De [licenties](LICENSE.md) beschrijven de
voorwaarden voor hergebruik.
