.PHONY: test doctor lint verify demo

test:
	python -m unittest discover -s tests -q

doctor:
	python -m promptlens doctor

lint:
	python -m promptlens lint configs

demo:
	python -m promptlens demo

verify:
	python scripts/verify_all.py
