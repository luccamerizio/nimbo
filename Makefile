.PHONY: ingest ask test golden-check eval

ingest:
	python -m nimbo.ingest

ask:
	python -m nimbo.ask "$(Q)"

test:
	python -m pytest -q

golden-check:
	python eval/validate.py

eval:
	python eval/run.py --config vector
	python eval/run.py --config hybrid
	python eval/judge.py
	python eval/report.py
