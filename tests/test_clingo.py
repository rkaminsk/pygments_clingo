"""
Tests for the clingo lexer.
"""

import os

import pytest
from pygments.token import Comment, Error, Generic, Keyword, Name, Number, \
    Operator, Punctuation, String

from pygments_clingo.clingo import ClingoLexer

EXAMPLE = os.path.join(os.path.dirname(__file__), '..', 'example.lp')


def lex(text):
    """
    Return the non-whitespace tokens of the given text.
    """
    return [(t, v) for t, v in ClingoLexer().get_tokens(text) if v.strip()]


def has(text, *expected):
    """
    Check that the given (token, value) pairs occur in the lexed text.
    """
    tokens = lex(text)
    for item in expected:
        assert item in tokens, f'{item} not in {tokens}'


def test_alias():
    # telingo's documentation relies on this alias
    assert 'clingo' in ClingoLexer.aliases


def test_example_has_no_errors():
    with open(EXAMPLE, encoding='utf-8') as f:
        text = f.read()
    tokens = list(ClingoLexer().get_tokens(text))
    assert ''.join(v for _, v in tokens) == text
    assert [x for x in tokens if x[0] in Error] == []


def test_rule():
    assert lex('a(X) :- b(X,_), not c.') == [
        (Name, 'a'), (Punctuation, '('), (Name.Variable, 'X'),
        (Punctuation, ')'), (Punctuation, ':-'), (Name, 'b'),
        (Punctuation, '('), (Name.Variable, 'X'), (Punctuation, ','),
        (Name.Variable, '_'), (Punctuation, ')'), (Punctuation, ','),
        (Keyword, 'not'), (Name, 'c'), (Punctuation, '.')]


def test_identifier_not_operator():
    # used to be lexed as operator k followed by text
    assert lex('kx.') == [(Name, 'kx'), (Punctuation, '.')]


@pytest.mark.parametrize('text, token', [
    ('0', Number.Integer),
    ('42', Number.Integer),
    ("1'000'000", Number.Integer),
    ('0x1F', Number.Hex),
    ('0o17', Number.Oct),
    ('0b101', Number.Bin),
])
def test_numbers(text, token):
    assert lex(f'p({text}).')[2] == (token, text)


def test_primes():
    has("a'(X') :- b''.", (Name, "a'"), (Name.Variable, "X'"), (Name, "b''"))


def test_constants():
    has('p(#inf,#sup,#infimum,#supremum) :- #true, not #false.',
        (Keyword.Constant, '#inf'), (Keyword.Constant, '#sup'),
        (Keyword.Constant, '#infimum'), (Keyword.Constant, '#supremum'),
        (Keyword.Constant, '#true'), (Keyword.Constant, '#false'))


def test_string_escapes():
    has(r'p("a\"b\u{48}\n\\").',
        (String.Double, 'a'), (String.Escape, r'\"'),
        (String.Escape, r'\u{48}'), (String.Escape, r'\n'),
        (String.Escape, r'\\'))


def test_fstring():
    has('p(f"x {X:>3} {{y}} {Y!r} {T.a} {T[0]}").',
        (String.Double, 'f"'), (String.Interpol, '{'),
        (Name.Variable, 'X'), (String.Interpol, ':>3'),
        (String.Interpol, '}'), (String.Escape, '{{'),
        (String.Escape, '}}'), (String.Interpol, '!r'),
        (Name.Attribute, '.a'), (String.Interpol, '[0]'))


def test_fstring_term():
    has('p(f"{X+1}").', (Name.Variable, 'X'), (Operator, '+'),
        (Number.Integer, '1'), (String.Double, '"'))


@pytest.mark.parametrize('directive', [
    '#show', '#project', '#heuristic', '#edge', '#external', '#program',
    '#parts', '#defined', '#minimize', '#maximize', '#minimise', '#maximise',
    '#const'])
def test_directives(directive):
    assert lex(f'{directive} a.')[0] == (Keyword, directive)


def test_const_modifiers():
    has('#const n = 3. [default]', (Keyword, '#const'), (Name, 'n'),
        (Operator, '='), (Keyword, 'default'))
    has('#const n = 3. [override]', (Keyword, 'override'))


