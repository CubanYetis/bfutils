"""Print the MD5 state after the first 64 byte block of the test input.

python3 tools/true_md5_state.py N_BYTES   (same input as try_md5.py)
"""
import math
import struct
import sys

n = int(sys.argv[1])
data = bytes((i * 7 + 1) % 255 + 1 for i in range(n))
K = [int(abs(math.sin(i + 1)) * 2 ** 32) for i in range(64)]
S = [7, 12, 17, 22] * 4 + [5, 9, 14, 20] * 4 + [4, 11, 16, 23] * 4 + \
    [6, 10, 15, 21] * 4
M = struct.unpack("<16I", data[:64].ljust(64, b"\0")) if n >= 64 else None
if M is None:
    print("need 64 bytes or more")
    sys.exit()
a0, b0, c0, d0 = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476
a, b, c, d = a0, b0, c0, d0
for i in range(64):
    if i < 16:
        f, g = (b & c) | (~b & d), i
    elif i < 32:
        f, g = (d & b) | (~d & c), (5 * i + 1) % 16
    elif i < 48:
        f, g = b ^ c ^ d, (3 * i + 5) % 16
    else:
        f, g = c ^ (b | ~d), 7 * i % 16
    f = (f + a + K[i] + M[g]) & 0xFFFFFFFF
    a, d, c = d, c, b
    b = (b + ((f << S[i]) | (f >> (32 - S[i])))) & 0xFFFFFFFF
print(" ".join("%08x" % ((x + y) & 0xFFFFFFFF)
               for x, y in zip((a0, b0, c0, d0), (a, b, c, d))))
