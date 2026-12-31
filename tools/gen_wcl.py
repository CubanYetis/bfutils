"""Generate src/wc-l.bf: count newlines in a 10 digit decimal counter.

Usage: python3 tools/gen_wcl.py > src/wc-l.bf

Tape: cell 0 is the input byte. Digit j (0 is least significant) uses cells
p, p+1, p+2 with p = 1 + 3j: value-10, scratch, flag.
"""
N = 10
L = lambda n: "<" * n
R = lambda n: ">" * n


def inc(j):
    """Pointer on f_j, which is 1 if a carry arrives. Ends on f_j or f_j+3."""
    s = "[-"
    if j > 0:
        s += L(5) + "-" * 10 + R(5)          # previous digit wrapped to zero
    s += L(2) + "+"                           # v += 1
    if j < N - 1:
        s += R(5) + "+" + L(5)                # assume carry
        s += "[" + R(5) + "-" + L(5) + "[->+<]]"   # nonzero: no carry
        s += ">[-<+>]<"                       # restore v
        s += R(5) + inc(j + 1) + L(3)
    else:
        s += R(2)
    return s + "]"


out = "wc l counts newlines in standard input\n"
out += R(1) + ("-" * 10 + R(3)) * N + L(1 + 3 * N) + "\n"
out += ",["
out += R(3) + "+" + L(3) + "-" * 10 + "[" + R(3) + "-" + L(3) + "[-]]"
out += R(3) + inc(0) + L(3)
out += ",]\n"
# print: most significant first, skipping leading zeros
out += R(1 + 3 * (N - 1))
for j in range(N - 1, -1, -1):
    out += "++++++++++"                       # v = digit
    if j > 0:
        out += "[->+<]>[-<+>>[-]+<]>[-<<" + "+" * 48 + "." + R(2) + L(3) + "+" + R(3) + "]"
        out += L(5)
    else:
        out += "+" * 48 + "."
out += L(1) + "+" * 10 + ".\n"
print(out, end="")