@pytest.mark.parametrize('value', ['true', 'false', 'free', 'release'])
def test_external_modifiers(value):
    has(f'#external a. [{value}]', (Keyword, value))


def test_weak_constraint():
    assert lex(':~ a(X). [X@1, a]') == [
        (Punctuation, ':~'), (Name, 'a'), (Punctuation, '('),
        (Name.Variable, 'X'), (Punctuation, ')'), (Punctuation, '.'),
        (Punctuation, '['), (Name.Variable, 'X'), (Operator, '@'),
        (Number.Integer, '1'), (Punctuation, ','), (Name, 'a'),
        (Punctuation, ']')]


def test_include():
    has('#include "a.lp".', (Keyword, '#include'), (String.Double, 'a.lp'))
    has('#include <incmode>.', (String.Double, '<incmode>'))


@pytest.mark.parametrize('aggregate', [
    '#count', '#sum', '#sum+', '#min', '#max'])
def test_aggregates(aggregate):
    has(f':- {aggregate} {{ X : p(X) }} > 1.', (Keyword, aggregate))


def test_sort_aggregate():
    has(':- L = #sort { X : p(X) }.', (Keyword, '#sort'))


def test_operators():
    has(':- X = Y ** 2 + |Z| \\ 3 .. 4, X != Y, X <= Y.',
        (Operator, '**'), (Operator, '|'), (Operator, '\\'),
        (Operator, '..'), (Operator, '!='), (Operator, '<='))


def test_theory_atom():
    has('&diff { x - y } <= 3.', (Keyword, '&diff'), (Operator, '-'),
        (Operator, '<='))
    # binary & between terms is an operator
    has(':- X&Y = 1.', (Operator, '&'))


def test_theory_definition():
    tokens = lex('''\
#theory lp {
    term { + : 0, binary, left; - : 1, unary };
    &op/1 : term, { <=, >= }, term, any
}.''')
    assert tokens[:2] == [(Keyword, '#theory'), (Keyword, 'lp')]
    for item in [(Name.Class, 'term'), (Operator, '+'), (Keyword, 'binary'),
                 (Keyword, 'left'), (Keyword, 'unary'), (Keyword, '&'),
                 (Keyword, 'op'), (Punctuation, '/'), (Number.Integer, '1'),
                 (Operator, '<='), (Keyword, 'any')]:
        assert item in tokens
    assert tokens[-1] == (Punctuation, '.')


def test_comments():
    assert lex('% line\n#! hash\n') == [
        (Comment.Single, '% line'), (Comment.Single, '#! hash')]
    tokens = lex('%* a %* nested *% b *% p.')
    assert all(t in Comment for t, _ in tokens[:-2])
    assert tokens[-2:] == [(Name, 'p'), (Punctuation, '.')]


def test_doc_comment():
    tokens = lex('''\
%*! edge(X, Y)
Description mentioning - X: and Args:.

Args:
- X: the source
- Y : the target
*%
edge(1,2).''')
    assert tokens[:7] == [
        (Comment.Multiline, '%*!'), (Name.Function, 'edge'),
        (Punctuation, '('), (Name.Variable, 'X'), (Punctuation, ','),
        (Name.Variable, 'Y'), (Punctuation, ')')]
    assert (Generic.Heading, 'Args:') in tokens
    # only the argument list highlights variables
    assert tokens.count((Name.Variable, 'X')) == 2
    assert tokens.count((Name.Variable, 'Y')) == 2
    assert tokens[-8] == (Comment.Multiline, '*%')


def test_doc_comment_without_args():
    tokens = lex('%*! p\nbrief *% q.')
    assert tokens[:2] == [(Comment.Multiline, '%*!'), (Name.Function, 'p')]
    assert tokens[-2:] == [(Name, 'q'), (Punctuation, '.')]


def test_block_comment_with_bang():
    # %*! not followed by a predicate is a plain block comment
    tokens = lex('%*! *% p.')
    assert tokens[0][0] in Comment
    assert tokens[-2:] == [(Name, 'p'), (Punctuation, '.')]


