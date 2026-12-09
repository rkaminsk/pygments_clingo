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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/rkaminsk/pygments_clingo/master/example-dark.svg">
  <img src="https://raw.githubusercontent.com/rkaminsk/pygments_clingo/master/example-light.svg" width="528" alt="Towers of Hanoi example">
</picture>

## Installing

The package is available on PyPI:

    python -m pip install pygments-clingo

It can also be installed from a checkout of the repository:

    python -m pip install .

## Testing

The tests can be run with pytest:

    python -m pip install -e ".[test]"
    python -m pytest

## Releasing

Releases are published to PyPI by the [deploy](.github/workflows/deploy.yml)
workflow whenever a tag of the form `vX.Y.Z` is pushed. The version is taken
from the tag via setuptools-scm.

Before the first release, set up a trusted publisher for the
`pygments-clingo` project on PyPI (Manage project, Publishing, Add a new
publisher, GitHub) with

- owner `rkaminsk`,
- repository `pygments_clingo`,
- workflow name `deploy.yml`, and
- environment name `pypi`.

On GitHub, create an environment named `pypi` in the repository settings.

To release, tag the commit and push the tag. Since version 0.1.8 is already on
PyPI, the first release with the new build setup is `v0.2.0`:

    git tag v0.2.0
    git push origin v0.2.0
