"""Generate src/base64.bf: python3 tools/gen_base64.py > src/base64.bf

See NOTES.md for the tape layout.
"""
import re
import sys

A, B, C, FB, FC, W, N, EL = 0, 1, 2, 3, 4, 5, 6, 7
F, G = 14, 15           # scratch, zero between uses
H = 16                  # bit leaving a halving
O = 30                  # output character
GE = [90, 91, 92, 93]   # flags: at least 26, 52, 62, 63
TEMP0 = 100             # boolean temporaries, used as a stack

lines = []
pos = 0
stack = []
temp_top = TEMP0


def line(ops, comment):
    assert re.fullmatch(r"[A-Za-z0-9 ]+", comment), comment
    s = ops.ljust(44) + comment
    assert len(s) <= 80, s
    lines.append(s)


def goto(n):
    global pos
    d = n - pos
    s = (">" if d > 0 else "<") * abs(d)
    pos = n
    while len(s) > 30:             # long walks get lines of their own
        lines.append(s[:30].ljust(44) + "walk to cell " + str(n))
        s = s[30:]
    return s


def op(cell, s, comment):
    line(goto(cell) + s, comment)


def lb(cell, comment):
    line(goto(cell) + "[", comment)
    stack.append(cell)


def rb(comment):
    cell = stack.pop()
    line(goto(cell) + "]", comment)


def addconst(cell, delta, tmp, what):
    sign = "+" if delta > 0 else "-"
    n = abs(delta)
    if n <= 12:
        op(cell, sign * n, what)
        return
    best = None
    for a in range(2, 40):
        for b in range(2, 40):
            r = n - a * b
            if r < 0:
                continue
            cost = a + b + r
            if best is None or cost < best[0]:
                best = (cost, a, b, r)
    _, a, b, r = best
    op(tmp, "+" * a, what + " loop count")
    lb(tmp, what + " loop")
    op(cell, sign * b, what + " step")
    op(tmp, "-", what + " count down")
    rb(what + " end")
    if r:
        op(cell, sign * r, what + " rest")


def bit(k, i):
    return 40 + 8 * k + i


def qcell(k, i):
    return 70 + 8 * k + i


def halve(src, dst, bitcell, tag):
    """dst += src div 2, bitcell += src mod 2, src cleared."""
    lb(src, tag + " per unit")
    op(src, "-", tag + " take one")
    op(G, "+", tag + " toggle flag")
    lb(bitcell, tag + " was odd")
    op(bitcell, "-", tag + " bit off")
    op(G, "-", tag + " flag off")
    op(dst, "+", tag + " half up")
    rb(tag + " was odd end")
    lb(G, tag + " was even")
    op(G, "-", tag + " flag off")
    op(bitcell, "+", tag + " bit on")
    rb(tag + " was even end")
    rb(tag + " unit end")


def split_bits(k, src):
    cur = src
    for i in range(7):
        nxt = bit(k, 7) if i == 6 else qcell(k, i)
        halve(cur, nxt, bit(k, i), "byte %d bit %d" % (k, i))
        cur = nxt


# Boolean expressions: ("b", cell), ("and", x, y), ("or", x, y).
def ev(expr, dst, tag):
    """dst (zero) := 0 or 1, the value of expr. Bits are not changed."""
    global temp_top
    kind = expr[0]
    if kind == "b":
        lb(expr[1], tag + " copy")
        op(dst, "+", tag + " to result")
        op(G, "+", tag + " to save")
        op(expr[1], "-", tag + " drain")
        rb(tag + " copy end")
        lb(G, tag + " restore")
        op(expr[1], "+", tag + " back")
        op(G, "-", tag + " drain save")
        rb(tag + " restore end")
        return
    x1, x2 = temp_top, temp_top + 1
    temp_top += 2
    ev(expr[1], x1, tag)
    ev(expr[2], x2, tag)
    if kind == "and":
        lb(x1, tag + " and left")
        op(x1, "-", tag + " left off")
        lb(x2, tag + " and right")
        op(x2, "-", tag + " right off")
        op(dst, "+", tag + " both")
        rb(tag + " and right end")
        rb(tag + " and left end")
        op(x2, "[-]", tag + " clear right")
    else:
        lb(x1, tag + " or left")
        op(x1, "-", tag + " left off")
        op(dst, "[-]+", tag + " one")
        rb(tag + " or left end")
        lb(x2, tag + " or right")
        op(x2, "-", tag + " right off")
        op(dst, "[-]+", tag + " one")
        rb(tag + " or right end")
    temp_top -= 2


