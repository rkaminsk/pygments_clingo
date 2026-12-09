# pygments-clingo

This is a syntax highlighting plugin for pygments to highlight clingo source
files.

The lexer covers the input language of clingo 6 (see [example.lp](example.lp)
for a sample program), including:

- numbers in decimal, hexadecimal (`0x`), octal (`0o`), and binary (`0b`)
  notation as well as digit separators like `1'000`,
- strings with escape sequences like `\u{48}` and f-strings like
  `f"{X:>3}"` with highlighted fields,
- identifiers and variables with primes, the anonymous variable `_`, and the
  constants `#inf`, `#sup`, `#true`, and `#false`,
- all directives including `#const` and `#external` modifiers, weak
  constraints, `#theory` definitions, and embedded Python and Lua scripts,
- aggregates (`#count`, `#sum`, `#sum+`, `#min`, `#max`, `#sort`) and theory
  atoms,
- line comments, nested block comments, and doc comments, where the predicate,
  `Args:`, and argument variables are highlighted.

The lexer does not parse the program, so it aims to highlight well rather than
to reject invalid programs. Please open an issue if something is not
highlighted correctly.

# Example

<img src="example.svg" width="500" alt="Towers of Hanoi Example">

## Installing 

The package can either be installed using setuptools:

    python setup.py install --user

or there is also a pip package available:

    python -m pip install pygments_clingo

## Testing

The tests can be run with pytest:

    python -m pytest tests
