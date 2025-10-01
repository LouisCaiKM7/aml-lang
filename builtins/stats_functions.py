"""
Statistics Functions for AML
"""
import math
import random
from aml_types import *


def register_stats_functions(interpreter):
    """Register statistical functions"""
    
    def builtin_sum(agg):
        """Sum of aggregate elements"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("SUM requires aggregate")
        
        total = 0.0
        for elem in agg.elements:
            total += from_aml_value(elem)
        
        # Return integer if all were integers
        if all(isinstance(e, AMLInteger) for e in agg.elements):
            return AMLInteger(int(total))
        return AMLReal(total)
    
    def builtin_product(agg):
        """Product of aggregate elements"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("PRODUCT requires aggregate")
        
        prod = 1.0
        for elem in agg.elements:
            prod *= from_aml_value(elem)
        
        if all(isinstance(e, AMLInteger) for e in agg.elements):
            return AMLInteger(int(prod))
        return AMLReal(prod)
    
    def builtin_mean(agg):
        """Average/mean of aggregate"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("MEAN requires aggregate")
        
        if agg.is_empty():
            raise RuntimeError("MEAN of empty aggregate")
        
        total = sum(from_aml_value(elem) for elem in agg.elements)
        return AMLReal(total / agg.size())
    
    def builtin_median(agg):
        """Median of aggregate"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("MEDIAN requires aggregate")
        
        if agg.is_empty():
            raise RuntimeError("MEDIAN of empty aggregate")
        
        sorted_vals = sorted([from_aml_value(elem) for elem in agg.elements])
        n = len(sorted_vals)
        
        if n % 2 == 1:
            return AMLReal(sorted_vals[n // 2])
        else:
            return AMLReal((sorted_vals[n // 2 - 1] + sorted_vals[n // 2]) / 2.0)
    
    def builtin_variance(agg):
        """Variance of aggregate"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("VARIANCE requires aggregate")
        
        if agg.size() < 2:
            raise RuntimeError("VARIANCE requires at least 2 elements")
        
        mean = from_aml_value(builtin_mean(agg))
        sum_sq_diff = sum((from_aml_value(elem) - mean) ** 2 for elem in agg.elements)
        
        return AMLReal(sum_sq_diff / (agg.size() - 1))
    
    def builtin_stddev(agg):
        """Standard deviation of aggregate"""
        var = from_aml_value(builtin_variance(agg))
        return AMLReal(math.sqrt(var))
    
    def builtin_mode(agg):
        """Most frequent element"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("MODE requires aggregate")
        
        if agg.is_empty():
            raise RuntimeError("MODE of empty aggregate")
        
        # Count frequencies
        freq = {}
        for elem in agg.elements:
            val = from_aml_value(elem)
            freq[val] = freq.get(val, 0) + 1
        
        # Find max frequency
        max_freq = max(freq.values())
        for val, count in freq.items():
            if count == max_freq:
                return to_aml_value(val)
        
        return agg.elements[0]
    
    def builtin_quantile(agg, q):
        """Q-th quantile (q between 0 and 1)"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("QUANTILE requires aggregate")
        
        if agg.is_empty():
            raise RuntimeError("QUANTILE of empty aggregate")
        
        q_val = coerce_to_real(q).value
        if not 0 <= q_val <= 1:
            raise RuntimeError("QUANTILE: q must be between 0 and 1")
        
        sorted_vals = sorted([from_aml_value(elem) for elem in agg.elements])
        n = len(sorted_vals)
        
        index = q_val * (n - 1)
        lower = int(math.floor(index))
        upper = int(math.ceil(index))
        
        if lower == upper:
            return AMLReal(sorted_vals[lower])
        else:
            # Linear interpolation
            weight = index - lower
            return AMLReal(sorted_vals[lower] * (1 - weight) + sorted_vals[upper] * weight)
    
    def builtin_random():
        """Random number [0, 1)"""
        return AMLReal(random.random())
    
    def builtin_randomint(min_val, max_val):
        """Random integer [min, max]"""
        min_int = coerce_to_int(min_val).value
        max_int = coerce_to_int(max_val).value
        return AMLInteger(random.randint(min_int, max_int))
    
    def builtin_randchoice(agg):
        """Random element from aggregate"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("RANDCHOICE requires aggregate")
        
        if agg.is_empty():
            raise RuntimeError("RANDCHOICE of empty aggregate")
        
        return random.choice(agg.elements)
    
    def builtin_shuffle(agg):
        """Shuffle aggregate randomly"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("SHUFFLE requires aggregate")
        
        elements = agg.elements[:]
        random.shuffle(elements)
        return AMLAggregate(elements)
    
    def builtin_setseed(seed):
        """Set random seed"""
        seed_val = coerce_to_int(seed).value
        random.seed(seed_val)
        return NULL_AGGREGATE
    
    # Register functions
    funcs = {
        'SUM': builtin_sum,
        'PRODUCT': builtin_product,
        'MEAN': builtin_mean,
        'MEDIAN': builtin_median,
        'VARIANCE': builtin_variance,
        'STDDEV': builtin_stddev,
        'MODE': builtin_mode,
        'QUANTILE': builtin_quantile,
        'RANDOM': builtin_random,
        'RANDOMINT': builtin_randomint,
        'RANDCHOICE': builtin_randchoice,
        'SHUFFLE': builtin_shuffle,
        'SETSEED': builtin_setseed,
    }
    
    for name, func in funcs.items():
        interpreter.builtins[name] = func
