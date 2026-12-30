#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from abc import ABC, abstractmethod


class Field(ABC):
    def __set_name__(self, owner, name):
        self.name = "sys_" + name

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        return getattr(instance, self.name)

    @abstractmethod
    def validate(self, val):
        pass

    def __set__(self, instance, val):
        self.validate(val)
        setattr(instance, self.name, val)


class Typed(Field):
    def validate(self, val) -> None:
        if not isinstance(val, self.reqtype):
            raise f"{val!r}: must be of type {self.reqtype}"


class Integer(Typed):
    reqtype = int

    def validate(self, val):
        super().validate(val)


class Float(Typed):
    reqtype = float

    def validate(self, val):
        super().validate(val)


class String(Typed):
    reqtype = str

    def validate(self, val):
        super().validate(val)


class Sized(Field):
    def __init__(self, size=8):
        self.size = size

    def validate(self, val):
        if len(val) > self.size:
            raise ValueError(f"{val!r} mult not exceed {self.size} characters")


class SizedString(String, Sized):
    def validate(self, val):
        super().validate(val)


class Unsigned(Field):
    def validate(self, val):
        if val < 0:
            raise ValueError(f"{val!r}: must be positive")


class UnsignedInteger(Integer, Unsigned):
    def validate(self, val):
        super().validate(val)


class UnsignedFloat(Float, Unsigned):
    def validate(self, val):
        super().validate(val)


class Stock:
    name = SizedString(size=8)
    shares = UnsignedInteger()
    price = UnsignedFloat()

    def __init__(self, name, shares, price):
        self.name = name
        self.shares = shares
        self.price = price


if __name__ == "__main__":
    s = Stock("ACME", 50, 91.1)
    print(s.name, s.shares, s.price)
