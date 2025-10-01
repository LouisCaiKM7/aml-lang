"""
I/O Functions for AML
File operations, formatted I/O
"""
import json
from aml_types import *


# Global file handle registry
_file_handles = {}
_next_channel = 1


def register_io_functions(interpreter):
    """Register I/O functions"""
    
    global _next_channel, _file_handles
    
    def builtin_open(filename, mode=None):
        """Open file and return channel number"""
        global _next_channel, _file_handles
        
        if not isinstance(filename, AMLString):
            raise RuntimeError("OPEN requires string filename")
        
        mode_str = 'r' if mode is None else from_aml_value(mode)
        
        try:
            handle = open(filename.value, mode_str)
            channel = _next_channel
            _file_handles[channel] = handle
            _next_channel += 1
            return AMLInteger(channel)
        except Exception as e:
            raise RuntimeError(f"OPEN failed: {e}")
    
    def builtin_close(channel):
        """Close file channel"""
        global _file_handles
        
        chan_num = coerce_to_int(channel).value
        if chan_num in _file_handles:
            _file_handles[chan_num].close()
            del _file_handles[chan_num]
            return NULL_AGGREGATE
        raise RuntimeError(f"Invalid channel: {chan_num}")
    
    def builtin_read(channel):
        """Read line from channel"""
        global _file_handles
        
        chan_num = coerce_to_int(channel).value
        if chan_num in _file_handles:
            line = _file_handles[chan_num].readline()
            if line.endswith('\n'):
                line = line[:-1]
            return AMLString(line)
        raise RuntimeError(f"Invalid channel: {chan_num}")
    
    def builtin_readall(channel):
        """Read entire file"""
        global _file_handles
        
        chan_num = coerce_to_int(channel).value
        if chan_num in _file_handles:
            content = _file_handles[chan_num].read()
            return AMLString(content)
        raise RuntimeError(f"Invalid channel: {chan_num}")
    
    def builtin_write(channel, *data):
        """Write data to channel"""
        global _file_handles
        
        chan_num = coerce_to_int(channel).value
        if chan_num in _file_handles:
            for item in data:
                _file_handles[chan_num].write(str(from_aml_value(item)))
            return NULL_AGGREGATE
        raise RuntimeError(f"Invalid channel: {chan_num}")
    
    def builtin_writeline(channel, data):
        """Write line to channel"""
        global _file_handles
        
        chan_num = coerce_to_int(channel).value
        if chan_num in _file_handles:
            _file_handles[chan_num].write(str(from_aml_value(data)) + '\n')
            return NULL_AGGREGATE
        raise RuntimeError(f"Invalid channel: {chan_num}")
    
    def builtin_readfile(filename):
        """Read entire file contents"""
        if not isinstance(filename, AMLString):
            raise RuntimeError("READFILE requires string")
        
        try:
            with open(filename.value, 'r') as f:
                return AMLString(f.read())
        except Exception as e:
            raise RuntimeError(f"READFILE failed: {e}")
    
    def builtin_writefile(filename, data):
        """Write data to file"""
        if not isinstance(filename, AMLString):
            raise RuntimeError("WRITEFILE requires string")
        
        try:
            with open(filename.value, 'w') as f:
                f.write(str(from_aml_value(data)))
            return NULL_AGGREGATE
        except Exception as e:
            raise RuntimeError(f"WRITEFILE failed: {e}")
    
    def builtin_tojson(data):
        """Convert AML data to JSON string"""
        def convert(val):
            if isinstance(val, (AMLInteger, AMLReal)):
                return val.value
            elif isinstance(val, AMLString):
                return val.value
            elif isinstance(val, AMLAggregate):
                return [convert(elem) for elem in val.elements]
            else:
                return str(val)
        
        try:
            python_data = convert(data)
            return AMLString(json.dumps(python_data))
        except Exception as e:
            raise RuntimeError(f"TOJSON failed: {e}")
    
    def builtin_fromjson(json_string):
        """Parse JSON string to AML data"""
        if not isinstance(json_string, AMLString):
            raise RuntimeError("FROMJSON requires string")
        
        def convert(val):
            if isinstance(val, bool):
                return AMLInteger(TRUE if val else FALSE)
            elif isinstance(val, int):
                return AMLInteger(val)
            elif isinstance(val, float):
                return AMLReal(val)
            elif isinstance(val, str):
                return AMLString(val)
            elif isinstance(val, list):
                return AMLAggregate([convert(item) for item in val])
            else:
                return AMLString(str(val))
        
        try:
            python_data = json.loads(json_string.value)
            return convert(python_data)
        except Exception as e:
            raise RuntimeError(f"FROMJSON failed: {e}")
    
    def builtin_format(fmt, *args):
        """Format string with arguments"""
        if not isinstance(fmt, AMLString):
            raise RuntimeError("FORMAT requires string")
        
        try:
            values = [from_aml_value(arg) for arg in args]
            result = fmt.value % tuple(values) if values else fmt.value
            return AMLString(result)
        except Exception as e:
            raise RuntimeError(f"FORMAT failed: {e}")
    
    # Register functions
    funcs = {
        'OPEN': builtin_open,
        'CLOSE': builtin_close,
        'READ': builtin_read,
        'READALL': builtin_readall,
        'WRITE': builtin_write,
        'WRITELINE': builtin_writeline,
        'READFILE': builtin_readfile,
        'WRITEFILE': builtin_writefile,
        'TOJSON': builtin_tojson,
        'FROMJSON': builtin_fromjson,
        'FORMAT': builtin_format,
    }
    
    for name, func in funcs.items():
        interpreter.builtins[name] = func
