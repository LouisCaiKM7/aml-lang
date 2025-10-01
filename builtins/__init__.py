"""
AML Built-in Functions Library
Comprehensive standard library for AML language
"""

from .math_functions import register_math_functions
from .linalg_functions import register_linalg_functions
from .string_functions import register_string_functions
from .aggregate_functions import register_aggregate_functions
from .stats_functions import register_stats_functions
from .io_functions import register_io_functions
from .network_functions import register_network_functions
from .database_functions import register_database_functions
from .system_functions import register_system_functions


def register_all_builtins(interpreter):
    """Register all built-in functions with the interpreter"""
    register_math_functions(interpreter)
    register_linalg_functions(interpreter)
    register_string_functions(interpreter)
    register_aggregate_functions(interpreter)
    register_stats_functions(interpreter)
    register_io_functions(interpreter)
    register_network_functions(interpreter)
    register_database_functions(interpreter)
    register_system_functions(interpreter)
