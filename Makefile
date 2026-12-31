# make check TASK=x   test the interpreter, x, and every task ticked in TASKS.md
# make check          the same without x
# make build          turn every src/*.bf into bin/<name>

CFLAGS = -O2 -Wall -Wextra

PROGRAMS = $(patsubst src/%.bf,bin/%,$(wildcard src/*.bf))

.PHONY: check build clean always
.DELETE_ON_ERROR:

# TASK= with nothing after it is a mistake, not a request for no task, so it is
# passed on and refused.
check: tests/bfi
	python3 -I -B tests/bfi_test.py
	python3 -I -B tests/tasks_test.py $(if $(filter undefined,$(origin TASK)),,'$(TASK)')

# Always rebuilt, so that nobody is judged by an old or borrowed binary.
tests/bfi: tests/bfi.c always
	gcc $(CFLAGS) -o $@ $<

build: $(PROGRAMS)
	@echo "built: $(or $(PROGRAMS),nothing)"

bin/%: src/%.bf tools/bf2c.py
	@mkdir -p bin
	python3 tools/bf2c.py $< > $@.c
	gcc -O2 -o $@ $@.c

clean:
	rm -rf bin tests/bfi
