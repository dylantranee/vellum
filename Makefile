VENV := .venv/bin
ANTLR_VERSION := 4.13.2
GRAMMAR_DIR := vd/adapters/antlr

.PHONY: gen test lint-arch

gen:
	cd $(GRAMMAR_DIR) && $(CURDIR)/$(VENV)/antlr4 -v $(ANTLR_VERSION) -Dlanguage=Python3 -visitor -o generated VD.g4

# pytest exits 5 when no tests are collected; treat that as green.
test:
	$(VENV)/pytest -q || [ $$? -eq 5 ]

lint-arch:
	$(VENV)/lint-imports
