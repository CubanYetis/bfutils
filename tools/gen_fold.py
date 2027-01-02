"""Generate src/fold.bf: python3 tools/gen_fold.py > src/fold.bf

Column is kept as q (whole tab stops), r (0 to 7 past the stop) and their
mirrors Z = 10 minus q and S = 8 minus r. A line is full when Z is 0.
"""
import sys

C, Q, Z, R, S, X, Y, ZA, NA, Z2, N2, T = range(12)
NAMES = {C: "byte", Q: "q", Z: "z", R: "r", S: "s", X: "x", Y: "y",
         ZA: "stage zero flag", NA: "stage other flag", Z2: "zero flag",
         N2: "other flag", T: "scratch"}

out = []
P = 0


def emit(ops, comment):
    line = f"{ops:<24}{comment}"
    assert len(line) <= 80, line
    assert not any(ch in comment for ch in "+-<>[],."), comment
    out.append(line.rstrip())


def go(n):
    global P
    if n != P:
        ch = ">" if n > P else "<"
        emit(ch * abs(n - P), "go to " + NAMES[n])
    P = n


def op(ops, comment):
    emit(ops, comment)


def add(n, k, what=""):
    go(n)
    emit(("+" if k > 0 else "-") * abs(k), (what or ("add to " if k > 0 else "subtract from ") + NAMES[n]))


def clear(n):
    go(n)
    emit("[-]", "clear " + NAMES[n])


def setv(n, k):
    clear(n)
    add(n, k, "set " + NAMES[n] + " to " + str(k))


def open_(n, what):
    go(n)
    emit("[", what)


def close(n, what):
    go(n)
    emit("]", what)


def copy(src, dst):
    open_(src, "copy loop")
    add(src, -1, "take one from " + NAMES[src])
    add(dst, 1, "give one to " + NAMES[dst])
    add(Y, 1, "and one to y")
    close(src, "end copy loop")
    open_(Y, "restore loop")
    add(Y, -1, "take one from y")
    add(src, 1, "give it back to " + NAMES[src])
    close(Y, "end restore loop")


def ifelse(cell, zero, other):
    """Run zero() if cell is 0, else other(). Cell is kept."""
    copy(cell, X)
    add(Z2, 1, "arm zero flag")
    open_(X, "test loop")
    clear(X)
    add(Z2, -1, "not zero")
    add(N2, 1, "was other")
    close(X, "end test loop")
    if zero:
        open_(Z2, "if zero")
        add(Z2, -1, "clear zero flag")
        zero()
        close(Z2, "end if zero")
    else:
        clear(Z2)
    if other:
        open_(N2, "if other")
        add(N2, -1, "clear other flag")
        other()
        close(N2, "end if other")
    else:
        clear(N2)


def ifnz(cell, body):
    copy(cell, X)
    open_(X, "if not zero")
    clear(X)
    body()
    close(X, "end if not zero")


def reset():
    clear(Q)
    setv(Z, 10)
    clear(R)
    setv(S, 8)


def newline_out():
    setv(T, 10)
    go(T)
    emit(".", "print newline")
    clear(T)


def full_check():
    def brk():
        newline_out()
        reset()
    ifelse(Z, brk, None)


def print_const(k):
    add(C, k, "make the byte")
    go(C)
    emit(".", "print it")


def bs():
    def back():
        add(R, -1, "one column back")
        add(S, 1, "one more to the stop")

    def prev():
        def body():
            add(Q, -1, "previous stop")
            add(Z, 1, "mirror")
            add(R, 7, "seven past the stop")
            add(S, -7, "one to the stop")
        ifnz(Q, body)
    ifelse(R, prev, back)
    print_const(8)


def tab():
    full_check()
    add(Q, 1, "next stop")
    add(Z, -1, "mirror")
    clear(R)
    setv(S, 8)
    print_const(9)


def nl():
    reset()
    print_const(10)


def cr():
    reset()
    print_const(13)


def other():
    full_check()
    add(R, 1, "one column on")
    add(S, -1, "one less to the stop")

    def wrap():
        clear(R)
        add(S, 8, "eight to the next stop")
        add(Q, 1, "next stop")
        add(Z, -1, "mirror")
    ifelse(S, wrap, None)
    print_const(13)


def stage(k, handler, rest):
    add(C, -k, "test byte")
    copy(C, X)
    add(ZA, 1, "arm stage zero")
    open_(X, "stage test loop")
    clear(X)
    add(ZA, -1, "not zero")
    add(NA, 1, "was other")
    close(X, "end stage test")
    open_(ZA, "if matched")
    add(ZA, -1, "clear flag")
    handler()
    close(ZA, "end matched")
    open_(NA, "if not matched")
    add(NA, -1, "clear flag")
    rest()
    close(NA, "end not matched")


def main():
    setv(S, 8)
    setv(Z, 10)
    go(C)
    emit(",", "read first byte")
    emit("[", "loop while bytes")
    stage(8, bs, lambda: stage(1, tab, lambda: stage(1, nl, lambda: stage(
        3, cr, other))))
    go(C)
    emit(",", "read next byte")
    emit("]", "end of loop")


main()
print("fold at 80 columns and tabs move to the next multiple of eight")
print("backspace goes back one and return goes to column zero")
print("\n".join(out))
