#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from types import MethodType
from typing import Callable
from inspect import signature, _empty


class MultiDict(dict):
    def __setitem__(self, key, val):
        if key[:2] == "__" and key[-2:] == "__":
            super().__setitem__(key, val)
        else:
            mm = self.setdefault(key, Method())
            mm.register(val)
            super().__setitem__(key, mm)


class Method:
    def __init__(self):
        self.methods: dict[tuple[type, ...], Callable] = {}

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        return MethodType(self, instance)

    def __call__(self, *args):
        typ = tuple(type(arg) for arg in args[1:])
        return self.methods[typ](*args)

    def register(self, func):
        sig = signature(func)
        typ = tuple()
        for key, parm in sig.parameters.items():
            if key == "self":
                continue
            if parm.annotation is _empty:
                raise TypeError("{key!r}: all parameters must be annotated")
            if parm.default is not _empty:
                self.methods[typ] = func
            typ += (parm.annotation,)
        self.methods[typ] = func


class DispatchMeta(type):
    @classmethod
    def __prepare__(mcls, clsname, bases, /, **kwargs):
        return MultiDict()


class Box(metaclass=DispatchMeta):
    def add(self, x: int, y: int) -> int:
        print(f"add-int-int({x}, {y})")
        return x + y

    def add(self, x: float, y: float = 3.7) -> float:  # noqa: F811
        print(f"add-float-float({x}, {y})")
        return x + y

    def add(self, x: str, y: str) -> float:  # noqa: F811
        print(f"add-str-str({x}, {y})")
        return x + y


if __name__ == "__main__":
    box = Box()
    print(box.add(3, 5))
    print(box.add(11.12, 17.18))
    print(box.add(22.5))
    print(box.add("one", "two"))
