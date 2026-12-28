import copy
from textwrap import dedent
import pytest
from symbol import Symbol, iter_tokens


def test_symbol_missing_pattern():
    save = copy.copy(Symbol._symbols)
    Symbol._symbols.clear()
    with pytest.raises(TypeError, match="Provide re pattern"):
        Symbol("WS")
    Symbol._symbols = save


def test_symbol():
    s1 = Symbol("WS")
    s2 = Symbol("WS")
    assert s1 is s2


def test_iter_tokens(capsys):
    for tok in iter_tokens("2 + (3 * 4) + 5"):
        print(tok)
    assert capsys.readouterr().out == dedent(
        """\
Token(Symbol(NUM), '2')
Token(Symbol(PLUS), '+')
Token(Symbol(LPAREN), '(')
Token(Symbol(NUM), '3')
Token(Symbol(MUL), '*')
Token(Symbol(NUM), '4')
Token(Symbol(RPAREN), ')')
Token(Symbol(PLUS), '+')
Token(Symbol(NUM), '5')
"""
    )
