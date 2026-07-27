PYTHON  := python3
PIP     := pip
FLAKE8  := flake8
MYPY    := mypy

MAIN    := a_maze_ing.py
SRC     := $(MAIN) maze_generator.py config.py display2.py
CONFIG  := config.txt
PACKAGE := mazegen

# Exact flags required by the subject (III.2 / III.3). Do not loosen
# these locally (e.g. via --max-line-length) — the grader's Moulinette
# runs the same commands, so any relaxed flags here only hide errors
# from us, not from evaluation.
MYPY_FLAGS := --warn-return-any --warn-unused-ignores \
              --ignore-missing-imports --disallow-untyped-defs \
              --check-untyped-defs

.PHONY: all install run debug lint lint-strict clean fclean re

all: install

install:
	$(PIP) install --editable . --break-system-packages

run:
	$(PYTHON) $(MAIN) $(CONFIG)

# Drops into pdb at the first line of the program, per the subject's
# requirement to run the main script in debug mode.
debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

lint:
	$(FLAKE8) $(SRC)
	$(MYPY) $(SRC) $(MYPY_FLAGS)

# Optional stricter check (III.2). Not required to pass, but worth
# running before submission to catch anything the relaxed flags miss.
lint-strict:
	$(FLAKE8) $(SRC)
	$(MYPY) $(SRC) --strict

clean:
	rm -rf __pycache__ .mypy_cache *.egg-info build dist
	find . -name "*.pyc" -delete

fclean: clean
	rm -f $(CONFIG:.txt=_output.txt) maze.txt
	$(PIP) uninstall -y $(PACKAGE) 2>/dev/null || true

re: fclean all