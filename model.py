#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from abc import ABC, abstractmethod
from functools import wraps
import pytest


def after_validate(cls):
    def decorate(func):
        @wraps(func)
        def wrapper(self, val):
            func(self, val)
            super(cls, self).validate(val)

        return wrapper

    return decorate


class Field(ABC):
    def __set_name__(self, owner, name):
        self.name = "sys_" + name

    def __init_subclass__(cls, **kwargs):
        def validate(self, val):
            super(cls, self).validate(val)

        if hasattr(cls, "validate"):
            cls.validate = after_validate(cls)(cls.validate)
        else:
            cls.validate = validate
        super().__init_subclass__(**kwargs)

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


class Integer(Typed):
    reqtype = int


class Float(Typed):
    reqtype = float


class String(Typed):
    reqtype = str


class Sized(Field):
    def __init__(self, size=8):
        self.size = size

    def validate(self, val):
        if len(val) > self.size:
            raise ValueError(f"{val!r} must not exceed {self.size} characters")


class SizedString(String, Sized):
    pass


class Unsigned(Field):
    def validate(self, val):
        if val < 0:
            raise ValueError(f"{val!r}: must be positive")


class UnsignedInteger(Integer, Unsigned):
    pass


class UnsignedFloat(Float, Unsigned):
    pass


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
