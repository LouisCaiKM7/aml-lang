"""
Aggregate/Collection Functions for AML
Functional programming, sorting, filtering, etc.
"""
from aml_types import *


def register_aggregate_functions(interpreter):
    """Register aggregate manipulation functions"""
    
    def builtin_iota(n):
        """Generate aggregate <1, 2, ..., n>"""
        if not isinstance(n, AMLInteger):
            raise RuntimeError("IOTA requires integer")
        
        return AMLAggregate([AMLInteger(i) for i in range(1, n.value + 1)])
    
    def builtin_range(start, end, step=None):
        """Generate range of numbers"""
        start_val = coerce_to_int(start).value
        end_val = coerce_to_int(end).value
        step_val = 1 if step is None else coerce_to_int(step).value
        
        if step_val == 0:
            raise RuntimeError("RANGE step cannot be zero")
        
        result = []
        current = start_val
        if step_val > 0:
            while current <= end_val:
                result.append(AMLInteger(current))
                current += step_val
        else:
            while current >= end_val:
                result.append(AMLInteger(current))
                current += step_val
        
        return AMLAggregate(result)
    
    def builtin_reverse(agg):
        """Reverse an aggregate"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("REVERSE requires aggregate")
        
        return AMLAggregate(list(reversed(agg.elements)))
    
    def builtin_sort(agg):
        """Sort an aggregate in ascending order"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("SORT requires aggregate")
        
        # Sort using Python's sort with comparison of values
        sorted_elements = sorted(agg.elements, key=lambda x: from_aml_value(x))
        return AMLAggregate(sorted_elements)
    
    def builtin_unique(agg):
        """Remove duplicates from aggregate"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("UNIQUE requires aggregate")
        
        seen = []
        result = []
        for elem in agg.elements:
            # Check if we've seen this value
            found = False
            for s in seen:
                if from_aml_value(elem) == from_aml_value(s):
                    found = True
                    break
            if not found:
                seen.append(elem)
                result.append(elem)
        
        return AMLAggregate(result)
    
    def builtin_flatten(agg):
        """Flatten nested aggregates one level"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("FLATTEN requires aggregate")
        
        result = []
        for elem in agg.elements:
            if isinstance(elem, AMLAggregate):
                result.extend(elem.elements)
            else:
                result.append(elem)
        
        return AMLAggregate(result)
    
    def builtin_take(n, agg):
        """Take first n elements"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("TAKE requires aggregate")
        
        n_val = coerce_to_int(n).value
        return AMLAggregate(agg.elements[:n_val])
    
    def builtin_drop(n, agg):
        """Drop first n elements"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("DROP requires aggregate")
        
        n_val = coerce_to_int(n).value
        return AMLAggregate(agg.elements[n_val:])
    
    def builtin_slice(start, end, agg):
        """Extract slice from aggregate"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("SLICE requires aggregate")
        
        start_val = coerce_to_int(start).value - 1  # Convert to 0-based
        end_val = coerce_to_int(end).value
        return AMLAggregate(agg.elements[start_val:end_val])
    
    def builtin_zip(agg1, agg2):
        """Zip two aggregates into pairs"""
        if not isinstance(agg1, AMLAggregate) or not isinstance(agg2, AMLAggregate):
            raise RuntimeError("ZIP requires two aggregates")
        
        result = []
        for i in range(min(agg1.size(), agg2.size())):
            result.append(AMLAggregate([agg1.elements[i], agg2.elements[i]]))
        
        return AMLAggregate(result)
    
    def builtin_enumerate(agg):
        """Add indices to aggregate elements"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("ENUMERATE requires aggregate")
        
        result = []
        for i, elem in enumerate(agg.elements, 1):
            result.append(AMLAggregate([AMLInteger(i), elem]))
        
        return AMLAggregate(result)
    
    def builtin_replicate(n, value):
        """Create aggregate with n copies of value"""
        n_val = coerce_to_int(n).value
        return AMLAggregate([value for _ in range(n_val)])
    
    def builtin_contains(agg, value):
        """Check if aggregate contains value"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("CONTAINS requires aggregate")
        
        val = from_aml_value(value)
        for elem in agg.elements:
            if from_aml_value(elem) == val:
                return AMLInteger(TRUE)
        
        return AMLInteger(FALSE)
    
    def builtin_indexof(agg, value):
        """Find first index of value in aggregate (1-based, 0 if not found)"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("INDEXOF requires aggregate")
        
        val = from_aml_value(value)
        for i, elem in enumerate(agg.elements, 1):
            if from_aml_value(elem) == val:
                return AMLInteger(i)
        
        return AMLInteger(0)
    
    def builtin_count(agg, value):
        """Count occurrences of value in aggregate"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("COUNT requires aggregate")
        
        val = from_aml_value(value)
        count = 0
        for elem in agg.elements:
            if from_aml_value(elem) == val:
                count += 1
        
        return AMLInteger(count)
    
    def builtin_append(agg, value):
        """Append value to aggregate"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("APPEND requires aggregate")
        
        return AMLAggregate(agg.elements + [value])
    
    def builtin_prepend(value, agg):
        """Prepend value to aggregate"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("PREPEND requires aggregate")
        
        return AMLAggregate([value] + agg.elements)
    
    def builtin_join(agg, sep=None):
        """Join aggregate elements into string"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("JOIN requires aggregate")
        
        separator = '' if sep is None else from_aml_value(sep)
        strings = [str(from_aml_value(elem)) for elem in agg.elements]
        return AMLString(separator.join(strings))
    
    def builtin_reshape(agg, rows, cols):
        """Reshape 1D aggregate into 2D matrix"""
        if not isinstance(agg, AMLAggregate):
            raise RuntimeError("RESHAPE requires aggregate")
        
        rows_val = coerce_to_int(rows).value
        cols_val = coerce_to_int(cols).value
        
        if agg.size() != rows_val * cols_val:
            raise RuntimeError(f"RESHAPE: size mismatch {agg.size()} != {rows_val}*{cols_val}")
        
        result = []
        idx = 0
        for i in range(rows_val):
            row = []
            for j in range(cols_val):
                row.append(agg.elements[idx])
                idx += 1
            result.append(AMLAggregate(row))
        
        return AMLAggregate(result)
    
    # Register functions
    funcs = {
        'IOTA': builtin_iota,
        'RANGE': builtin_range,
        'REVERSE': builtin_reverse,
        'SORT': builtin_sort,
        'UNIQUE': builtin_unique,
        'FLATTEN': builtin_flatten,
        'TAKE': builtin_take,
        'DROP': builtin_drop,
        'SLICE': builtin_slice,
        'ZIP': builtin_zip,
        'ENUMERATE': builtin_enumerate,
        'REPLICATE': builtin_replicate,
        'CONTAINS': builtin_contains,
        'INDEXOF': builtin_indexof,
        'COUNT': builtin_count,
        'APPEND': builtin_append,
        'PREPEND': builtin_prepend,
        'JOIN': builtin_join,
        'RESHAPE': builtin_reshape,
    }
    
    for name, func in funcs.items():
        interpreter.builtins[name] = func
