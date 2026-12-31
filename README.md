# bfutils

GNU coreutils, rewritten in Brainfuck.

The existing implementations are written in C, a language with 32 or more
keywords, several of which are to do with types. Brainfuck has eight
instructions and one type. There are no dependencies, no undefined behaviour,
and no use after free, there being no free.

## Status

See [TASKS.md](TASKS.md). A ticked utility is finished. An unticked one is not.
`true` is first, as it has the fewest requirements.

## Building

You need gcc, make and Python 3.

    make build
    printf 'one two\n' | bin/wc

`make build` translates each `src/<name>.bf` to C with `tools/bf2c.py`, and
compiles that to `bin/<name>`. The translator doesn't know what any of the
programs do.

Options and file arguments are not supported, because Brainfuck has no means of
finding out about them. Where an option matters it is part of the name, as in
`wc-l`.

## The machine

- Cells are 8 bits and wrap.
- The tape starts at cell 0 and grows right. Moving left of cell 0 is an error.
  So is moving right of cell 67,108,863, which has not come up.
- `,` leaves 0 in the cell at end of file. A NUL byte therefore looks like the
  end of the file, and input containing one is out of scope.

## Testing

    make check              # every ticked utility, and the interpreter
    make check TASK=wc-l    # the same, and wc-l whether or not it is ticked

Each utility is run in `tests/bfi`, a small interpreter, and its output is
compared byte for byte with that of the GNU tool under `LC_ALL=C`. The tests
don't use the translator. For `true`, the expected output is none.

A utility fails if its source is missing, if its output is wrong, if it moves
off the tape, or if it takes more than 60 seconds or 5 billion steps over one
input. The largest input is under 400 KB. Behaviour beyond that is a matter of
conjecture.

Three things about GNU `wc` which are not our decision:

- It pads its columns to 7 characters when reading a pipe, and by a different
  rule when stdin is a file. Brainfuck cannot tell which it has, so `wc.bf`
  behaves as if it is always a pipe.
- It counts byte 0xa0 as a space, even under `LC_ALL=C`.
- Before 9.5 it didn't count unprintable characters as words. The tests need 9.5
  or later. On Ubuntu 26.04, where `wc` is a rewrite in some other language, they
  use `gnuwc`.

## Are these written by hand?

No. Macros are allowed. A `.bf` file here may have been expanded from something
more readable in `tools/`, and the larger ones should be assumed to have been.
They are also written by an unattended language model, which is judged by the
tests and is not allowed to edit them.

What is committed in `src/` is complete, ordinary Brainfuck. It does all of the
work, and will run in any interpreter that implements the machine above.

## Performance

Lower.
