"""Find the fewest bfi steps a program needs for one input.

Usage: python3 tools/steps_bf.py src/base64.bf 'abc'
Input is read with Python escapes (\\xff, \\n).
"""
import re
import subprocess
import sys

prog = sys.argv[1]
data = sys.argv[2].encode().decode("unicode_escape").encode("latin-1")


def ok(n):
    r = subprocess.run(["./tests/bfi", "-s", str(n), prog], input=data,
                       capture_output=True)
    if r.returncode == 0:
        return True
    err = r.stderr.decode("utf-8", errors="replace").strip()
    rest = err.removeprefix("bfi: " + prog + ": ")
    if re.fullmatch(r"line \d+ column \d+: gave up after \d+ steps", rest):
        return False
    sys.exit("bfi failed: " + err)


lo, hi = 0, 1
while not ok(hi):
    hi *= 2
while lo < hi:
    mid = (lo + hi) // 2
    if ok(mid):
        hi = mid
    else:
        lo = mid + 1
print(lo)
