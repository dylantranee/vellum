VENV := .venv/bin
ANTLR_VERSION := 4.13.2
GRAMMAR_DIR := vellum/adapters/antlr
WEB_GENERATED := $(CURDIR)/web/src/generated

.PHONY: gen test lint-arch web-build web-test

# Python parser for the compiler, JavaScript lexer for the playground's highlighter.
gen:
	cd $(GRAMMAR_DIR) && $(CURDIR)/$(VENV)/antlr4 -v $(ANTLR_VERSION) -Dlanguage=Python3 -visitor -o generated Vellum.g4
	cd $(GRAMMAR_DIR) && $(CURDIR)/$(VENV)/antlr4 -v $(ANTLR_VERSION) -Dlanguage=JavaScript -o $(WEB_GENERATED) Vellum.g4

# pytest exits 5 when no tests are collected; treat that as green.
test:
	$(VENV)/pytest -q || [ $$? -eq 5 ]

lint-arch:
	$(VENV)/lint-imports

# Bundle the frontend (landing, playground and docs entries, CodeMirror, fonts, styles)
# into the web adapter's static/dist/.
web-build:
	cd web && npm ci && npm run build

# Unit tests of the pure TypeScript modules in web/src/core/ (Node's type stripping).
# The glob is quoted for node, since a bare directory argument fails on Node 24.
web-test:
	cd web && node --test 'test/**/*.test.ts'
