#!/usr/bin/env python3
"""Generate src/wc-l.bf. Usage: python3 tools/gen_wc_l.py > src/wc-l.bf

UNTESTED: written in a session where Bash was denied, so never run.

Tape: c0 input, c1 flag (also "started" when printing), then 7 digit groups
of 3 cells (d, a, b) starting at cell 2. Each d holds digit-10 so that zero
means carry. Seven digits cover the largest test (about 400000 newlines).
"""
N = 7
P = [2 + 3 * i for i in range(N)]
out = []
pos = 0


def go(n):
    global pos
    out.append((">" if n > pos else "<") * abs(n - pos))
    pos = n


def emit(s):
    out.append(s)


def check(i):
    """pos at d of digit i, just incremented. Handle carry. Ends at b of i."""
    p = P[i]
    emit("[->+>+<<]")                       # a = b = d, d = 0
    go(p + 2); emit("[-"); go(p); emit("+"); go(p + 2); emit("]")  # restore d
    emit("+")                               # b = 1
    go(p + 1); emit("[")                    # a nonzero: not a carry
    go(p + 2); emit("-"); go(p + 1); emit("[-]]")
    go(p + 2)
    emit("[-")                              # carry
    go(p); emit("-" * 10)
    if i > 0:
        go(P[i - 1]); emit("+")
        check(i - 1)
        go(p + 2)
    emit("]")


def main():
    emit("wc l counts newlines in standard input\n")
    for p in P:
        go(p); emit("-" * 10)
    go(0)
    emit(",[")
    emit("-" * 10)
    go(1); emit("+"); go(0)
    emit("[")
    go(1); emit("-"); go(0); emit("[-]]")
    go(1); emit("[-")
    go(P[-1]); emit("+")
    check(N - 1)
    go(1); emit("]")
    go(0); emit(",]")
    s = 1
    for i in range(N - 1):
        p = P[i]
        go(p); emit("+" * 10)
        emit("[-"); go(p + 1); emit("+"); go(p + 2); emit("+"); go(p); emit("]")
        go(p + 2); emit("[-"); go(p); emit("+"); go(p + 2); emit("]")
        go(p + 1); emit("[-"); go(s); emit("[-]+"); go(p + 1); emit("]")
        go(s); emit("[-"); go(p + 1); emit("+"); go(p + 2); emit("+"); go(s); emit("]")
        go(p + 2); emit("[-"); go(s); emit("+"); go(p + 2); emit("]")
        go(p + 1); emit("[-"); go(p); emit("+" * 48 + "."); go(p + 1); emit("]")
    p = P[-1]
    go(p); emit("+" * 58 + ".")
    go(p + 1); emit("+" * 10 + ".")
    print("".join(out))


main()
