.PHONY: docs docs-serve clean assets publication

DOCS = docs
BUILD = $(DOCS)/_build/html
PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,$(shell command -v python3.12 || command -v python3.11 || command -v python3))
PORT ?= 8000

docs: assets
	$(PYTHON) -m sphinx -b html --keep-going $(SPHINXOPTS) $(DOCS) $(BUILD)

docs-serve: assets
	$(PYTHON) -m sphinx_autobuild --port $(PORT) --watch $(DOCS) $(DOCS) $(BUILD)

clean:
	$(PYTHON) -m sphinx -M clean $(DOCS) $(DOCS)/_build

assets:
	npm ci --ignore-scripts
	cp node_modules/mermaid/dist/mermaid.min.js node_modules/d3/dist/d3.min.js $(DOCS)/_static/

publication:
	test -n "$(DEST)"
	git fetch origin main
	git -C $(DEST) rm -rq --ignore-unmatch .
	git archive origin/main | tar -x -C $(DEST)
