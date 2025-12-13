.PHONY: test lint package-extension

test:
	python3 -m unittest discover -s project/tests -p "test_*.py" -v

lint:
	flake8 project/src project/tests

package-extension:
	@echo "No extension packaging step configured in Makefile. Use CI or npm scripts."
