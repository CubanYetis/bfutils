import re
p = "tools/gen_fold.py"
s = open(p).read()
s = s.replace('    add(N2, 1, "arm other flag")\n', '')
s = s.replace('add(N2, -1, "not other")', 'add(N2, 1, "was other")')
s = s.replace('    add(NA, 1, "arm stage other")\n', '')
s = s.replace('add(NA, -1, "not other")', 'add(NA, 1, "was other")')
open(p, "w").write(s)
