"""
Mathematical Functions for AML
Trigonometry, exponential, logarithmic, rounding, etc.
"""
import math
from aml_types import *


def map_function(func, value):
    """Helper to map function over aggregates"""
    if isinstance(value, AMLAggregate):
        result = [map_function(func, elem) for elem in value.elements]
        return AMLAggregate(result)
    return func(value)


def register_math_functions(interpreter):
    """Register mathematical functions"""
    
    # Trigonometric functions
    def builtin_sin(x):
        def sin_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.sin(real_val.value))
        return map_function(sin_scalar, x)
    
    def builtin_cos(x):
        def cos_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.cos(real_val.value))
        return map_function(cos_scalar, x)
    
    def builtin_tan(x):
        def tan_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.tan(real_val.value))
        return map_function(tan_scalar, x)
    
    def builtin_asin(x):
        def asin_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.asin(real_val.value))
        return map_function(asin_scalar, x)
    
    def builtin_acos(x):
        def acos_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.acos(real_val.value))
        return map_function(acos_scalar, x)
    
    def builtin_atan(x):
        def atan_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.atan(real_val.value))
        return map_function(atan_scalar, x)
    
    def builtin_atan2(y, x):
        y_val = coerce_to_real(y).value
        x_val = coerce_to_real(x).value
        return AMLReal(math.atan2(y_val, x_val))
    
    # Hyperbolic functions
    def builtin_sinh(x):
        def sinh_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.sinh(real_val.value))
        return map_function(sinh_scalar, x)
    
    def builtin_cosh(x):
        def cosh_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.cosh(real_val.value))
        return map_function(cosh_scalar, x)
    
    def builtin_tanh(x):
        def tanh_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.tanh(real_val.value))
        return map_function(tanh_scalar, x)
    
    # Exponential and logarithmic
    def builtin_exp(x):
        def exp_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.exp(real_val.value))
        return map_function(exp_scalar, x)
    
    def builtin_log(x):
        def log_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.log(real_val.value))
        return map_function(log_scalar, x)
    
    def builtin_log10(x):
        def log10_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.log10(real_val.value))
        return map_function(log10_scalar, x)
    
    def builtin_log2(x):
        def log2_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.log2(real_val.value))
        return map_function(log2_scalar, x)
    
    def builtin_pow(x, y):
        x_val = coerce_to_real(x).value
        y_val = coerce_to_real(y).value
        return AMLReal(math.pow(x_val, y_val))
    
    # Rounding functions
    def builtin_round(x):
        def round_scalar(val):
            real_val = coerce_to_real(val)
            return AMLInteger(round(real_val.value))
        return map_function(round_scalar, x)
    
    def builtin_floor(x):
        def floor_scalar(val):
            real_val = coerce_to_real(val)
            return AMLInteger(math.floor(real_val.value))
        return map_function(floor_scalar, x)
    
    def builtin_ceil(x):
        def ceil_scalar(val):
            real_val = coerce_to_real(val)
            return AMLInteger(math.ceil(real_val.value))
        return map_function(ceil_scalar, x)
    
    def builtin_trunc(x):
        def trunc_scalar(val):
            real_val = coerce_to_real(val)
            return AMLInteger(math.trunc(real_val.value))
        return map_function(trunc_scalar, x)
    
    # Min/Max
    def builtin_max(*args):
        if len(args) == 1 and isinstance(args[0], AMLAggregate):
            # Max of aggregate
            agg = args[0]
            if agg.is_empty():
                raise RuntimeError("MAX of empty aggregate")
            max_val = agg.elements[0]
            for elem in agg.elements[1:]:
                if isinstance(elem, (AMLInteger, AMLReal)) and isinstance(max_val, (AMLInteger, AMLReal)):
                    if from_aml_value(elem) > from_aml_value(max_val):
                        max_val = elem
            return max_val
        else:
            # Max of arguments
            max_val = args[0]
            for arg in args[1:]:
                if isinstance(arg, (AMLInteger, AMLReal)) and isinstance(max_val, (AMLInteger, AMLReal)):
                    if from_aml_value(arg) > from_aml_value(max_val):
                        max_val = arg
            return max_val
    
    def builtin_min(*args):
        if len(args) == 1 and isinstance(args[0], AMLAggregate):
            # Min of aggregate
            agg = args[0]
            if agg.is_empty():
                raise RuntimeError("MIN of empty aggregate")
            min_val = agg.elements[0]
            for elem in agg.elements[1:]:
                if isinstance(elem, (AMLInteger, AMLReal)) and isinstance(min_val, (AMLInteger, AMLReal)):
                    if from_aml_value(elem) < from_aml_value(min_val):
                        min_val = elem
            return min_val
        else:
            # Min of arguments
            min_val = args[0]
            for arg in args[1:]:
                if isinstance(arg, (AMLInteger, AMLReal)) and isinstance(min_val, (AMLInteger, AMLReal)):
                    if from_aml_value(arg) < from_aml_value(min_val):
                        min_val = arg
            return min_val
    
    # Other math functions
    def builtin_sign(x):
        def sign_scalar(val):
            if isinstance(val, (AMLInteger, AMLReal)):
                v = from_aml_value(val)
                if v > 0:
                    return AMLInteger(1)
                elif v < 0:
                    return AMLInteger(-1)
                else:
                    return AMLInteger(0)
            return AMLInteger(0)
        return map_function(sign_scalar, x)
    
    def builtin_hypot(x, y):
        x_val = coerce_to_real(x).value
        y_val = coerce_to_real(y).value
        return AMLReal(math.hypot(x_val, y_val))
    
    def builtin_degrees(x):
        def degrees_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.degrees(real_val.value))
        return map_function(degrees_scalar, x)
    
    def builtin_radians(x):
        def radians_scalar(val):
            real_val = coerce_to_real(val)
            return AMLReal(math.radians(real_val.value))
        return map_function(radians_scalar, x)
    
    def builtin_factorial(n):
        if isinstance(n, AMLInteger):
            if n.value < 0:
                raise RuntimeError("Factorial of negative number")
            return AMLInteger(math.factorial(n.value))
        raise RuntimeError("Factorial requires integer")
    
    def builtin_gcd(*args):
        if len(args) < 2:
            raise RuntimeError("GCD requires at least 2 arguments")
        result = coerce_to_int(args[0]).value
        for arg in args[1:]:
            result = math.gcd(result, coerce_to_int(arg).value)
        return AMLInteger(result)
    
    def builtin_lcm(*args):
        if len(args) < 2:
            raise RuntimeError("LCM requires at least 2 arguments")
        result = coerce_to_int(args[0]).value
        for arg in args[1:]:
            result = math.lcm(result, coerce_to_int(arg).value)
        return AMLInteger(result)
    
    # Constants
    interpreter.global_env.define('PI', AMLReal(math.pi))
    interpreter.global_env.define('E', AMLReal(math.e))
    interpreter.global_env.define('TAU', AMLReal(math.tau))
    
    # Register functions
    funcs = {
        'SIN': builtin_sin,
        'COS': builtin_cos,
        'TAN': builtin_tan,
        'ASIN': builtin_asin,
        'ACOS': builtin_acos,
        'ATAN': builtin_atan,
        'ATAN2': builtin_atan2,
        'SINH': builtin_sinh,
        'COSH': builtin_cosh,
        'TANH': builtin_tanh,
        'EXP': builtin_exp,
        'LOG': builtin_log,
        'LOG10': builtin_log10,
        'LOG2': builtin_log2,
        'POW': builtin_pow,
        'ROUND': builtin_round,
        'FLOOR': builtin_floor,
        'CEIL': builtin_ceil,
        'TRUNC': builtin_trunc,
        'MAX': builtin_max,
        'MIN': builtin_min,
        'SIGN': builtin_sign,
        'HYPOT': builtin_hypot,
        'DEGREES': builtin_degrees,
        'RADIANS': builtin_radians,
        'FACTORIAL': builtin_factorial,
        'GCD': builtin_gcd,
        'LCM': builtin_lcm,
    }
    
    for name, func in funcs.items():
        interpreter.builtins[name] = func
