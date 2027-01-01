"""Try src/md5sum.bf on a few inputs: python3 tools/try_md5.py [sizes...]

Sizes are byte counts of inputs made of the bytes 1 to 255 in turn.
Prints OK or the difference, and the time taken.
"""
import hashlib
import subprocess
import sys
import time

sizes = [int(a) for a in sys.argv[1:]] or [0, 1, 3, 55, 56, 63, 64, 65, 120]
failed = False
for n in sizes:
    data = bytes((i * 7 + 1) % 255 + 1 for i in range(n))
    want = hashlib.md5(data).hexdigest().encode() + b"  -\n"
    t = time.time()
    r = subprocess.run(["./tests/bfi", "src/md5sum.bf"], input=data,
                       capture_output=True)
    dt = time.time() - t
    ok = r.returncode == 0 and r.stdout == want and not r.stderr
    print(n, "OK" if ok else "FAIL", "%.2fs" % dt)
    if not ok:
        failed = True
        print("  want", want)
        print("  got ", r.stdout, r.stderr[:200], "status", r.returncode)
sys.exit(1 if failed else 0)
