# bfutils

Coreutils, rewritten in Brainfuck. You are usually running unattended.

- The utilities are `src/<name>.bf`. All the real work happens there, never in the translator or a wrapper.
- The machine: 8-bit wrapping cells, tape starts at cell 0 and grows right, `,` leaves 0 at EOF. So input containing NUL bytes is out of scope.
- `make check TASK=<name>` is the only definition of done. It runs `src/<name>.bf` in the reference interpreter in `tests/`.
- Don't edit `tests/`, `wrappers/`, `Makefile`, `TASKS.md`, this file or any config. Changes there are thrown away.
- The loop ticks a task off in `TASKS.md` when its tests pass. That tick is expected: leave it alone, and do not mention it in `NOTES.md` or review replies.
- Macros and scripts go in `tools/`. Commit the expanded `.bf`, because that is what people come to see.
- Lay `.bf` files out to be read: one step per line, each with a short comment in letters and spaces, and no line over 80 characters.
- Punctuation in `.bf` comments is executed. Letters, digits and spaces are safe.
- Read `NOTES.md` before starting and update it before finishing: tape layout, what worked, what didn't. Keep it under 100 lines.
- Don't commit or push. The loop does that.
