# Tasks

Done from top to bottom, one PR each.

- [x] true: src/true.bf does nothing, successfully
- [x] cat: src/cat.bf copies stdin to stdout
- [x] wc-l: src/wc-l.bf prints the number of newlines in stdin, like wc -l
- [x] wc-c: src/wc-c.bf prints the number of bytes in stdin, like wc -c
- [x] wc-w: src/wc-w.bf prints the number of words in stdin, like wc -w
- [x] wc: src/wc.bf prints lines, words and bytes, formatted like wc reading stdin
- [x] uniq: src/uniq.bf drops lines that are the same as the line before, like uniq
- [ ] base64: src/base64.bf encodes stdin like base64, with a newline every 76 characters
- [ ] md5sum: src/md5sum.bf prints the MD5 of stdin, like md5sum reading stdin. Use a loop over bits and not one long unrolled program, and aim for under 1 MB
