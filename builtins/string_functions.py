"""
String Functions for AML
"""
from aml_types import *


def register_string_functions(interpreter):
    """Register string manipulation functions"""
    
    def builtin_substr(string, start, length=None):
        """Extract substring"""
        if not isinstance(string, AMLString):
            raise RuntimeError("SUBSTR requires string")
        
        start_idx = coerce_to_int(start).value - 1  # Convert to 0-based
        if length is None:
            return AMLString(string.value[start_idx:])
        else:
            len_val = coerce_to_int(length).value
            return AMLString(string.value[start_idx:start_idx + len_val])
    
    def builtin_index(string, pattern):
        """Find first occurrence of pattern (1-based, 0 if not found)"""
        if not isinstance(string, AMLString) or not isinstance(pattern, AMLString):
            raise RuntimeError("INDEX requires two strings")
        
        idx = string.value.find(pattern.value)
        return AMLInteger(idx + 1 if idx != -1 else 0)
    
    def builtin_replace(string, old, new):
        """Replace all occurrences"""
        if not isinstance(string, AMLString):
            raise RuntimeError("REPLACE requires string")
        
        old_str = from_aml_value(old)
        new_str = from_aml_value(new)
        return AMLString(string.value.replace(old_str, new_str))
    
    def builtin_toupper(string):
        """Convert to uppercase"""
        if not isinstance(string, AMLString):
            raise RuntimeError("TOUPPER requires string")
        return AMLString(string.value.upper())
    
    def builtin_tolower(string):
        """Convert to lowercase"""
        if not isinstance(string, AMLString):
            raise RuntimeError("TOLOWER requires string")
        return AMLString(string.value.lower())
    
    def builtin_trim(string):
        """Remove leading and trailing whitespace"""
        if not isinstance(string, AMLString):
            raise RuntimeError("TRIM requires string")
        return AMLString(string.value.strip())
    
    def builtin_split(string, delimiter=None):
        """Split string into aggregate"""
        if not isinstance(string, AMLString):
            raise RuntimeError("SPLIT requires string")
        
        if delimiter is None:
            parts = string.value.split()
        else:
            delim = from_aml_value(delimiter)
            parts = string.value.split(delim)
        
        return AMLAggregate([AMLString(p) for p in parts])
    
    def builtin_startswith(string, prefix):
        """Check if string starts with prefix"""
        if not isinstance(string, AMLString) or not isinstance(prefix, AMLString):
            raise RuntimeError("STARTSWITH requires two strings")
        
        return AMLInteger(TRUE if string.value.startswith(prefix.value) else FALSE)
    
    def builtin_endswith(string, suffix):
        """Check if string ends with suffix"""
        if not isinstance(string, AMLString) or not isinstance(suffix, AMLString):
            raise RuntimeError("ENDSWITH requires two strings")
        
        return AMLInteger(TRUE if string.value.endswith(suffix.value) else FALSE)
    
    def builtin_padleft(string, width, fillchar=None):
        """Pad string on the left"""
        if not isinstance(string, AMLString):
            raise RuntimeError("PADLEFT requires string")
        
        width_val = coerce_to_int(width).value
        fill = ' ' if fillchar is None else from_aml_value(fillchar)[0]
        return AMLString(string.value.rjust(width_val, fill))
    
    def builtin_padright(string, width, fillchar=None):
        """Pad string on the right"""
        if not isinstance(string, AMLString):
            raise RuntimeError("PADRIGHT requires string")
        
        width_val = coerce_to_int(width).value
        fill = ' ' if fillchar is None else from_aml_value(fillchar)[0]
        return AMLString(string.value.ljust(width_val, fill))
    
    def builtin_repeatstr(string, count):
        """Repeat string n times"""
        if not isinstance(string, AMLString):
            raise RuntimeError("REPEATSTR requires string")
        
        count_val = coerce_to_int(count).value
        return AMLString(string.value * count_val)
    
    def builtin_charat(string, index):
        """Get character at index (1-based)"""
        if not isinstance(string, AMLString):
            raise RuntimeError("CHARAT requires string")
        
        idx = coerce_to_int(index).value - 1
        if 0 <= idx < len(string.value):
            return AMLString(string.value[idx])
        raise RuntimeError(f"CHARAT: index {index} out of range")
    
    # Register functions
    funcs = {
        'SUBSTR': builtin_substr,
        'INDEX': builtin_index,
        'REPLACE': builtin_replace,
        'TOUPPER': builtin_toupper,
        'TOLOWER': builtin_tolower,
        'TRIM': builtin_trim,
        'SPLIT': builtin_split,
        'STARTSWITH': builtin_startswith,
        'ENDSWITH': builtin_endswith,
        'PADLEFT': builtin_padleft,
        'PADRIGHT': builtin_padright,
        'REPEATSTR': builtin_repeatstr,
        'CHARAT': builtin_charat,
    }
    
    for name, func in funcs.items():
        interpreter.builtins[name] = func
