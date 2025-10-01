"""
System Functions for AML
Time, environment variables, process control, etc.
"""
import time
import os
import sys
from datetime import datetime
from aml_types import *


def register_system_functions(interpreter):
    """Register system utility functions"""
    
    def builtin_time():
        """Current timestamp (seconds since epoch)"""
        return AMLReal(time.time())
    
    def builtin_now():
        """Current date/time as string"""
        return AMLString(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    
    def builtin_sleep(seconds):
        """Sleep for specified seconds"""
        sec = coerce_to_real(seconds).value
        time.sleep(sec)
        return NULL_AGGREGATE
    
    def builtin_getenv(name):
        """Get environment variable"""
        if not isinstance(name, AMLString):
            raise RuntimeError("GETENV requires string")
        
        value = os.environ.get(name.value, '')
        return AMLString(value)
    
    def builtin_setenv(name, value):
        """Set environment variable"""
        if not isinstance(name, AMLString):
            raise RuntimeError("SETENV requires string name")
        
        os.environ[name.value] = str(from_aml_value(value))
        return NULL_AGGREGATE
    
    def builtin_getcwd():
        """Get current working directory"""
        return AMLString(os.getcwd())
    
    def builtin_chdir(path):
        """Change working directory"""
        if not isinstance(path, AMLString):
            raise RuntimeError("CHDIR requires string")
        
        try:
            os.chdir(path.value)
            return NULL_AGGREGATE
        except Exception as e:
            raise RuntimeError(f"CHDIR failed: {e}")
    
    def builtin_listdir(path=None):
        """List directory contents"""
        dir_path = os.getcwd() if path is None else from_aml_value(path)
        
        try:
            entries = os.listdir(dir_path)
            return AMLAggregate([AMLString(e) for e in entries])
        except Exception as e:
            raise RuntimeError(f"LISTDIR failed: {e}")
    
    def builtin_exists(path):
        """Check if file/directory exists"""
        if not isinstance(path, AMLString):
            raise RuntimeError("EXISTS requires string")
        
        return AMLInteger(TRUE if os.path.exists(path.value) else FALSE)
    
    def builtin_isfile(path):
        """Check if path is a file"""
        if not isinstance(path, AMLString):
            raise RuntimeError("ISFILE requires string")
        
        return AMLInteger(TRUE if os.path.isfile(path.value) else FALSE)
    
    def builtin_isdir(path):
        """Check if path is a directory"""
        if not isinstance(path, AMLString):
            raise RuntimeError("ISDIR requires string")
        
        return AMLInteger(TRUE if os.path.isdir(path.value) else FALSE)
    
    def builtin_filesize(path):
        """Get file size in bytes"""
        if not isinstance(path, AMLString):
            raise RuntimeError("FILESIZE requires string")
        
        try:
            size = os.path.getsize(path.value)
            return AMLInteger(size)
        except Exception as e:
            raise RuntimeError(f"FILESIZE failed: {e}")
    
    def builtin_delete(path):
        """Delete file"""
        if not isinstance(path, AMLString):
            raise RuntimeError("DELETE requires string")
        
        try:
            os.remove(path.value)
            return NULL_AGGREGATE
        except Exception as e:
            raise RuntimeError(f"DELETE failed: {e}")
    
    def builtin_rename(old_path, new_path):
        """Rename file"""
        if not isinstance(old_path, AMLString) or not isinstance(new_path, AMLString):
            raise RuntimeError("RENAME requires two strings")
        
        try:
            os.rename(old_path.value, new_path.value)
            return NULL_AGGREGATE
        except Exception as e:
            raise RuntimeError(f"RENAME failed: {e}")
    
    def builtin_mkdir(path):
        """Create directory"""
        if not isinstance(path, AMLString):
            raise RuntimeError("MKDIR requires string")
        
        try:
            os.makedirs(path.value, exist_ok=True)
            return NULL_AGGREGATE
        except Exception as e:
            raise RuntimeError(f"MKDIR failed: {e}")
    
    def builtin_typeof(value):
        """Get detailed type information"""
        return AMLString(get_type_name(value))
    
    def builtin_tostring(value):
        """Convert any value to string"""
        return AMLString(str(from_aml_value(value)))
    
    def builtin_exit(code=None):
        """Exit program"""
        exit_code = 0 if code is None else coerce_to_int(code).value
        sys.exit(exit_code)
    
    # Register functions
    funcs = {
        'TIME': builtin_time,
        'NOW': builtin_now,
        'SLEEP': builtin_sleep,
        'GETENV': builtin_getenv,
        'SETENV': builtin_setenv,
        'GETCWD': builtin_getcwd,
        'CHDIR': builtin_chdir,
        'LISTDIR': builtin_listdir,
        'EXISTS': builtin_exists,
        'ISFILE': builtin_isfile,
        'ISDIR': builtin_isdir,
        'FILESIZE': builtin_filesize,
        'DELETE': builtin_delete,
        'RENAME': builtin_rename,
        'MKDIR': builtin_mkdir,
        'TYPEOF': builtin_typeof,
        'TOSTRING': builtin_tostring,
        'EXIT': builtin_exit,
    }
    
    for name, func in funcs.items():
        interpreter.builtins[name] = func
