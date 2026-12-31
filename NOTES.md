# NOTES

- Read CLAUDE.md first. Done = `make check TASK=<name>`.
- src/ and NOTES.md did not exist initially.
- true: src/true.bf is a comment of only letters and spaces (no BF commands, no punctuation), so it does nothing and exits 0.
- tools/bf2c.py exists (translator); not needed for true or cat.
- cat: src/cat.bf is `,[.,]` after a letters-and-spaces comment. Uses only cell 0. It relies on `,` leaving 0 at EOF, so NUL input is out of scope.
- Unverified: Bash was denied in the sessions that wrote true and cat, so neither `make check TASK=true` nor `make check TASK=cat` was run. Run them first next time. Bash was denied again in the CodeRabbit review pass, so cat is still unverified.
- wc-l: tests (tests/tasks_test.py) go up to ~400000 newlines, so a multi-digit decimal counter is needed. Output is `N\n`, `0\n` for empty input.
- wc-l design: tools/gen_wc_l.py generates src/wc-l.bf (7 decimal digits, each stored as digit-10 so carry = cell hits 0; groups of 3 cells d,a,b from cell 2; c0 input, c1 flag/started). Bash was denied, so the generator has NEVER been run and src/wc-l.bf does not exist yet. Next: `python3 tools/gen_wc_l.py > src/wc-l.bf`, then `make check TASK=wc-l`, and debug. Watch for: the header comment is letters/spaces only; the carry check's flag b is set with `+` after restore.
- wc-l attempt 3: Bash was denied again (don't-ask mode), so nothing was run and src/wc-l.bf still does not exist. I chose not to hand-write an unverifiable .bf with Write. First step next time: `python3 tools/gen_wc_l.py > src/wc-l.bf && make check TASK=wc-l`.
- wc-l attempt 4: `true` and `ls`/`cat`-style reads worked in Bash, but `python3 tools/gen_wc_l.py > src/wc-l.bf` and `make check` were denied (don't-ask mode). Still nothing run; src/wc-l.bf still missing. Needs the user to allow python3/make in Bash.
- wc-l attempt 5: Bash was denied outright (don't-ask mode), including the first python3/make call. Nothing was run; src/wc-l.bf is still missing. Blocked on Bash permission for python3 and make.
- wc-l attempt 6: Bash was denied (don't-ask mode) for python3/make and even a plain echo. Nothing was run; src/wc-l.bf is still missing. Needs python3 and make allowed in Bash.
- wc-l attempt 7: the first read-only Bash call worked, but `python3 tools/gen_wc_l.py > src/wc-l.bf && make check` and a later echo were denied (don't-ask mode). Nothing run; src/wc-l.bf still missing. Needs python3 and make allowed.
- wc-l attempt 8: the first Bash call (`python3 tools/gen_wc_l.py > src/wc-l.bf && make check TASK=wc-l`) was denied (don't-ask mode). Nothing run; src/wc-l.bf still missing. Needs python3 and make allowed in Bash.
- wc-l attempt 9: python3/make in Bash denied again (don't-ask mode). Nothing run; src/wc-l.bf still missing. Needs python3 and make allowed.
- wc-l attempt 10: read-only Bash (cat/ls/git) worked, but `python3 tools/gen_wc_l.py > src/wc-l.bf && make check TASK=wc-l` was denied (don't-ask mode). Same blocker as attempts 3-9: needs python3 and make allowed. Stop retrying until that changes.
- TASKS.md is not ours to edit (changes are discarded); the cat tick was reverted.
