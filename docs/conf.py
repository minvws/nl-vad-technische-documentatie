"""Sphinx configuration for the VAD integration documentation."""

project = "VAD technische documentatie"
copyright = "2026, Ministerie van Volksgezondheid, Welzijn en Sport"
author = "VAD"
release = "0.5.0"
language = "nl"

extensions = [
    "myst_parser",
    "sphinxcontrib.mermaid",
    "sphinx_design",
]

exclude_patterns = ["_build", "_source", "_snippets"]
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

myst_heading_anchors = 3
myst_fence_as_directive = ["mermaid"]
myst_enable_extensions = ["colon_fence", "deflist", "fieldlist"]

html_theme = "sphinx_icore_open"
html_title = "VAD technische documentatie"
pygments_style = "github-dark"
html_static_path = ["_static"]
templates_path = ["_templates"]
html_theme_options = {
    "show_relbar_bottom": True,
    "show_related": True,
}
# Render Mermaid in the browser so diagrams can be panned and zoomed.
mermaid_output_format = "raw"
mermaid_d3_zoom = True
mermaid_fullscreen = True
html_js_files = ["mermaid.min.js"]
mermaid_use_local = "mermaid.mjs"
mermaid_include_elk = ""
d3_use_local = "d3.min.js"

nitpicky = True