def all_of(*cells):
    e = ("b", cells[0])
    for c in cells[1:]:
        e = ("and", e, ("b", c))
    return e


def emit_start(tag):
    op(F, "+", tag + " wrap flag")
    lb(W, tag + " column test")
    op(F, "[-]", tag + " not full")
    op(G, "+", tag + " column save")
    op(W, "-", tag + " column drain")
    rb(tag + " column test end")
    lb(G, tag + " column restore")
    op(W, "+", tag + " column back")
    op(G, "-", tag + " column drain save")
    rb(tag + " column restore end")
    lb(F, tag + " line full")
    op(F, "-", tag + " full flag off")
    addconst(O, 10, G, tag + " newline code")
    op(O, ".", tag + " print newline")
    op(O, "[-]", tag + " clear code")
    addconst(W, 76, G, tag + " column reset")
    rb(tag + " line full end")
    op(W, "-", tag + " count column")
    op(N, "[-]+", tag + " pending newline")


def encode(bits, tag):
    """bits: six cells, most significant first. They are used up."""
    emit_start(tag)
    b5, b4, b3, b2, b1, b0 = bits
    ev(("or", ("b", b5),
        ("and", ("and", ("b", b4), ("b", b3)),
         ("or", ("b", b2), ("b", b1)))), GE[0], tag + " ge 26")
    ev(("and", ("and", ("b", b5), ("b", b4)),
        ("or", ("b", b3), ("b", b2))), GE[1], tag + " ge 52")
    ev(all_of(b5, b4, b3, b2, b1), GE[2], tag + " ge 62")
    ev(all_of(b5, b4, b3, b2, b1, b0), GE[3], tag + " ge 63")
    addconst(O, 65, G, tag + " base letter")
    for i, c in enumerate(reversed(bits)):
        lb(c, tag + " bit %d" % i)
        op(c, "-", tag + " bit off")
        op(O, "+" * (1 << i), tag + " weight")
        rb(tag + " bit end")
    for g, delta, name in zip(GE, (6, -75, -15, 3), ("26", "52", "62", "63")):
        lb(g, tag + " at least " + name)
        op(g, "-", tag + " flag off")
        addconst(O, delta, G, tag + " shift " + name)
        rb(tag + " at least " + name + " end")
    op(O, ".", tag + " print char")
    op(O, "[-]", tag + " clear char")


def pad(tag):
    emit_start(tag)
    addconst(O, 61, G, tag + " equals code")
    op(O, ".", tag + " print equals")
    op(O, "[-]", tag + " clear char")


def branch(flag, tag, then, other):
    op(EL, "+", tag + " else flag")
    lb(flag, tag + " if set")
    op(EL, "-", tag + " not else")
    then()
    op(flag, "-", tag + " flag off")
    rb(tag + " if end")
    lb(EL, tag + " else")
    op(EL, "-", tag + " else off")
    other()
    rb(tag + " else end")


def flag(src, dst, tag):
    lb(src, tag + " copy loop")
    op(dst, "[-]+", tag + " set flag")
    op(G, "+", tag + " save")
    op(src, "-", tag + " drain")
    rb(tag + " copy end")
    lb(G, tag + " restore")
    op(src, "+", tag + " back")
    op(G, "-", tag + " drain save")
    rb(tag + " restore end")


lines.append("base64 encoder generated by tools gen base64 py")
addconst(W, 76, G, "column start")
op(A, ",", "read first byte")
lb(A, "per group")
op(B, ",", "read second byte")
op(C, ",", "read third byte")
flag(B, FB, "second present")
flag(C, FC, "third present")
split_bits(0, A)
split_bits(1, B)
split_bits(2, C)
a = [bit(0, i) for i in range(8)]
b = [bit(1, i) for i in range(8)]
c = [bit(2, i) for i in range(8)]
encode([a[7], a[6], a[5], a[4], a[3], a[2]], "out one")
encode([a[1], a[0], b[7], b[6], b[5], b[4]], "out two")
branch(FB, "third char",
       lambda: encode([b[3], b[2], b[1], b[0], c[7], c[6]], "out three"),
       lambda: pad("pad three"))
branch(FC, "fourth char",
       lambda: encode([c[5], c[4], c[3], c[2], c[1], c[0]], "out four"),
       lambda: pad("pad four"))
op(A, ",", "read next first byte")
rb("group end")
lb(N, "final newline")
op(N, "-", "pending off")
addconst(O, 10, G, "final code")
op(O, ".", "print final newline")
op(O, "[-]", "clear code")
rb("final newline end")
sys.stdout.write("\n".join(lines) + "\n")
