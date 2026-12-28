import copy
import pytest
from symbol import Symbol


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
