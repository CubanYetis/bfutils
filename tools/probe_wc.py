"""Print which single bytes make GNU wc -w treat a byte as a space."""
import re
import shutil
import subprocess
import sys


def find_gnu_wc():
    """Same rule as tests/tasks_test.py: GNU coreutils 9.5 or later, else exit."""
    for name in "gnuwc", "wc":
        path = shutil.which(name)
        if path:
            version = subprocess.run([path, "--version"], capture_output=True).stdout
            match = re.search(rb"GNU coreutils\D*(\d+)\.(\d+)", version)
            if match and (int(match[1]), int(match[2])) >= (9, 5):
                return path
    sys.exit("probe_wc: no wc from GNU coreutils 9.5 or later on this machine")


wc = find_gnu_wc()
for i in range(1, 256):
    r = subprocess.run([wc, "-w"], input=b"a" + bytes([i]) + b"b",
                       capture_output=True, env={"LC_ALL": "C"})
    if r.stdout.strip() != b"1":
        print(hex(i), r.stdout.strip())
