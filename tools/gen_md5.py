"""Generate src/md5sum.bf: python3 tools/gen_md5.py > src/md5sum.bf

See NOTES.md for the tape layout. Every bit of every word is its own cell
(0 or 1). Words are fields of 39 cell records, one record per bit, and the
bit loops walk from record to record.
"""
import math
import re
import sys

R = 39                  # cells in a record
ORG = 1000              # cell of record 0, field 0


def cell(f, r=0):
    return ORG + R * r + f


# Fields of a record. 0 to 15 are the message words M0 to M15.
W0 = 16                 # a, b, c, d live in fields 16 to 19 (they rotate)
FK, FCY, FT, FTT, FX, FE, FU = 20, 21, 22, 23, 24, 25, 26
FS = 33                 # digest state h0 to h3 in fields 33 to 36
FMK = 37                # ones in records 0 to 31, loop marker
FBC = 38                # block counter, bit k in record k
GO = 10                 # global cells
FF, F2, F3 = 11, 12, 13
NEG, JCG = 14, 15       # not at end of input, bytes counted: kept between blocks

WALKCAP = 74            # cells of walking on a line of its own
WALKS = {}
lines = []
pos = 0


def flush_line(cur, comment):
    assert re.fullmatch(r"[A-Za-z0-9 ]+", comment), comment
    assert len(comment) <= 22, comment
    if len(cur) < 24:
        cur = cur.ljust(24)
    s = cur + "  " + comment
    assert len(s) <= 80, s
    lines.append(s)


def G(c):
    return ("g", c)


def S(s):
    return ("s", s)


def emit(tokens, comment):
    global pos
    parts = []
    for kind, v in tokens:
        if kind == "g":
            assert v >= 0
            d = v - pos
            if d:
                parts.append(("w", (">" if d > 0 else "<") * abs(d)))
            pos = v
        else:
            parts.append(("o", v))
    st = {"cur": "", "op": False}

    def fl():
        if st["cur"]:
            if not st["op"]:
                WALKS[comment] = WALKS.get(comment, 0) + 1
            flush_line(st["cur"], comment if st["op"] else "walk")
        st["cur"] = ""
        st["op"] = False

    opcap = 78 - len(comment)       # room for a line that has an op
    for kind, s in parts:
        if kind == "w":
            while s:
                if len(st["cur"]) >= WALKCAP:
                    fl()
                cap = opcap if st["op"] else WALKCAP
                if len(st["cur"]) >= cap:
                    fl()
                    cap = WALKCAP
                take = s[:cap - len(st["cur"])]
                st["cur"] += take
                s = s[len(take):]
        else:
            if st["cur"] and len(st["cur"]) + len(s) > opcap:
                fl()
            while s:
                if len(st["cur"]) >= opcap:
                    fl()
                take = s[:opcap - len(st["cur"])]
                st["cur"] += take
                s = s[len(take):]
                st["op"] = True
    fl()


def move(src, dsts, comment):
    t = [G(src), S("[-")]
    for d, sg in dsts:
        t += [G(d), S(sg)]
    t += [G(src), S("]")]
    emit(t, comment)


def copy(src, dsts, tmp, comment):
    move(src, list(dsts) + [(tmp, "+")], comment)
    move(tmp, [(src, "+")], "restore")


def split(t, bit, carry, depth, comment="split"):
    """t is 0 to depth. Leaves t = 0, bit gets t mod 2, carry gets t div 2."""
    for lvl in range(depth):
        toks = [G(t), S("[-"), G(bit), S("+" if lvl % 2 == 0 else "-")]
        if lvl % 2 == 1 and carry is not None:
            toks += [G(carry), S("+")]
        emit(toks, comment)
    emit([G(t), S("]" * depth)], "end split")


def bitloop(body, marker, stride, n, comment="loop"):
    global pos
    emit([G(marker), S("[")], comment + " start")
    body()
    emit([G(marker), S(">" * stride)], "next")
    pos = marker + stride
    emit([S("]")], comment + " end")
    pos = marker + n * stride


def clear_carry():
    emit([G(cell(FCY, 32)), S("[-]")], "clear carry out")


def ladder(c, n, adj, comment="rung"):
    for k in range(1, n + 1):
        emit([G(c), S("[-")] + adj(k), comment)
    emit([G(c), S("]" * n)], "close rungs")


# ---------------------------------------------------------------- rounds
KT = [int(abs(math.sin(i + 1)) * 2 ** 32) for i in range(64)]
SH = [7, 12, 17, 22] * 4 + [5, 9, 14, 20] * 4 + [4, 11, 16, 23] * 4 + \
     [6, 10, 15, 21] * 4
T_, X_, E_, U_ = cell(FTT), cell(FX), cell(FE), cell(FU)


