# Publishing the VAD documentation

The `Documentation` workflow builds the documentation on pull requests and on
`main`. In the source repository, the static HTML is available after the build
as the Actions artifact `vad-docs-html`. To build the same files locally to
`docs/_build/html`, run `make docs SPHINXOPTS=-W`.

Before every build, the workflow runs `npm audit` on Mermaid and d3.
Advisories of level moderate or higher fail the workflow. Dependabot opens
pull requests for npm, pip and GitHub Actions updates.

## Manual release

1. In the source repository, check that the documentation has been reviewed
   and the workflow has passed. Check the files meant for publication,
   including `docs/`, the build configuration, the license files and
   `.github/workflows/docs.yml`.
2. Update a checkout of
   [the public repository](https://github.com/minvws/nl-mgo-technische-documentatie)
   with the files committed on `main`, then review and push:

   ```bash
   make publication DEST=../nl-mgo-technische-documentatie
   cd ../nl-mgo-technische-documentatie
   git add -A && git status
   git commit && git push
   ```

   The snapshot contains only committed files, without history. Files marked
   `export-ignore` in `.gitattributes`, such as this file, are left out.
3. Check the workflow run on public `main`. GitHub Actions rebuilds the static
   HTML and publishes it to GitHub Pages. The deploy step shows the site URL.

In the public repository, set **Settings → Pages → Source** to
**GitHub Actions** once. If a deploy fails, rerun the workflow on public
`main`.
