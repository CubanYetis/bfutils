/*
 * bfi: the reference Brainfuck interpreter. Usage: bfi [-s STEPS] FILE.bf
 *
 * The machine is the one in CLAUDE.md: 8-bit wrapping cells, a tape that starts
 * at cell 0 and grows right, and a "," that leaves 0 at EOF.
 *
 * Exits 0 if the program ran to the end. Otherwise prints a message to stderr
 * and exits 1.
 */
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

/* The tape is meant to be endless, but a runaway [>+] would eat the host's
 * memory. The kernel only hands over the pages a program touches. */
#define TAPE_CELLS (64u * 1024 * 1024)

/* A step is one instruction after runs have been collapsed, so "+++++" is one.
 * This has to run out before the test timeout does, so that an endless loop
 * gives the same result on a slow machine as on a fast one. */
#define DEFAULT_STEPS 5000000000u

enum op { ADD, LEFT, RIGHT, CLEAR, OPEN, CLOSE, IN, OUT, END };

struct instruction {
    enum op op;
    uint32_t arg;       /* run length, or for a bracket the index of its partner */
};

struct position {       /* where an instruction came from, for error messages */
    uint32_t line, column;
};

static const char *path;

static void die(const char *format, ...)
{
    va_list args;

    fflush(stdout);     /* what it managed to print is useful for debugging */
    fprintf(stderr, "bfi: %s: ", path ? path : "error");
    va_start(args, format);
    vfprintf(stderr, format, args);
    va_end(args);
    fputc('\n', stderr);
    exit(1);
}

static void *allocate(size_t count, size_t size)
{
    void *memory = calloc(count, size);
    if (!memory)
        die("out of memory");
    return memory;
}

static char *read_file(size_t *length)
{
    size_t capacity = 65536;
    char *text = malloc(capacity);
    FILE *file = fopen(path, "rb");

    if (!file)
        die("cannot open file");
    *length = 0;
    while (text) {
        *length += fread(text + *length, 1, capacity - *length, file);
        if (*length < capacity)
            break;
        capacity *= 2;
        text = realloc(text, capacity);
    }
    if (!text)
        die("out of memory");
    if (ferror(file))
        die("cannot read file");
    fclose(file);
    if (*length >= UINT32_MAX)
        die("program too big");
    return text;
}

static struct instruction *compile(const char *text, size_t length,
                                   struct position **positions)
{
    /* At most one instruction per character, plus END. */
    struct instruction *program = allocate(length + 1, sizeof *program);
    struct position *where = allocate(length + 1, sizeof *where);
    uint32_t *stack = allocate(length + 1, sizeof *stack);
    uint32_t count = 0, depth = 0, line = 1, column = 0;
    size_t i = 0;

    while (i < length) {
        char c = text[i];
        uint32_t run = 1;

        column++;
        where[count] = (struct position){ line, column };

        switch (c) {
        case '+': case '-': case '<': case '>':
            /* Only identical characters are merged. Cancelling "<>" out would
             * hide a move left of cell 0. */
            while (i + run < length && text[i + run] == c)
                run++;
            program[count].op = c == '<' ? LEFT : c == '>' ? RIGHT : ADD;
            program[count++].arg = c == '-' ? 256 - run % 256 : run;
            break;
        case ',':
            program[count++].op = IN;
            break;
        case '.':
            program[count++].op = OUT;
            break;
        case '[':
            if (i + 2 < length && text[i + 1] == '-' && text[i + 2] == ']') {
                program[count++].op = CLEAR;
                run = 3;
                break;
            }
            stack[depth++] = count;
            program[count++].op = OPEN;
            break;
        case ']':
            if (depth == 0)
                die("line %u column %u: ] without a [", line, column);
            depth--;
            program[count].op = CLOSE;
            program[count].arg = stack[depth];
            program[stack[depth]].arg = count++;
            break;
        case '\n':
            line++;
            column = 0;
            break;
        default:
            break;      /* a comment */
        }
        i += run;
        column += run - 1;
    }
    if (depth > 0) {
        struct position open = where[stack[depth - 1]];
        die("line %u column %u: [ without a ]", open.line, open.column);
    }
    program[count].op = END;
    free(stack);
    *positions = where;
    return program;
}

static void run(const struct instruction *program, const struct position *where,
                uint64_t step_limit)
{
    uint8_t *tape = allocate(TAPE_CELLS, 1);
    uint32_t cell = 0, pc = 0;
    uint64_t steps_left = step_limit;
    int c;

    for (;; pc++) {
        const struct instruction *now = &program[pc];

        if (steps_left-- == 0 && now->op != END)   /* reaching END is free */
            die("line %u column %u: gave up after %llu steps",
                where[pc].line, where[pc].column, (unsigned long long)step_limit);

        switch (now->op) {
        case ADD:
            tape[cell] += now->arg;
            break;
        case LEFT:
            if (now->arg > cell)
                die("line %u column %u: moved left of cell 0",
                    where[pc].line, where[pc].column);
            cell -= now->arg;
            break;
        case RIGHT:
            if (now->arg >= TAPE_CELLS - cell)
                die("line %u column %u: moved right of cell %u, the last one",
                    where[pc].line, where[pc].column, TAPE_CELLS - 1);
            cell += now->arg;
            break;
        case CLEAR:
            tape[cell] = 0;
            break;
        case OPEN:
            if (tape[cell] == 0)
                pc = now->arg;
            break;
        case CLOSE:
            if (tape[cell] != 0)
                pc = now->arg;
            break;
        case IN:
            c = getchar_unlocked();
            if (c == EOF && ferror(stdin))
                die("cannot read stdin");
            tape[cell] = c == EOF ? 0 : c;
            break;
        case OUT:
            putchar_unlocked(tape[cell]);
            break;
        case END:
            free(tape);
            return;
        }
    }
}

int main(int argc, char **argv)
{
    uint64_t step_limit = DEFAULT_STEPS;
    struct position *where;
    struct instruction *program;
    size_t length;
    char *text;

    if (argc == 4 && argv[1][0] == '-' && argv[1][1] == 's' && !argv[1][2]) {
        char *end;
        step_limit = strtoull(argv[2], &end, 10);
        if (end == argv[2] || *end)
            die("-s wants a number");
        path = argv[3];
    } else if (argc == 2) {
        path = argv[1];
    } else {
        fprintf(stderr, "usage: bfi [-s STEPS] FILE.bf\n");
        return 1;
    }

    text = read_file(&length);
    program = compile(text, length, &where);
    run(program, where, step_limit);
    if (fflush(stdout) != 0 || ferror(stdout))
        die("cannot write stdout");
    return 0;
}