def fun(stage, B, C, D):
    if stage in (0, 1):
        sel, yes, no = (B, C, D) if stage == 0 else (D, B, C)
        copy(sel, [(X_, "+")], U_, "copy selector")
        emit([G(E_), S("+")], "else flag")
        emit([G(X_), S("[-"), G(E_), S("-")], "if selector")
        copy(yes, [(T_, "+")], U_, "add yes")
        emit([G(X_), S("]")], "end if")
        emit([G(E_), S("[-")], "else")
        copy(no, [(T_, "+")], U_, "add no")
        emit([G(E_), S("]")], "end else")
    elif stage == 2:
        copy(B, [(E_, "+")], U_, "sum b")
        copy(C, [(E_, "+")], U_, "sum c")
        copy(D, [(E_, "+")], U_, "sum d")
        split(E_, T_, None, 3, "xor")
    else:
        emit([G(X_), S("+")], "one")
        copy(D, [(X_, "-")], U_, "minus d")
        copy(B, [(X_, "+")], U_, "plus b")
        emit([G(X_), S("[")], "if nonzero")
        emit([G(X_), S("[-]"), G(E_), S("+")], "or is one")
        emit([G(X_), S("]")], "end if")
        copy(C, [(E_, "+")], U_, "add c")
        split(E_, T_, None, 3, "xor")


def round_(i, roles):
    pa, pb, pc, pd = roles
    stage, s, g = i // 16, SH[i], [i, 5 * i + 1, 3 * i + 5, 7 * i][i // 16] % 16
    k = KT[i]
    t = T_
    toks = []
    for b in range(32):
        if k >> b & 1:
            toks += [G(cell(FK, b)), S("+")]
    emit(toks, "load constant %d" % i) if False else None
    # load K a few bits per line
    toks = [toks[j:j + 2] for j in range(0, len(toks), 2)][::-1]
    toks = [x for pair in toks for x in pair]     # high bits first
    for j in range(0, len(toks), 6):
        emit(toks[j:j + 6], "set k bits")

    def pass1():
        move(cell(pa), [(t, "+")], "a to t")
        move(cell(FCY), [(t, "+")], "carry to t")
        move(cell(FK), [(t, "+")], "k to t")
        copy(cell(g), [(t, "+")], U_, "m to t")
        fun(stage, cell(pb), cell(pc), cell(pd))
        split(t, cell(FT), cell(FCY, 1), 7)

    bitloop(pass1, cell(FMK), R, 32, "pass one")
    clear_carry()

    def pass2():
        move(cell(FT, -s), [(t, "+")], "rot low")
        move(cell(FT, 32 - s), [(t, "+")], "rot high")
        copy(cell(pb), [(t, "+")], U_, "b to t")
        move(cell(FCY), [(t, "+")], "carry to t")
        split(t, cell(pa), cell(FCY, 1), 3)

    bitloop(pass2, cell(FMK), R, 32, "pass two")
    clear_carry()
    return (pd, pa, pb, pc)


def add_into_state(w):
    def body():
        move(cell(FS + w), [(T_, "+")], "h to t")
        move(cell(W0 + w), [(T_, "+")], "w to t")
        move(cell(FCY), [(T_, "+")], "carry to t")
        split(T_, cell(FS + w), cell(FCY, 1), 3)
    bitloop(body, cell(FMK), R, 32, "add state")
    clear_carry()


