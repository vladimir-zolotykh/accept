#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from abc import ABC, abstractmethod
import pytest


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
            raise TypeError(f"{val!r}: must be of type {self.reqtype}")
        super().validate(val)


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
            raise ValueError(f"{val!r} must not exceed {self.size} characters")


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


def test_model_price():
    class S:
        price = UnsignedFloat()

        def __init__(self, price):
            self.price = price

    s = S(91.1)
    assert s.price == 91.1
    with pytest.raises(TypeError, match="must be of type <class 'float'>"):
        s.price = "expensive"
    with pytest.raises(ValueError, match="must be positive"):
        s.price = -91.1


def test_model_shares():
    class S:
        shares = UnsignedInteger()

        def __init__(self, shares):
            self.shares = shares

    s = S(50)
    assert s.shares == 50
    with pytest.raises(TypeError, match="must be of type <class 'int'>"):
        s.shares = "few"
    with pytest.raises(ValueError, match="must be positive"):
        s.shares = -10


def test_model_name():
    class S:
        name = SizedString()

        def __init__(self, name):
            self.name = name

    s = S("ACME")
    assert s.name == "ACME"
    with pytest.raises(TypeError, match="must be of type <class 'str'>"):
        s.name = 10
    with pytest.raises(ValueError, match="must not exceed 8 characters"):
        s.name = "ABRACADABRA"
