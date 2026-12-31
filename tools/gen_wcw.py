"""Generate src/wc-w.bf: count words (runs of non space bytes) in stdin.

Usage: python3 tools/gen_wcw.py > src/wc-w.bf

Tape (absolute cells): B = 4 is the input byte. Cells 0 to 3 and 5 to 7 are
scratch. Cell 1 = w, cell 2 = S (is space), cell 3 = f (inside a word, kept
between bytes), cell 5 = y, 6 = z, 7 = e. The decimal counter is the same as
in gen_wcl.py, shifted so digit j (0 least significant) has m at 8+4j, then
v, s, c. Space is bytes 9 to 13, 32 and 160 (GNU wc counts 0xa0). A word starts when a non space byte
follows a space (f was 0), which sets the carry c0 = cell 11.
"""
B = 4
pos = 0
out = []


def go(n):
    global pos
    out.append((">" if n > pos else "<") * abs(n - pos))
    pos = n


def emit(s):
    out.append(s)


emit("wc w counts words in standard input\n")
go(B + 4); emit("+"); go(B)
emit("\n,[")
go(1); emit("+")                    # w = 1
go(B)
emit("-" * 9)                       # x = b - 9


def test_zero():
    """If x is zero then S = 1. Leaves x alone. Pointer ends on x."""
    go(B); emit("[-"); go(5); emit("+"); go(6); emit("+"); go(B); emit("]")
    go(6); emit("[-"); go(B); emit("+"); go(6); emit("]")
    go(7); emit("+")
    go(5); emit("["); go(7); emit("-"); go(5); emit("[-]]")
    go(7); emit("["); go(2); emit("+"); go(7); emit("-]")
    go(B)


for k in range(5):
    test_zero()
    emit("-")
emit("-" * 18)
test_zero()
emit("-" * 128)                     # x = b - 160 (0xa0 is a space to GNU wc)
test_zero()
emit("[-]")
# S set: not a word byte, so w = 0 and f = 0
go(2); emit("[-"); go(1); emit("-"); go(3); emit("[-]"); go(2); emit("]")
# w set: word byte. g is cell 2, set unless f was already set
go(1); emit("[-"); go(2); emit("+"); go(3)
emit("[" ); go(2); emit("-"); go(3); emit("[-]]+")
go(2); emit("["); emit("-"); go(B + 7); emit("+"); go(2); emit("]")
go(1); emit("]")
go(B + 7)
# increment loop, pointer on c_j holding 1 when a carry arrives
L = lambda n: "<" * n
R = lambda n: ">" * n
emit("[-" + L(3) + "[-]+" + R(3))
emit(L(2) + "-" * 9)
emit(R(6) + "+" + L(6))
emit("[" + R(6) + "-" + L(6) + "[->+<]>" + "+" * 10 + "<]")
emit(">[-<+>]<")
emit(R(6) + "]")
emit(L(7) + "[" + L(4) + "]")       # back to B
pos = B
emit(",]\n")
emit(R(4) + "[" + R(4) + "]" + L(4))
emit("[>" + "+" * 48 + "." + L(5) + "]")
emit("+" * 10 + ".\n")
print("".join(out), end="")
