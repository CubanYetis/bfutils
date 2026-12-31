"""Generate src/uniq.bf: drop lines equal to the line before.

Usage: python3 tools/gen_uniq.py > src/uniq.bf

Tape: cells 0 to 6 are zero and only used to stop the walk back. Node i (one
per byte of the line, newline included) is 7 cells from 7 + 7i:
  0 m  is 1 for every node of the line being read (walk back marker)
  1 p  byte of the previous line, overwritten by the current line as read
  2 c  byte just read
  3 f  differs flag, carried forward from node to node
  4 t  scratch, ends as n which is 1 unless this byte is the newline
  5 k  loop flag, 1 on the node about to be handled
  6 u  scratch
A final line without newline gets a newline, like GNU uniq. Nodes past the end
of a shorter line keep old bytes but are never looked at: the newline in p
ends every comparison and the print.
"""
import re

M, P, C, F, T, K, U = range(7)
S = 7
lines = []
pos = 0          # pointer, relative to the base of the current node


def go(x, note=None):
    global pos
    s = (">" if x > pos else "<") * abs(x - pos)
    pos = x
    return s


def emit(code, note):
    assert re.fullmatch(r"[A-Za-z0-9 ]+", note), note
    lines.append(code.ljust(40) + note)


def at(cell, code, note):
    emit(go(cell) + code, note)


def setpos(x):
    global pos
    pos = x


# program start: go to node 0 and read the first byte
emit(">" * 7, "to node zero")
setpos(0)
at(C, ",", "read first byte")
emit("[", "for each line")
at(K, "+", "loop flag on first node")
emit("[", "for each byte of the line")
at(K, "-", "clear loop flag")
at(M, "[-]+", "mark node")
at(T, "[-]", "clear t")
at(U, "[-]", "clear u")
at(P, "[->>>+<<<]", "move p to t")
at(C, "[-<+>>>>>+<<<<]", "copy c to p and u")
at(T, "[->>-<<]", "u becomes c minus old p")
at(U, "[[-]<<<[-]+>>>]", "if u set differs flag")
at(P, "[->>>+>>+<<<<<]", "copy p to t and u")
at(T, "[-<<<+>>>]", "put p back")
at(U, "-" * 10, "u minus newline")
at(U, "[[-]<<+>>]", "t is 1 if not newline")
at(U, "+", "u is 1 for now")
at(T, "[->+>-<<]", "u is 0 if t is set else 1")
at(K, "[-<+>]", "put t back")
at(T, "[", "if not newline")
at(F, "[->>>>>>>+<<<<<<<]", "carry flag to next node")
at(T + S, "[-]", "clear next t")
at(U + S, "[-]", "clear next u")
at(T + S, "+", "flag for end of file")
at(C + S, ",", "read next byte")
at(C + S, "[->>>>+<<<<>>[-]<<]", "move byte to u and clear flag")
at(T + S, "[-<<++++++++++>>]", "at end of file use newline")
at(U + S, "[-<<<<+>>>>]", "move byte back to c")
at(K + S, "+", "loop flag on next node")
at(T + S, "", "stop on next t")
emit("]", "end if")
setpos(T)   # the else path stops here, the if path one node on
setpos(T)
emit(">", "to loop flag")
setpos(K)
emit("]", "end of line")
at(F, "[", "if the line differs")
emit("-", "clear flag")
emit("<<<", "to mark of last node")
emit("[<<<<<<<]", "walk back to start")
emit(">" * 11, "to t of node zero")
emit("[<<<.>>>>>>>>>>]", "print bytes before the newline")
emit("<<<.", "print the newline")
emit("<[<<<<<<<]", "walk back to start")
emit(">>>", "to a cell that is zero")
emit("]", "end if")
emit("<<<", "to start or to mark of last node")
emit("[<<<<<<<]", "walk back to start")
emit(">" * 9, "to c of node zero")
emit(",", "read first byte of next line")
emit("]", "end for each line")

print("uniq drops lines equal to the line before")
print("\n".join(lines))
