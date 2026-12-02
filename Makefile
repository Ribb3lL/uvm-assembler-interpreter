.PHONY: test clean

test:
	pytest tests/

clean:
	rm -rf __pycache__ .pytest_cache .venv src/__pycache__ tests/__pycache__ *.bin *.xml
