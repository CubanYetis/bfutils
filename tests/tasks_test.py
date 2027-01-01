"""Compare src/<task>.bf, run in tests/bfi, with the GNU tool it imitates.

Usage: tasks_test.py [TASK]
Tests TASK, if given, and every task ticked in TASKS.md.
"""

import os
import random
import re
import resource
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BFI = os.path.join(ROOT, "tests", "bfi")

TIMEOUT = 60            # seconds for each case
SHOWN = 10              # failures printed for each task
SPARE_OUTPUT = 1 << 20  # bytes a program may print beyond what is expected

# What each task is compared with. None means no output, whatever the input.
ORACLES = {
    "true": None,
    "cat": ["cat"],
    "wc-l": ["wc", "-l"],
    "wc-c": ["wc", "-c"],
    "wc-w": ["wc", "-w"],
    "wc": ["wc"],
    "base64": ["base64"],
    "uniq": ["uniq"],
    "md5sum": ["md5sum"],
    "tac": ["tac"],
    "head": ["head"],
    "fold": ["fold"],
}

# The most Brainfuck instructions a task may use, comments not counted. These
# files also have to fit in 80 columns.
LIMITS = {"tac": 400, "head": 400, "fold": 3000}

SEED = 20261224
SPACES = b" \t\n\v\f\r"
LETTERS = b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
HIGH = bytes(range(0x80, 0x100))


def make_cases():
    """Return a list of (description, input), with the simplest first."""
    cases = [
        ("empty", b""),
        ("one letter", b"a"),
        ("one newline", b"\n"),
        ("one space", b" "),
        ("one byte, 0x01", b"\x01"),
        ("one byte, 0xff", b"\xff"),
        ("one line", b"hello\n"),
        ("one line, no trailing newline", b"hello"),
        ("two lines, no trailing newline", b"one two\nthree"),
        ("only newlines", b"\n" * 7),
        ("only spaces", b" " * 20),
        ("only spaces and tabs", b"  \t\t \t   \t"),
        ("runs of spaces and tabs", b"  one \t two\t\t\tthree  \n\t \tfour    five \t\n"),
        ("blank lines between words", b"\n\none\n\n\ntwo\n\n"),
        ("every kind of space", b"a b\tc\nd\ve\ff\rg"),
        ("Windows line endings", b"one\r\ntwo\r\n"),
        ("control characters", b"\x01 \x02\x03\n\x1b\x7f \x08\n"),
        ("high bytes", b"caf\xc3\xa9 \xff\xfe \x80\n\xe2\x82\xac\n"),
        ("0xa0, which GNU wc counts as a space", b"a\xa0b"),
        ("every byte but NUL", bytes(range(1, 256))),
        ("every byte but NUL, each between two letters",
         b"".join(b"a%cb " % byte for byte in range(1, 256))),
        ("Brainfuck", b"+[>,.<-]\n"),
    ]

    # Neighbouring lines which are the same, or nearly.
    long = b"x" * 300
    cases += [
        ("repeated lines", b"a\na\na\nb\nb\na\n"),
        ("repeated last line, no trailing newline", b"a\nb\nb"),
        ("repeated blank lines", b"\n\na\n\n\n\nb\n\n"),
        ("lines that start the same", b"ab\nabc\nab\na\nab\n"),
        ("lines that end the same", b"xab\nab\nb\nyb\n"),
        ("lines that differ by one", b"abc\nabd\nbbd\nbcd\n"),
        ("lines that differ only in case or spaces", b"a\nA\na \n a\na\ta\na a\n"),
        ("long lines, the last byte different", long + b"a\n" + long + b"b\n" + long + b"b\n"),
        ("lines 256 bytes different in length", b"\n" + b"x" * 256 + b"\n\n" + b"x" * 512 + b"\n"),
    ]

    # Where base64 pads or starts a new line, and where MD5 needs another block.
    for n in 1, 2, 3, 4, 55, 56, 57, 58, 63, 64, 65, 114, 115, 119, 120, 128:
        cases.append((f"{n} different bytes", bytes(range(33, 33 + n))))

    # Either side of head's 10 lines, with and without the last newline.
    for n in 9, 10, 11, 12:
        text = b"".join(b"line %d\n" % i for i in range(1, n + 1))
        cases += [(f"{n} different lines", text),
                  (f"{n} different lines, no trailing newline", text[:-1])]

    # Where fold starts a new line: 80 columns, which these move through oddly.
    for n in 79, 80, 81, 160, 161:
        cases.append((f"a line {n} wide", b"x" * n + b"\n"))
    for n in 0, 1, 7, 8, 71, 72, 73, 79, 80:
        cases.append((f"a tab after {n} columns", b"x" * n + b"\ty\n"))
    cases += [
        ("only tabs", b"\t" * 25 + b"\n"),
        ("backspaces at the edge", b"x" * 80 + b"\b\b\b" + b"y" * 10 + b"\n"),
        ("a carriage return in a long line", b"x" * 75 + b"\r" + b"y" * 90 + b"\n"),
    ]

    # Where the decimal output gets a digit longer.
    for n in 9, 10, 99, 100, 999, 1000, 9999, 10000, 99999, 100000:
        cases.append((f"{n} one-letter lines", b"a\n" * n))

    # Where 8-bit and 16-bit counters wrap.
    for n in 255, 256, 257, 65535, 65536, 65537:
        cases.append((f"{n} bytes, one word", b"x" * n))
        cases.append((f"{n} newlines", b"\n" * n))
        cases.append((f"{n} words on one line", b" ".join([b"x"] * n)))

    # Descriptions here leave the sizes out, because nobody has written them
    # down. They are printed if a case fails.
    rng = random.Random(SEED)

    def mixture(size, letters, high, spaces, newlines):
        kinds = rng.choices((LETTERS, HIGH, SPACES, b"\n"),
                            (letters, high, spaces, newlines), k=size)
        return bytes(rng.choice(kind) for kind in kinds)

    for i in range(1, 9):
        cases.append((f"random text {i}",
                      mixture(rng.randrange(300, 9000), 70, 5, 20, 5)))
    for i in range(1, 4):
        cases.append((f"random bytes {i}",
                      bytes(rng.randrange(1, 256) for _ in range(rng.randrange(300, 9000)))))
    lines = [mixture(rng.randrange(0, 4), 80, 10, 0, 10) + b"\n" for _ in range(12)]
    cases.append(("random lines with a lot of repeats",
                  b"".join(rng.choice(lines) * rng.randrange(1, 4) for _ in range(rng.randrange(300, 900)))))
    cases.append(("big random text", mixture(rng.randrange(140000, 200000), 80, 5, 10, 5)))
    cases.append(("big random text, mostly short words",
                  mixture(rng.randrange(300000, 400000), 50, 5, 40, 5)))
    cases.append(("big random text, mostly short lines",
                  mixture(rng.randrange(300000, 400000), 45, 5, 5, 45)))

    assert not any(b"\0" in data for _, data in cases)
    return cases


