-include .env
export

.PHONY: configure-poetry
configure-poetry:
	poetry config virtualenvs.in-project true \
	&& poetry config virtualenvs.options.always-copy true \
	&& poetry config virtualenvs.create true \


.PHONY: install
install:
	make configure-poetry && poetry install --no-root --all-extras


.PHONY: run
run:
	poetry run python -m uvicorn src.main:app --host 0.0.0.0 --port 8002 --reload


.PHONY: lint-init
lint-init:
	$(RUN) lintrunner init --config='./.linter.toml'


.PHONY: lint
lint:
	$(RUN) lintrunner --force-color lint -a --config='./.linter.toml' -vv