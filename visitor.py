#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from itertools import islice
from inspect import signature
from node import Node, Num, Plus, Minus, Mul, Div
from parser import Parser


class VisitorMeta(type):
    def __new__(mcls, clsname, bases, clsdict):
        newdict = dict(clsdict)
        for key, val in clsdict.items():
            if key[:2] == "__" and key[-2:] == "__":
                continue
            elif key == "visitor":
                continue
            else:
                # assert key == '_'
                sig = signature(val)
                n = next(islice(iter(sig.parameters.values()), 1, None))
                newkey = n.annotation.__name__
                newdict[newkey] = val
        return super().__new__(mcls, clsname, bases, newdict)


class Visitor(metaclass=VisitorMeta):
    def visit(self, n: Node) -> float:
        name = type(n).__name__

        def missing(n):
            raise TypeError(f"{name} not found in {type(self).__name__}")

        func = getattr(self, name, missing)
        return func(n)

    def _(self, n: Num) -> float:
        return n.val

    def _(self, n: Plus) -> float:
        return self.visit(n.left) + self.visit(n.right)

    def _(self, n: Minus) -> float:
        return self.visit(n.left) - self.visit(n.right)

    def _(self, n: Mul) -> float:
        return self.visit(n.left) * self.visit(n.right)

    def _(self, n: Div) -> float:
        return self.visit(n.left) / self.visit(n.right)


if __name__ == "__main__":
    n: Node = Parser().parse("2 + (3 * 4) + 5")
    print(Visitor().visit(n))
