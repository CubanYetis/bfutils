"""Print which single bytes make GNU wc -w treat a byte as a space."""
import shutil
import subprocess

wc = shutil.which("gnuwc") or shutil.which("wc")
for i in range(1, 256):
    r = subprocess.run([wc, "-w"], input=b"a" + bytes([i]) + b"b",
                       capture_output=True, env={"LC_ALL": "C"})
    if r.stdout.strip() != b"1":
        print(hex(i), r.stdout.strip())
