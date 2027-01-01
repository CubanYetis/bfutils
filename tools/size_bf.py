"""Show where the bytes of a generated .bf go: python3 tools/size_bf.py FILE

Groups lines by their comment and prints the biggest groups.
"""
import collections
import re
import sys

total = collections.Counter()
count = collections.Counter()
for line in open(sys.argv[1]):
    parts = re.split(r"\s{2,}", line.strip(), maxsplit=1)
    comment = parts[-1]
    total[comment] += len(line)
    count[comment] += 1
print(sum(total.values()), "bytes", sum(count.values()), "lines")
for name, n in total.most_common(25):
    print("%8d %6d  %s" % (n, count[name], name))
