ingest:
	python -m nimbo.ingest

ask:
	python -m nimbo.ask "$(Q)"

test:
	python -m pytest -q