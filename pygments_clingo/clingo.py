"""
    pygments_clingo.clingo
    ~~~~~~~~~~~~~~~~~~~~~~

    Lexers for Logic Programs as supported by clingo.

    The lexer covers the input language of clingo 6 and should also cover most
    of the ASPCore language and thus also be usable with systems like dlv.

    :copyright: Copyright 2021-2026 by Roland Kaminski
    :license: MIT, see LICENSE for details.
"""

import re

from pygments.lexer import RegexLexer, bygroups, default, include, using
from pygments.lexers import PythonLexer, LuaLexer
from pygments.token import Text, Comment, Operator, Keyword, Name, String, \
    Number, Punctuation, Generic

__all__ = ['ClingoLexer']

IDENTIFIER = r"[_']*[a-z][A-Za-z0-9_']*"
VARIABLE = r"[_']*[A-Z][A-Za-z0-9_']*"
# characters theory operators are made of
THEORY_OP = r"/!<=>+\-*\\?&@|:;~^."
ESCAPE = r'\\([ntr"\\]|u\{[0-9A-Fa-f]{1,6}\})'


def _script_lexer(name, lexer):
    return (rf'(?s)(\s*)(\()(\s*)({name})(\s*)(\))(.*?)(#end)(\s*)(\.)',
            bygroups(Text,  # space
                     Punctuation,  # (
                     Text,  # space
                     Keyword,  # language
                     Text,  # space
                     Punctuation,  # )
                     using(lexer) if lexer is not None else String,  # code
                     Keyword,  # end
                     Text,  # space
                     Punctuation),  # .
            '#pop')


