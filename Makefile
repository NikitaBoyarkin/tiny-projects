# tiny-projects gates.
#
#   make check     offline truth gate: run every tiny/*/answer.py, check README ← answer.json,
#                  check manifest.json is in sync (scripts/check_tiny.py)
#   make manifest  regenerate manifest.json from tiny/*/answer.json

PY ?= python3

.PHONY: check manifest

check:
	$(PY) scripts/check_tiny.py

manifest:
	$(PY) scripts/build_manifest.py
