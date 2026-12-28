#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from typing import Iterator
import pytest
from symbol import Symbol, Token, iter_tokens
from node import Node, Num, BinOp, Plus, Minus, Mul, Div

NUM = Symbol("NUM")
PLUS = Symbol("PLUS")
MINUS = Symbol("MINUS")
MUL = Symbol("MUL")
DIV = Symbol("DIV")
LPAREN = Symbol("LPAREN")
RPAREN = Symbol("RPAREN")


class Parser:
    def __init__(self):
        self.tokens: Iterator[Token] = None
        self.tok: Token | None = None  # current
        self.prev: Token | None = None  # tok before tok

    def parse(self, sexpr: str) -> Node:
        self.tokens = iter_tokens(sexpr)
        self._advance()
        return self.expr()

    def expr(self) -> Node:
        res: Node = self.term()
        while self._accept(PLUS, MINUS):
            cls: type[BinOp] = Plus if self.prev == PLUS else Minus
            res = cls(res, self.term())
        return res

    def term(self) -> Node:
        res: Node = self.factor()
        while self._accept(MUL, DIV):
            cls: type[BinOp] = Mul if self.prev == MUL else Div
            res = cls(res, self.factor())
        return res

    def factor(self) -> Node:
        res: Node = None
        if self._accept(LPAREN):
            res = self.expr()
            self._expect(RPAREN)
        elif self._accept(NUM):
            res = Num(float(self.prev.val))
        else:
            raise SyntaxError("Expected LPAREN or NUM")
        return res

    def _advance(self) -> Token:
        self.prev, self.tok = self.tok, next(self.tokens, None)
        return self.tok

    def _accept(self, *expected: Token) -> bool:
        if self.tok in expected:
            self._advance()
            return True
        else:
            return False

    def _expect(self, expected: Token) -> None:
        if self.tok != expected:
            raise SyntaxError(f"{self.tok!r}: invalid token, expectd {expected}")
        self._accept(expected)


if __name__ == "__main__":
    n: Node = Parser().parse("2 + (3 * 4) + 5")
    print(float(n))


@pytest.mark.parametrize(
    "sexpr",
    [
        "2 + 3",
        "2 + (3 * 4) +5",
        "2 * 3",
        "6 * 33 / 2",
    ],
)
def test_parser_float(sexpr):
    assert float(Parser().parse(sexpr)) == eval(sexpr)
