"""Generate src/wc.bf: lines, words and bytes of stdin, formatted like GNU wc.

Usage: python3 tools/gen_wc.py > src/wc.bf

Tape: B = 4 is the input byte. Scratch: 1 w, 2 S (is space), 3 f (in a word,
kept between bytes), 5 y, 6 z, 7 e, 8 g, 9 h, 10 i (the last ones used while
printing). Counters are fixed at 12 digits (13 groups). Group j starts at
16 + 12j; counter k (0 lines, 1 words, 2 bytes) digit is 4 cells at
16 + 12j + 4k: m, v, s, c. Only the m of counter 0 is used, preset to 1 in every
group so that the walk back to B is [<x12].
Output: each number right aligned in 7 columns, separated by one space.
"""
B = 4
D = 12
pos = 0
out = []


def go(n):
    global pos
    out.append((">" if n > pos else "<") * abs(n - pos))
    pos = n


def emit(s):
    out.append(s)


def cell(k, j, off):
    return 16 + D * j + 4 * k + off


emit("wc counts lines words and bytes in standard input\n")
for j in range(13):
    go(cell(0, j, 0)); emit("+")
go(B)
emit("\n,[")
go(1); emit("+")
go(B); emit("-" * 10)


def test_zero():
    go(B); emit("[-"); go(5); emit("+"); go(6); emit("+"); go(B); emit("]")
    go(6); emit("[-"); go(B); emit("+"); go(6); emit("]")
    go(7); emit("+")
    go(5); emit("["); go(7); emit("-"); go(5); emit("[-]]")
    go(7); emit("["); go(2); emit("+"); go(7); emit("-]")
    go(B)


test_zero()
go(2); emit("[-"); go(cell(0, 0, 3)); emit("+"); go(2); emit("]")   # newline
go(B); emit("+")                    # x = b - 9
for k in range(5):
    test_zero()
    emit("-")
emit("-" * 18)
test_zero()
emit("-" * 128)
test_zero()
emit("[-]")
go(2); emit("[-"); go(1); emit("-"); go(3); emit("[-]"); go(2); emit("]")
go(1); emit("[-"); go(2); emit("+"); go(3)
emit("["); go(2); emit("-"); go(3); emit("[-]]+")
go(2); emit("["); emit("-"); go(cell(1, 0, 3)); emit("+"); go(2); emit("]")
go(1); emit("]")
go(cell(2, 0, 3)); emit("+")        # every byte counts

L = lambda n: "<" * n
R = lambda n: ">" * n
for k in range(3):
    go(cell(k, 0, 3))
    n = D + 2
    emit("[-" + L(2) + "-" * 9)
    emit(R(n) + "+" + L(n))
    emit("[" + R(n) + "-" + L(n) + "[->+<]>" + "+" * 10 + "<]")
    emit(">[-<+>]<")
    emit(R(n) + "]")
    emit(L(3 + 4 * k) + "[" + L(D) + "]")
    pos = B
emit(",]\n")

# printing
E, G, H, I, A, Bc = 7, 8, 9, 10, 5, 6
for k in range(3):
    if k:
        go(E); emit("+" * 32 + "." + "-" * 32)
    for j in range(D - 1, -1, -1):
        V = cell(k, j, 1)
        if j:
            go(V); emit("[-"); go(A); emit("+"); go(Bc); emit("+"); go(V); emit("]")
            go(Bc); emit("[-"); go(V); emit("+"); go(Bc); emit("]")
            go(A); emit("["); go(G); emit("[-]+"); go(A); emit("[-]]")
            go(G); emit("[-"); go(H); emit("+"); go(I); emit("+"); go(G); emit("]")
            go(I); emit("[-"); go(G); emit("+"); go(I); emit("]")
            go(E); emit("+")
            go(H); emit("[-"); go(V); emit("+" * 48 + "." + "-" * 48)
            go(E); emit("[-]"); go(H); emit("]")
            if j < 7:
                go(E); emit("[[-]" + "+" * 32 + ".[-]]")
            else:
                go(E); emit("[-]")
        else:
            go(V); emit("+" * 48 + "." + "-" * 48)
    go(G); emit("[-]")
go(E); emit("+" * 10 + ".[-]")
print("".join(out), end="")
