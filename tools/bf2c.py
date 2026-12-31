"""Translate Brainfuck to C, for the machine in CLAUDE.md.

Usage: bf2c.py FILE.bf > FILE.c

This makes programs quicker to run. It knows nothing about what any of them do,
and the tests don't use it.
"""

import re
import sys

HEADER = """\
#include <stdio.h>
#include <stdlib.h>

#define TAPE_CELLS (64 * 1024 * 1024)

static unsigned char tape[TAPE_CELLS];

static void off_the_tape(void)
{
    fflush(stdout);
    fputs("moved off the end of the tape\\n", stderr);
    exit(1);
}

static int read_byte(void)
{
    int c = getchar();

    if (c != EOF)
        return c;
    if (ferror(stdin)) {
        fflush(stdout);
        fputs("cannot read stdin\\n", stderr);
        exit(1);
    }
    return 0;
}

int main(void)
{
    long cell = 0;

"""

FOOTER = """\
    return fflush(stdout) != 0 || ferror(stdout);
}
"""


def translate(source):
    lines = []
    depth = 0
    code = re.sub(r"[^][<>+.,-]", "", source)
    for match in re.finditer(r"\[-\]|\++|-+|<+|>+|[][.,]", code):
        token = match[0]
        n = len(token)
        if token == "[-]":
            statement = "tape[cell] = 0;"
        elif token[0] == "+":
            statement = f"tape[cell] += {n % 256};"
        elif token[0] == "-":
            statement = f"tape[cell] -= {n % 256};"
        elif token[0] == ">":
            statement = f"if ((cell += {n}) >= TAPE_CELLS) off_the_tape();"
        elif token[0] == "<":
            statement = f"if ((cell -= {n}) < 0) off_the_tape();"
        elif token == ".":
            statement = "putchar(tape[cell]);"
        elif token == ",":
            statement = "tape[cell] = read_byte();"
        elif token == "[":
            statement = "while (tape[cell]) {"
        else:
            depth -= 1
            if depth < 0:
                sys.exit("bf2c: ] without a [")
            statement = "}"
        lines.append("    " * (depth + 1) + statement + "\n")
        if token == "[":
            depth += 1
    if depth:
        sys.exit("bf2c: [ without a ]")
    return HEADER + "".join(lines) + FOOTER


if len(sys.argv) != 2:
    sys.exit("usage: bf2c.py FILE.bf > FILE.c")
# latin-1 accepts any bytes at all, and comments can contain any bytes at all.
with open(sys.argv[1], encoding="latin-1") as file:
    sys.stdout.write(translate(file.read()))
