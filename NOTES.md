# NOTES

- Read CLAUDE.md first. Done = `make check TASK=<name>`.
- src/ and NOTES.md did not exist initially.
- true: src/true.bf is a comment of only letters and spaces (no BF commands, no punctuation), so it does nothing and exits 0.
- tools/bf2c.py exists (translator); not needed for true or cat.
- cat: src/cat.bf is `,[.,]` after a letters-and-spaces comment. Uses only cell 0. It relies on `,` leaving 0 at EOF, so NUL input is out of scope.
- Unverified: Bash was denied in the sessions that wrote true and cat, so neither `make check TASK=true` nor `make check TASK=cat` was run. Run them first next time. Bash was denied again in the CodeRabbit review pass, so cat is still unverified.
- TASKS.md is not ours to edit (changes are discarded); the cat tick was reverted.
