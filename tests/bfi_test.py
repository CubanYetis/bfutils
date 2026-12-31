"""Tests of the reference interpreter itself. If it is wrong, so is everything else."""

import os
import subprocess
import sys
import tempfile

BFI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bfi")

HELLO = (b"++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>---.+++++++..+++."
         b">>.<-.<.+++.------.--------.>>+.>++.")

# description, program, stdin, expected stdout
WORKS = [
    ("empty program", b"", b"ignored", b""),
    ("only comments", b"nothing to see here\n", b"", b""),
    ("hello world", HELLO, b"", b"Hello World!\n"),
    ("copies stdin", b",[.,]", b"hi\n\xff\x01", b"hi\n\xff\x01"),
    ("cells start at 0", b".>.", b"", b"\0\0"),
    ("0 minus 1 is 255", b"-.", b"", b"\xff"),
    ("255 plus 1 is 0", b"-+.", b"", b"\0"),
    ("a run of 256 pluses", b"+" * 256 + b".", b"", b"\0"),
    ("a run of 258 pluses", b"+" * 258 + b".", b"", b"\x02"),
    ("a run of 258 minuses", b"-" * 258 + b".", b"", b"\xfe"),
    ("[-] clears", b"+++++[-].", b"", b"\0"),
    ("[-] on 0", b"[-].", b"", b"\0"),
    ("[-] straight after a loop", b"++[->+<][-]>[-].", b"", b"\0"),
    ("[-] with a comment in it", b"+++[ - ].", b"", b"\0"),
    ("[+] clears", b"+++[+].", b"", b"\0"),
    ("a loop on 0 is skipped", b"[.[.].]+.", b"", b"\x01"),
    ("nested loops multiply", b"+++[>++++[>+<-]<-]>>.", b"", b"\x0c"),
    ("EOF leaves 0", b"+++,.", b"", b"\0"),
    ("EOF keeps leaving 0", b",.+,.+,.", b"A", b"A\0\0"),
    ("going back to cell 0", b"+>>><<<.", b"", b"\x01"),
    ("cells are independent", b"+>++>+++<<.>.>.", b"", b"\x01\x02\x03"),
    ("the tape goes past 65536", b"+" + b">" * 70000 + b".+." + b"<" * 70000 + b".",
     b"", b"\0\x01\x01"),
]

# description, program, stdout before it stops, text that must be in the message
FAILS = [
    ("[ alone", b"[", b"", b"without a ]"),
    ("] alone", b"]", b"", b"without a ["),
    ("brackets the wrong way round", b"][", b"", b"without a ["),
    ("one [ too many", b"[[-]", b"", b"without a ]"),
    ("one ] too many", b"[-]]", b"", b"without a ["),
    ("unbalanced programs don't start", b"+.[", b"", b"without a ]"),
    ("left of cell 0", b"<", b"", b"left of cell 0"),
    ("left of cell 0 and back", b"<>", b"", b"left of cell 0"),
    ("a run that goes left of cell 0", b"+.><<", b"\x01", b"left of cell 0"),
    ("endless loop", b"+[]", b"", b"gave up"),
    ("endless loop that misses 0", b"+[--]", b"", b"gave up"),
    ("runaway to the right", b"+[" + b">" * 1000 + b"+]", b"", b"last one"),
]


def run(program, stdin, *options):
    with tempfile.NamedTemporaryFile(suffix=".bf") as file:
        file.write(program)
        file.flush()
        result = subprocess.run([BFI, *options, file.name], input=stdin,
                                capture_output=True, timeout=60)
    return result.returncode, result.stdout, result.stderr


def main():
    failures = 0

    def check(name, ok, got):
        nonlocal failures
        if not ok:
            failures += 1
            print(f"FAIL bfi: {name}\n    got: {got}")

    for name, program, stdin, stdout in WORKS:
        got = run(program, stdin)
        check(name, got == (0, stdout, b""), got)

    for name, program, stdout, message in FAILS:
        got = run(program, b"", "-s", "1000000")
        check(name, got[0] == 1 and got[1] == stdout and message in got[2], got)

    # The limit is exact: two instructions fit in two steps and not in one.
    got = run(b"+.", b"", "-s", "2")
    check("just inside the step limit", got == (0, b"\x01", b""), got)
    got = run(b"+.", b"", "-s", "1")
    check("just past the step limit", got[0] == 1 and b"gave up" in got[2], got)

    # Adding one to the limit to allow for the end of the program would wrap to 0.
    got = run(b"+.", b"", "-s", str(2**64 - 1))
    check("the biggest step limit", got == (0, b"\x01", b""), got)

    got = subprocess.run([BFI, "/nonexistent.bf"], capture_output=True)
    check("missing file", got.returncode == 1 and got.stderr, got)

    total = len(WORKS) + len(FAILS) + 4
    print(f"bfi: {total - failures} of {total} passed")
    sys.exit(failures > 0)


main()
