"""Debug helper: python3 tools/trace_bf.py PROGRAM.bf INPUT_TEXT [MAXHITS]

Runs the program on INPUT_TEXT (with \\n escapes understood). On an error, or
at the end, prints the tape. Also prints the pointer each time the program
reaches the start of a source line, for the first MAXHITS lines reached.
"""
import sys

src = open(sys.argv[1]).read()
data = sys.argv[2].encode().decode("unicode_escape").encode("latin1")
maxhits = int(sys.argv[3]) if len(sys.argv) > 3 else 0
code = [c for c in src if c in "+-<>[],."]
lineof, line, idx = [], 1, 0
for ch in src:
    if ch == "\n":
        line += 1
    elif ch in "+-<>[],.":
        lineof.append(line)
stack, jump = [], {}
for i, c in enumerate(code):
    if c == "[":
        stack.append(i)
    elif c == "]":
        if not stack:
            sys.exit("line %d: ] without a [" % lineof[i])
        j = stack.pop()
        jump[i], jump[j] = j, i
if stack:
    sys.exit("line %d: [ without a ]" % lineof[stack[-1]])
tape, ptr, pc, inp, out = [0] * 4000, 0, 0, 0, []
prevline, hits = 0, 0
while pc < len(code):
    if lineof[pc] != prevline and hits < maxhits:
        hits += 1
        print("line", lineof[pc], "ptr", ptr, "tape", tape[7:30])
    prevline = lineof[pc]
    c = code[pc]
    if c == "+": tape[ptr] = (tape[ptr] + 1) % 256
    elif c == "-": tape[ptr] = (tape[ptr] - 1) % 256
    elif c == ">":
        ptr += 1
        if ptr >= len(tape):
            tape.extend([0] * len(tape))
    elif c == "<":
        ptr -= 1
        if ptr < 0:
            print("left of cell 0 at line", lineof[pc], "pc", pc, code[pc - 12:pc + 1])
            print("tape", tape[:40])
            break
    elif c == "[":
        if not tape[ptr]: pc = jump[pc]
    elif c == "]":
        if tape[ptr]: pc = jump[pc]
    elif c == ",":
        tape[ptr] = data[inp] if inp < len(data) else 0
        inp += 1
    elif c == ".":
        out.append(tape[ptr])
    pc += 1
print("output", bytes(out))
print("tape", tape[:40])