def find_gnu(tool):
    """Return the path of the GNU version of a tool, or exit.

    Ubuntu 26.04's own wc and cat are the Rust ones, and GNU's have a gnu prefix.
    GNU wc before 9.5 didn't count unprintable characters as words, so the right
    answers would depend on the machine.
    """
    for name in "gnu" + tool, tool:
        path = shutil.which(name)
        if path:
            version = subprocess.run([path, "--version"], capture_output=True).stdout
            match = re.search(rb"GNU coreutils\D*(\d+)\.(\d+)", version)
            if match and (int(match[1]), int(match[2])) >= (9, 5):
                return path
    sys.exit(f"tests: no {tool} from GNU coreutils 9.5 or later on this machine")


def expected_output(command, data):
    if command is None:
        return b""
    # Always a pipe: GNU wc pads its columns differently if stdin is a file.
    result = subprocess.run(command, input=data, capture_output=True, check=True,
                            env={"LC_ALL": "C"})
    assert not result.stderr, result.stderr
    return result.stdout


def run_bf(program, data, output_limit):
    """Return (stdout, problem, hopeless).

    problem is None if the program ran to the end. hopeless means it had to be
    stopped, so there is no point spending as long on the next case.
    """
    def limits():
        # An endless loop with a . in it would otherwise fill the disk.
        resource.setrlimit(resource.RLIMIT_FSIZE, (output_limit, output_limit))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    with tempfile.TemporaryFile() as stdout:
        problem, hopeless = None, False
        try:
            result = subprocess.run([BFI, program], input=data, stdout=stdout,
                                    stderr=subprocess.PIPE, timeout=TIMEOUT,
                                    preexec_fn=limits)
            if result.returncode or result.stderr:
                message = result.stderr.decode(errors="replace").strip()
                problem = message or f"killed by signal {-result.returncode}"
                hopeless = "gave up after" in message
        except subprocess.TimeoutExpired:
            problem, hopeless = f"timed out after {TIMEOUT} seconds", True
        stdout.seek(0)
        output = stdout.read()
    if len(output) >= output_limit:
        problem, hopeless = "far too much output", True
    return output, problem, hopeless


