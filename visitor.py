#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
import types
from typing import get_args
from itertools import islice
from inspect import signature
from node import Node, Num, Plus, Minus, Mul, Div
from parser import Parser


class MultiDict(dict):
    def __setitem__(self, key, val):
        if (key[:2] == "__" and key[-2:] == "__") or key == "visit":
            super().__setitem__(key, val)
        else:
            sig = signature(val)
            n = next(islice(iter(sig.parameters.values()), 1, None))
            if isinstance((anno := n.annotation), types.UnionType):
                for typ in get_args(anno):
                    super().__setitem__(typ.__name__, val)
            else:
                super().__setitem__(anno.__name__, val)


class VisitorMeta(type):
    @classmethod
    def __prepare__(mcls, clsname, bases, **kwargs):
        return MultiDict()


class Visitor(metaclass=VisitorMeta):
    def visit(self, n: Node) -> float:
        name = type(n).__name__

        def missing(n):
            raise TypeError(f"{name} not found in {type(self).__name__}")

        func = getattr(self, name, missing)
        return func(n)

    def _(self, n: Num) -> float:
        return n.val

    def _(self, n: Plus | Minus | Mul | Div) -> float:
        return type(n)._op(self.visit(n.left), self.visit(n.right))


if __name__ == "__main__":
    n: Node = Parser().parse("2 + (3 * 4) + 5")
    print(Visitor().visit(n))
