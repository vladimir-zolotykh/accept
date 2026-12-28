#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from __future__ import annotations
from typing import Iterator
import re


class Symbol:
    _symbols: dict[str, Symbol] = {}

    def __new__(cls, name: str, pat: str = None):
        if name not in cls._symbols:
            sym = super().__new__(cls)
            sym.name = name
            if pat is None:
                raise TypeError("Provide re pattern")
            sym.pat = pat
            cls._symbols[name] = sym
        else:
            return cls._symbols[name]

    @classmethod
    def masterpat(cls):
        return "|".join(sym.pat for sym in cls._symbols.values())

    def __eq__(self, other):
        if isinstance(other, type(self)):
            return self.name == other.name
        elif isinstance(other, str):
            return self.name == other
        else:
            return NotImplemented

    def __repr__(self):
        return f"{type(self).__name__}({self.name})"


for name, pat in [
    ("NUM", r"\d+"),
    ("WS", r"\s+"),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("PLUS", r"\+"),
    ("MINUS", r"-"),
    ("MUL", r"\*"),
    ("DIV", r"/"),
]:
    Symbol(name, rf"(?P<{name}>{pat})")


class Token:
    def __init__(self, sym: Symbol, val: str | float | None):
        self.sym = sym
        if val is not None:
            self.val = val

    def __eq__(self, other):
        assert isinstance(other, (Token, Symbol, str))
        if isinstance(other, str):
            assert other in ("PLUS", "MINUS", "MUL", "DIV")
        if isinstance(other, type(self)):
            return self.__dict__ == other.__dict__
        elif isinstance(other, Symbol):
            return self.sym == other
        else:
            return NotImplemented

    def __repr__(self):
        return f"{type(self).__name__}({self.sym}, {self.val!r})"


def iter_tokens(sexpr: str) -> Iterator[Token]:
    for match in re.finditer(Symbol.masterpat(), sexpr):
        if (grp := match.lastgroup) != "WS":
            yield Token(Symbol(grp), match.group(grp))


if __name__ == "__main__":
    for tok in iter_tokens("2 + (3 * 4) + 5"):
        print(tok)
