"""Debug src/md5sum.bf: python3 tools/dbg_md5.py N_BYTES STOP_AT_READ

Feeds N_BYTES bytes (as try_md5.py does), stops just before the
STOP_AT_READ-th comma runs, and prints the hash state words, the block
counter and some flags read off the tape. Compare with the true state.
"""
import struct
import sys

R, ORG = 39, 1000
n = int(sys.argv[1])
stop = int(sys.argv[2])
data = bytes((i * 7 + 1) % 255 + 1 for i in range(n))
src = open("src/md5sum.bf").read()
code = [c for c in src if c in "+-<>[],."]
# collapse runs
ops = []
for c in code:
    if ops and ops[-1][0] == c and c in "+-<>":
        ops[-1][1] += 1
    else:
        ops.append([c, 1])
jump = {}
st = []
for i, (c, _) in enumerate(ops):
    if c == "[":
        st.append(i)
    elif c == "]":
        j = st.pop()
        jump[i] = j
        jump[j] = i
tape = bytearray(200000)
p = pc = 0
inp = list(data)
reads = 0
out = bytearray()
steps = 0
while pc < len(ops):
    c, k = ops[pc]
    if c == "+":
        tape[p] = (tape[p] + k) & 255
    elif c == "-":
        tape[p] = (tape[p] - k) & 255
    elif c == ">":
        p += k
    elif c == "<":
        p -= k
    elif c == "[":
        if not tape[p]:
            pc = jump[pc]
    elif c == "]":
        if tape[p]:
            pc = jump[pc]
    elif c == ",":
        reads += 1
        if reads == stop:
            break
        tape[p] = inp.pop(0) if inp else 0
    else:
        out.append(tape[p])
    pc += 1
    steps += 1


def cell(f, r=0):
    return ORG + R * r + f


print("steps", steps, "reads", reads)
for w in range(4):
    v = sum(tape[cell(33 + w, i)] << i for i in range(32))
    odd = [i for i in range(32) if tape[cell(33 + w, i)] > 1]
    print("h%d" % w, "%08x" % v, "nonbinary", odd)
print("BC", sum(tape[cell(38, i)] << i for i in range(32)))
print("GO FF F2 F3", tape[10], tape[11], tape[12], tape[13])
# The flag NE and the count jc travel from byte to byte. When stopped at a
# read, p is the c cell of that byte: field 16 + g, record 8 * jb + 1. NE is
# one record before it and jc two records after it.
rec, fld = divmod(p - ORG, R)
if reads == stop and 16 <= fld < 32 and rec % 8 == 1:
    print("NE jc", tape[cell(fld, rec - 1)], tape[cell(fld, rec + 2)],
          "(word %d byte %d)" % (fld - 16, rec // 8))
else:
    print("NE jc: not stopped at a byte read")
nz = [(i, tape[i]) for i in range(len(tape)) if tape[i]]
print("nonzero cells", len(nz))
