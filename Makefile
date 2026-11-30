ingest:
	python -m nimbo.ingest

ask:
	python -m nimbo.ask "$(Q)"

test:
	python -m pytest -q

golden-check:
	python eval/validate.py