"""Generate src/wc-l.bf: count newlines in an unbounded decimal counter.

Usage: python3 tools/gen_wcl.py > src/wc-l.bf

Tape: cell 0 is the input byte. Digit j (0 is least significant) uses four
cells at p = 4 + 4j: m (1 if the digit exists), v (0 to 9), s (scratch),
c (carry into this digit). Digits that do not exist yet are all zero cells to
the right of the top digit, so a carry out of the top digit makes a new one.
"""
L = lambda n: "<" * n
R = lambda n: ">" * n

import sys
BYTES = sys.argv[1:] == ["c"]   # argument c: count every byte (wc-c)
out = ("wc c counts bytes in standard input\n" if BYTES
       else "wc l counts newlines in standard input\n")
out += R(4) + "+" + L(4) + "\n"                    # digit 0 exists
out += ",["
if BYTES:
    out += "[-]" + R(7) + "+" + L(7)                # c0 = 1 for every byte
else:
    out += R(7) + "+" + L(7) + "-" * 10            # c0 = 1 if byte is newline
    out += "[" + R(7) + "-" + L(7) + "[-]]"
out += R(7)
# increment loop, pointer on c_j holding 1 when a carry arrives
out += "[-" + L(3) + "[-]+" + R(3)                 # digit j exists
out += L(2) + "-" * 9                              # v = v + 1 - 10
out += R(6) + "+" + L(6)                           # assume carry out
out += "[" + R(6) + "-" + L(6) + "[->+<]>" + "+" * 10 + "<]"   # no wrap
out += ">[-<+>]<"                                  # restore v
out += R(6) + "]"
out += L(7) + "[" + L(4) + "]"                     # back to cell 0
out += ",]\n"
# print from the top digit down; the top digit is never zero unless alone
out += R(4) + "[" + R(4) + "]" + L(4)
out += "[>" + "+" * 48 + "." + L(5) + "]"
out += "+" * 10 + ".\n"
print(out, end="")
