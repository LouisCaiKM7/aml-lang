"""
AML Data Types - Core type system for AML language
Implements scalar and aggregate types per specification
"""
from typing import Any, List, Union, Optional
from dataclasses import dataclass


class AMLValue:
    """Base class for all AML values"""
    def __repr__(self):
        return f"{self.__class__.__name__}({self.value})"


class AMLInteger(AMLValue):
    """AML Integer type - 16-bit signed integer"""
    def __init__(self, value: int):
        # Clamp to 16-bit range, coerce to real if overflow
        if -32768 <= value <= 32767:
            self.value = int(value)
            self.is_real = False
        else:
            # Coerce to real on overflow
            self.value = float(value)
            self.is_real = True
    
    def get_value(self):
        return self.value
    
    def __repr__(self):
        return str(self.value)


class AMLReal(AMLValue):
    """AML Real type - floating point number"""
    def __init__(self, value: float):
        self.value = float(value)
    
    def get_value(self):
        return self.value
    
    def __repr__(self):
        return str(self.value)


class AMLString(AMLValue):
    """AML String type - sequence of 8-bit characters"""
    def __init__(self, value: str):
        self.value = str(value)
    
    def get_value(self):
        return self.value
    
    def __repr__(self):
        return f"'{self.value}'"


class AMLReference(AMLValue):
    """AML Reference type - created by & operator"""
    def __init__(self, name: str, env=None):
        self.name = name  # Variable name
        self.env = env    # Environment for dereferencing
    
    def __repr__(self):
        return f"&{self.name}"


class AMLIdentifier(AMLValue):
    """AML Identifier type - created by $ operator"""
    def __init__(self, name: str):
        self.value = name
    
    def __repr__(self):
        return f"${self.value}"


class AMLLabel(AMLValue):
    """AML Label type - for control flow"""
    def __init__(self, name: str):
        self.value = name
    
    def __repr__(self):
        return f"@{self.value}"


class AMLAggregate(AMLValue):
    """
    AML Aggregate type - heterogeneous ordered collection
    Represented as <e1, e2, ..., en>
    """
    def __init__(self, elements: List[Any]):
        self.elements = elements
    
    def get_value(self):
        return self.elements
    
    def size(self):
        return len(self.elements)
    
    def is_empty(self):
        return len(self.elements) == 0
    
    def get(self, index):
        """Get element at index (1-based per AML spec)"""
        if isinstance(index, int):
            if 1 <= index <= len(self.elements):
                return self.elements[index - 1]
            else:
                raise IndexError(f"Aggregate index {index} out of range")
        return None
    
    def __repr__(self):
        if self.is_empty():
            return "<>"
        elements_str = ", ".join(str(e) for e in self.elements)
        return f"<{elements_str}>"


class AMLSubroutine:
    """AML Subroutine definition"""
    def __init__(self, name: str, params: List, body: List, env):
        self.name = name
        self.params = params  # Formal parameters
        self.body = body      # Statement list
        self.env = env        # Closure environment
        self.static_vars = {} # Static variable storage
    
    def __repr__(self):
        return f"<SUBR {self.name}>"


# Null/Empty aggregate constant
NULL_AGGREGATE = AMLAggregate([])

# Boolean constants (per spec: TRUE = -1, FALSE = 0)
TRUE = -1
FALSE = 0


def to_aml_value(value):
    """Convert Python value to AML value"""
    if isinstance(value, AMLValue):
        return value
    elif isinstance(value, bool):
        return AMLInteger(TRUE if value else FALSE)
    elif isinstance(value, int):
        return AMLInteger(value)
    elif isinstance(value, float):
        return AMLReal(value)
    elif isinstance(value, str):
        return AMLString(value)
    elif isinstance(value, list):
        return AMLAggregate([to_aml_value(v) for v in value])
    else:
        return value


def from_aml_value(value):
    """Convert AML value to Python value"""
    if isinstance(value, AMLInteger):
        return value.value
    elif isinstance(value, AMLReal):
        return value.value
    elif isinstance(value, AMLString):
        return value.value
    elif isinstance(value, AMLAggregate):
        return [from_aml_value(v) for v in value.elements]
    else:
        return value


def is_true(value):
    """
    Determine truth value per AML spec:
    - 0, 0.0, '', <> are false
    - Everything else is true
    """
    if isinstance(value, AMLInteger):
        return value.value != 0
    elif isinstance(value, AMLReal):
        return value.value != 0.0
    elif isinstance(value, AMLString):
        return len(value.value) > 0
    elif isinstance(value, AMLAggregate):
        return not value.is_empty()
    else:
        return True


def coerce_to_real(value):
    """Coerce value to real"""
    if isinstance(value, AMLReal):
        return value
    elif isinstance(value, AMLInteger):
        return AMLReal(float(value.value))
    elif isinstance(value, str):
        return AMLReal(float(value))
    elif isinstance(value, (int, float)):
        return AMLReal(float(value))
    else:
        raise TypeError(f"Cannot coerce {value} to real")


def coerce_to_int(value):
    """Coerce value to integer (rounding if real)"""
    if isinstance(value, AMLInteger):
        return value
    elif isinstance(value, AMLReal):
        return AMLInteger(round(value.value))
    elif isinstance(value, str):
        return AMLInteger(int(float(value)))
    elif isinstance(value, (int, float)):
        return AMLInteger(round(value))
    else:
        raise TypeError(f"Cannot coerce {value} to integer")


def get_type_name(value):
    """Get type name for AML value"""
    if isinstance(value, AMLInteger):
        return "INTEGER"
    elif isinstance(value, AMLReal):
        return "REAL"
    elif isinstance(value, AMLString):
        return "STRING"
    elif isinstance(value, AMLReference):
        return "REFERENCE"
    elif isinstance(value, AMLIdentifier):
        return "IDENTIFIER"
    elif isinstance(value, AMLLabel):
        return "LABEL"
    elif isinstance(value, AMLAggregate):
        return "AGGREGATE"
    elif isinstance(value, AMLSubroutine):
        return "SUBROUTINE"
    else:
        return "UNKNOWN"
