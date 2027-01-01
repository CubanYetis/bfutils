"""Show where the bytes of a generated .bf go: python3 tools/size_bf.py FILE

Groups lines by their comment and prints the biggest groups.
"""
import collections
import sys

total = collections.Counter()
count = collections.Counter()
for line in open(sys.argv[1]):
    comment = line[26:].strip() if len(line) > 26 else line.strip()
    comment = comment.split(" ")[0] if False else comment
    total[comment] += len(line)
    count[comment] += 1
print(sum(total.values()), "bytes", sum(count.values()), "lines")
for name, n in total.most_common(25):
    print("%8d %6d  %s" % (n, count[name], name))