def main():
    global pos
    IV = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476]
    emit([G(0)], "start")
    lines.clear()
    lines.append("md5sum reads stdin and prints its md5 hash then two spaces")
    lines.append("and a dash like md5sum does so see the notes for the layout")
    # --- setup
    toks = []
    for i in range(32):
        toks += [G(cell(FMK, i)), S("+")]
    for j in range(0, len(toks), 6):
        emit(toks[j:j + 6], "loop marker bits")
    toks = [G(cell(16 + g, 70)) if False else G(cell(16 + g, 70)) for g in range(16)]
    tk = []
    for g in range(16):
        tk += [G(cell(16 + g, 70)), S("+")]
    for j in range(0, len(tk), 6):
        emit(tk[j:j + 6], "byte loop marker")
    for w in range(4):
        tk = []
        for b in range(32):
            if IV[w] >> b & 1:
                tk += [G(cell(FS + w, b)), S("+")]
        for j in range(0, len(tk), 6):
            emit(tk[j:j + 6], "initial hash")
    emit([G(NEG), S("+")], "not at end of input")
    emit([G(GO), S("+")], "go flag")
    emit([G(GO), S("[")], "block loop")

    # --- read one block
    emit([G(cell(16 + 14, 4)), S("+")], "mark byte 56")
    move(NEG, [(cell(16, 0), "+")], "flag to loop")
    move(JCG, [(cell(16, 3), "+")], "count to loop")

    def V(jb, v):
        return cell(16, 8 * jb + v)

    def Bc(jb, b):
        return cell(0, 8 * jb + b)

    def bytes_body():
        toks = []
        for k in range(32):
            toks += [G(cell(0, k)), S("[-]")]
        for j in range(0, len(toks), 6):
            emit(toks[j:j + 6], "clear word bits")
        for jb in range(4):
            NE, c, y, jc, sp, q, z = [V(jb, v) for v in range(7)]
            move(NE, [(z, "+")], "flag to z")
            if jb == 0:
                emit([G(sp), S("[-")], "if byte 56")
                copy(z, [(q, "+")], y, "save flag")
                emit([G(sp), S("]")], "end if")
            emit([G(z), S("[-"), G(NE), S("+"), G(y), S("+")], "read a byte")
            emit([G(c), S(",")], "read")

            def adj(k):
                toks = []
                diff = k ^ (k - 1)
                for b in range(8):
                    if diff >> b & 1:
                        toks += [G(Bc(jb, b)), S("+" if k >> b & 1 else "-")]
                if k == 1:
                    toks += [G(y), S("-"), G(jc), S("+")]
                return toks
            ladder(c, 255, adj, "byte rung")
            emit([G(y), S("[-"), G(NE), S("-"), G(Bc(jb, 7)), S("+")],
                 "end of input")
            emit([G(y), S("]")], "end if")
            emit([G(z), S("]")], "end if reading")
            if jb < 3:
                move(NE, [(V(jb + 1, 0), "+")], "carry flag")
                move(jc, [(V(jb + 1, 3), "+")], "carry count")
            else:
                move(NE, [(cell(17, 0), "+")], "carry flag")
                move(jc, [(cell(17, 3), "+")], "carry count")

    bitloop(bytes_body, cell(16, 70), 1, 16, "word loop")
    # after the loop the carried values sit at the g = 16 cells
    move(cell(32, 0), [(NEG, "+")], "flag back")
    move(cell(32, 3), [(JCG, "+")], "count back")
    # F = 1 if the length fits in this block
    emit([G(FF), S("+")], "final guess")
    emit([G(cell(30, 5)), S("[-"), G(FF), S("-"), G(cell(30, 5)), S("]")],
         "not final if flag")
    copy(FF, [(F2, "+")], F3, "copy final")
    emit([G(F2), S("[-")], "if final")

    def jadj(k):
        toks = []
        diff = k ^ (k - 1)
        for b in range(6):
            if diff >> b & 1:
                toks += [G(cell(14, 3 + b)), S("+" if k >> b & 1 else "-")]
        return toks
    ladder(JCG, 63, jadj, "length rung")

    def lenbody():
        move(cell(FBC), [(cell(14, 9), "+")], "block count bit")
    bitloop(lenbody, cell(FMK), R, 32, "length loop")
    # counter bits 23 to 31 landed in records 32 to 40 of field 14: they
    # belong to records 0 to 8 of M15, the high length word
    for j in range(9):
        move(cell(14, 32 + j), [(cell(15, j), "+")], "high length bit")
    emit([G(F2), S("]")], "end if final")

    # --- rounds
    def copybody():
        for w in range(4):
            copy(cell(FS + w), [(cell(W0 + w), "+")], U_, "state to work")
    bitloop(copybody, cell(FMK), R, 32, "load state")
    roles = (16, 17, 18, 19)
    for i in range(64):
        roles = round_(i, roles)
    assert roles == (16, 17, 18, 19)
    for w in range(4):
        add_into_state(w)

    # --- after a full block count it
    copy(NEG, [(F2, "+")], F3, "copy flag")
    emit([G(F2), S("[-")], "if full block")
    emit([G(JCG), S("[-]")], "count restarts")
    emit([G(cell(FCY, 0)), S("+")], "carry in")

    def bcbody():
        move(cell(FBC), [(T_, "+")], "count to t")
        move(cell(FCY), [(T_, "+")], "carry to t")
        split(T_, cell(FBC), cell(FCY, 1), 3)
    bitloop(bcbody, cell(FMK), R, 32, "count blocks")
    clear_carry()
    emit([G(F2), S("]")], "end if full")
    emit([G(FF), S("[-"), G(GO), S("-"), G(FF), S("]")], "stop if final")
    emit([G(GO), S("]")], "end block loop")

    # --- print the digest
    for q in range(4):
        emit([G(cell(28, 8 * q)), S("+")], "print marker")
    for w in range(4):
        def pbody(w=w):
            lo, hi, o = cell(30), cell(31), cell(29)
            for b in range(8):
                wt = 1 << (b % 4)
                move(cell(FS + w, b), [((hi if b >= 4 else lo), "+" * wt)],
                     "nibble bit")
            for n in (hi, lo):
                emit([G(o), S("+" * 48)], "char zero")

                def padj(k):
                    return [G(o), S("+" + ("+" * 39 if k == 10 else ""))]
                ladder(n, 15, padj, "digit rung")
                emit([G(o), S(".[-]")], "print digit")
        bitloop(pbody, cell(28), 8 * R, 4, "print byte")
    emit([G(cell(29)), S("+" * 32)], "space")
    emit([S("..")], "two spaces")
    emit([G(cell(29)), S("+" * 13)], "dash")
    emit([S(".")], "print dash")
    emit([G(cell(29)), S("[-]" + "+" * 10 + ".[-]")], "newline")

    sys.stdout.write("\n".join(lines) + "\n")
    if len(sys.argv) > 1:       # python3 tools/gen_md5.py stats > /dev/null
        for k, v in sorted(WALKS.items(), key=lambda kv: -kv[1])[:20]:
            sys.stderr.write("%6d walk lines before: %s\n" % (v, k))


main()