def test_script():
    tokens = lex('#script (python)\ndef f(): pass\n#end.\np.')
    assert tokens[:4] == [(Keyword, '#script'), (Punctuation, '('),
                          (Keyword, 'python'), (Punctuation, ')')]
    assert (Keyword, 'def') in tokens
    assert tokens[-4:] == [(Keyword, '#end'), (Punctuation, '.'),
                           (Name, 'p'), (Punctuation, '.')]


def test_two_scripts():
    tokens = lex('#script (lua) x = 1 #end.\n'
                 '#script (python) y = 2 #end.\n')
    assert tokens.count((Keyword, '#end')) == 2


def test_partial_script():
    # used in documentation to show only the opening of a script
    assert lex('#script (python)')[0] == (Keyword, '#script')
    assert all(t not in Error for t, _ in lex('#script (python)'))


def test_llabel():
    # line label comments in python scripts for minted
    text = '#script (python)\nx = 1 #%\\llabel{a}#\n#end.'
    values = [v for _, v in ClingoLexer().get_tokens(text)]
    assert '##%\\llabel{a}#' in values


def _doc_tokens(text):
    return [(t, v) for t, v in lex(text)
            if t in (Name.Function, Name.Variable, Generic.Heading,
                     Punctuation)]


def test_doc_comment_fallback():
    # adapted from tree-sitter-clingo's corpus
    text = '''\
%*!!!!!!!!!!*%
%*! TODO: not a doc comment because of the variable *%
%*! p(X) See Args: below.
- a list item
%* nested *% comment
Args:
- X: an argument
  - with a nested list
- Y
*%
a.'''
    assert _doc_tokens(text) == [
        (Name.Function, 'p'), (Punctuation, '('), (Name.Variable, 'X'),
        (Punctuation, ')'), (Generic.Heading, 'Args:'), (Punctuation, '-'),
        (Name.Variable, 'X'), (Punctuation, ':'), (Punctuation, '.')]


def test_doc_comment_nested():
    text = '''\
%*! p(X)
%* nested *% description
Args:
%* - X: hidden *%
- X:
  %* nested *% x
*%
a.'''
    assert _doc_tokens(text) == [
        (Name.Function, 'p'), (Punctuation, '('), (Name.Variable, 'X'),
        (Punctuation, ')'), (Generic.Heading, 'Args:'), (Punctuation, '-'),
        (Name.Variable, 'X'), (Punctuation, ':'), (Punctuation, '.')]
    # nested comments inside the description do not end the doc comment
    assert lex(text)[-2:] == [(Name, 'a'), (Punctuation, '.')]


def test_doc_comment_args_after_predicate():
    assert _doc_tokens('%*! p(X) Args:\n- X: x *%') == [
        (Name.Function, 'p'), (Punctuation, '('), (Name.Variable, 'X'),
        (Punctuation, ')'), (Generic.Heading, 'Args:'), (Punctuation, '-'),
        (Name.Variable, 'X'), (Punctuation, ':')]
    assert _doc_tokens('%*! done\n\nArgs:\n*%') == [
        (Name.Function, 'done'), (Generic.Heading, 'Args:')]


def test_doc_comment_spec_example():
    text = '''\
%*! reach(X, Y)
Node `Y` is reachable from node `X`.

The relation is the transitive closure of `edge/2`.

Args:
- X: the start node
- Y: the reachable node,
     which might be `X` itself if there is a cycle
*%
reach(X, Y) :- edge(X, Y).'''
    doc = _doc_tokens(text.split('*%')[0] + '*%')
    assert doc == [
        (Name.Function, 'reach'), (Punctuation, '('), (Name.Variable, 'X'),
        (Punctuation, ','), (Name.Variable, 'Y'), (Punctuation, ')'),
        (Generic.Heading, 'Args:'),
        (Punctuation, '-'), (Name.Variable, 'X'), (Punctuation, ':'),
        (Punctuation, '-'), (Name.Variable, 'Y'), (Punctuation, ':')]
    assert all(t not in Error for t, _ in lex(text))