class ClingoLexer(RegexLexer):
    """
    Lexer for Clingo files.
    """
    name = 'Clingo'
    aliases = ['clingo']
    filenames = ['*.lp', '*.asp', '*.clingo', '*.gringo']
    mimetypes = ['text/plain']

    flags = re.UNICODE | re.MULTILINE

    tokens = {
        'root': [
            include('comments'),
            # statement modifiers following the final dot
            (r'(\[)(\s*)(default|override|true|false|free|release)(\s*)(\])',
             bygroups(Punctuation, Text, Keyword, Text, Punctuation)),
            (r'#script\b', Keyword, 'script'),
            (r'#include\b', Keyword, 'include'),
            (r'#theory\b', Keyword, 'theory'),
            (r'#sum\+', Keyword),
            (r'#(count|sum|min|max|sort|show|const|edge|minimize|minimise|'
             r'maximize|maximise|defined|heuristic|project|program|parts|'
             r'external|end)\b', Keyword),
            (r'#(inf|infimum|sup|supremum|true|false)\b', Keyword.Constant),
            (r'#[A-Za-z0-9_]+', Keyword),
            (r'not\b', Keyword),
            # theory atoms
            (r"(?<![\w')\]])&" + IDENTIFIER, Keyword),
            (r':-|:~', Punctuation),
            (r'[\[\](){}]', Punctuation),
            include('term'),
            (r'\.|,|;|:', Punctuation),
            (r'\s+', Text),
        ],
        'comments': [
            (r'%\*!(?=\s*' + IDENTIFIER + ')', Comment.Multiline, 'doc-head'),
            (r'%\*', Comment.Multiline, 'nested-comment'),
            (r'%.*', Comment.Single),
            (r'#!.*', Comment.Single),
        ],
        'term': [
            (r"0x[0-9A-Fa-f]+", Number.Hex),
            (r"0o[0-7]+", Number.Oct),
            (r"0b[01]+", Number.Bin),
            (r"[1-9][0-9]{0,2}('[0-9]{3})+", Number.Integer),
            (r"\d+", Number.Integer),
            (r'f"', String.Double, 'fstring'),
            (r'"', String.Double, 'string'),
            (r'#(inf|infimum|sup|supremum)\b', Keyword.Constant),
            (VARIABLE, Name.Variable),
            (r'_', Name.Variable),
            (IDENTIFIER, Name),
            (r'\.\.', Operator),
            (r'\*\*|<=|>=|!=|==|<>|[-+*/\\^?~&@|<>=!]', Operator),
        ],
        'string': [
            (ESCAPE, String.Escape),
            (r'[^"\\]+', String.Double),
            (r'\\', String.Double),
            (r'"', String.Double, '#pop'),
        ],
        'fstring': [
            (ESCAPE + r'|\{\{|\}\}', String.Escape),
            (r'[^{}"\\]+', String.Double),
            (r'\{', String.Interpol, 'fstring-field'),
            (r'[\\}]', String.Double),
            (r'"', String.Double, '#pop'),
        ],
        'fstring-field': [
            (r'\}', String.Interpol, '#pop'),
            (r'(![rs]?)?(:[^}"\n]*)?(?=\})',
             bygroups(String.Interpol, String.Interpol)),
            (r'\.[a-z][A-Za-z0-9_]*', Name.Attribute),
            (r'\[(0|[1-9][0-9]*)\]', String.Interpol),
            (r'[()]', Punctuation),
            (r',|;', Punctuation),
            include('term'),
            (r'\s+', Text),
            default('#pop'),
        ],
        'include': [
            (r'<[^>\n]*>', String.Double, '#pop'),
            (r'"', String.Double, ('#pop', 'string')),
            (r'\s+', Text),
            default('#pop'),  # fallback to normal parsing
        ],
        'script': [
            _script_lexer('python', PythonLexer),
            _script_lexer('lua', LuaLexer),
            _script_lexer(IDENTIFIER, None),
            default('#pop'),  # fallback to normal parsing
        ],
        'theory': [
            include('comments'),
            (r'\s+', Text),
            (IDENTIFIER, Keyword),
            (r'\{', Punctuation, ('#pop', 'theory-body')),
            default('#pop'),
        ],
        'theory-body': [
            include('comments'),
            (r'\s+', Text),
            (r'\{', Punctuation, '#push'),
            (r'\}', Punctuation, '#pop'),
            (r'(&)(' + IDENTIFIER + r')(\s*)(/)(\s*)(\d+)',
             bygroups(Keyword, Keyword, Text, Punctuation, Text,
                      Number.Integer)),
            (r'(unary|binary|left|right|head|body|any|directive)\b', Keyword),
            (IDENTIFIER, Name.Class),
            (r'\d+', Number.Integer),
            (rf':(?![{THEORY_OP}])', Punctuation),
            (r'[,;]', Punctuation),
            (rf'[{THEORY_OP}]+', Operator),
        ],
        'nested-comment': [
            (r'\*%', Comment.Multiline, '#pop'),
            (r'%\*', Comment.Multiline, '#push'),
            (r'[^*%]+', Comment.Multiline),
            (r'[*%]', Comment.Multiline),
        ],
        # doc comments: %*! pred(X, Y) description Args: - X: ... *%
        'doc-head': [
            (r'(\s*)(' + IDENTIFIER + ')',
             bygroups(Comment.Multiline, Name.Function),
             ('#pop', 'doc-params')),
        ],
        'doc-params': [
            (r'\s+', Comment.Multiline),
            (r'\(', Punctuation, ('#pop', 'doc-vars')),
            default(('#pop', 'doc-start')),
        ],
        'doc-vars': [
            (r'\s+', Comment.Multiline),
            (VARIABLE, Name.Variable),
            (r',', Punctuation),
            (r'\)', Punctuation, ('#pop', 'doc-start')),
            default(('#pop', 'doc-body')),
        ],
        # the text directly after the predicate counts as a line start
        'doc-start': [
            (r'\s+', Comment.Multiline),
            (r'Args:', Generic.Heading, ('#pop', 'doc-args')),
            default(('#pop', 'doc-body')),
        ],
        'doc-body': [
            (r'^([ \t]*)(Args:)', bygroups(Comment.Multiline, Generic.Heading),
             ('#pop', 'doc-args')),
            include('doc-text'),
        ],
        'doc-args': [
            (r'^([ \t]*)(-)([ \t]*)(' + VARIABLE + r')([ \t]*)(:)',
             bygroups(Comment.Multiline, Punctuation, Comment.Multiline,
                      Name.Variable, Comment.Multiline, Punctuation)),
            include('doc-text'),
        ],
        'doc-text': [
            (r'\*%', Comment.Multiline, '#pop'),
            (r'%\*', Comment.Multiline, 'nested-comment'),
            (r'[^*%\n]+', Comment.Multiline),
            (r'[*%\n]', Comment.Multiline),
        ],
    }

    def get_tokens_unprocessed(self, text, stack=('root',)):
        '''
        This function adds special treatment for line label comments in Python
        scripts for usage with the minted package.

        In practice, it is very unlikely that there are comments starting with
        '#%\\llabel{', so this code should not interfere with other use cases.
        '''
        for index, token, value in RegexLexer.get_tokens_unprocessed(self, text, stack):
            # Minted runs pygments two times. So we do the following:
            # - in the first pass we prepend a # to all line label comments, and
            # - in the second pass remove both #s.
            # We can only remove the leading #s in the second run because at
            # this point they still have to be tokenized as comments.
            if token is Comment.Single and value.startswith(r"#%\llabel{") and value.endswith("#"):
                yield index, token, f'#{value}'
            elif token is Comment.Single and value.startswith(r"##%\llabel{") and value.endswith("#"):
                yield index, token, value[2:]
            else:
                yield index, token, value

    def analyse_text(text):
        return ':-' in text