def excerpt(output, start):
    text = repr(output[start:start + 40])[1:]
    if start:
        text = f"...{text} from byte {start}"
    if len(output) > start + 40:
        text += f"... ({len(output)} bytes)"
    return text


def show_failure(task, description, data, expected, actual, problem):
    print(f"FAIL {task}: {description} ({len(data)} bytes in)")
    # Start just before the first difference, or big outputs all look the same.
    same = len(os.path.commonprefix([expected, actual]))
    start = same - 10 if same > 30 else 0
    print(f"    expected: {excerpt(expected, start)}")
    print(f"    actual:   {excerpt(actual, start)}")
    if problem:
        print(f"    {problem}")


def test_task(task, cases):
    """Return True if every case passes."""
    program = os.path.join(ROOT, "src", task + ".bf")
    if os.path.islink(program) or not os.path.isfile(program):
        print(f"FAIL {task}: src/{task}.bf is missing, or isn't an ordinary file")
        return False

    if task in LIMITS:
        with open(program, "rb") as file:
            lines = file.read().splitlines()
        size = sum(line.count(c) for line in lines for c in b"+-<>[],.")
        if size > LIMITS[task]:
            print(f"FAIL {task}: {size} instructions, and the limit is {LIMITS[task]}")
            return False
        if max(map(len, lines), default=0) > 80:
            print(f"FAIL {task}: a line is over 80 characters")
            return False

    command = ORACLES[task]
    if command:
        command = [find_gnu(command[0]), *command[1:]]

    failures = 0
    for number, (description, data) in enumerate(cases, 1):
        expected = expected_output(command, data)
        actual, problem, hopeless = run_bf(program, data, len(expected) + SPARE_OUTPUT)
        if actual == expected and not problem:
            continue
        failures += 1
        if failures <= SHOWN or hopeless:
            show_failure(task, description, data, expected, actual, problem)
        if hopeless:
            print(f"{task}: stopped there, with {len(cases) - number} cases not tried")
            return False
    if failures > SHOWN:
        print(f"{task}: and {failures - SHOWN} more failures")
    print(f"{task}: {len(cases) - failures} of {len(cases)} passed")
    return failures == 0


def read_tasks():
    """Return {task: ticked} from TASKS.md, or exit if any line is unclear.

    Skipping a line it couldn't read would mean skipping that task's tests.
    """
    tasks = {}
    with open(os.path.join(ROOT, "TASKS.md"), encoding="utf-8") as file:
        for line in file:
            if not re.match(r"\s*[-*+]\s*\[", line):
                continue
            match = re.match(r"- \[([ xX])\] ([a-z0-9-]+):", line)
            if not match:
                sys.exit(f"tests: can't read this line of TASKS.md: {line.strip()}")
            tick, task = match.groups()
            if task in tasks or task not in ORACLES:
                sys.exit(f"tests: {task} is in TASKS.md twice, or has no test")
            tasks[task] = tick != " "
    if set(tasks) != set(ORACLES):
        sys.exit("tests: TASKS.md is missing " + ", ".join(sorted(set(ORACLES) - set(tasks))))
    return tasks


def main():
    tasks = read_tasks()
    wanted = [task for task, ticked in tasks.items() if ticked]
    if len(sys.argv) > 1:
        if sys.argv[1] not in tasks:
            sys.exit(f"tests: no task called '{sys.argv[1]}' in TASKS.md")
        if sys.argv[1] not in wanted:
            wanted.append(sys.argv[1])
    if not wanted:
        print("tasks: none ticked in TASKS.md, so none tested")
        return

    cases = make_cases()
    failed = [task for task in wanted if not test_task(task, cases)]
    if failed:
        sys.exit("FAILED: " + ", ".join(failed))


sys.stdout.reconfigure(line_buffering=True)
main()
