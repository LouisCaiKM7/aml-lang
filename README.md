# AML - A Manufacturing Language

Python implementation of AML (A Manufacturing Language), based on the IBM Research specification from the 1980s.

## Overview

AML is an expression-oriented, dynamically-typed programming language originally designed for robot programming and industrial automation. This implementation focuses on the computational aspects of the language, providing a complete interpreter for AML programs.

## Features

### Core Language
- **Expression-oriented** - Everything is an expression that produces a value
- **Dynamic typing** with automatic type coercion
- **Scalar types**: INTEGER (16-bit), REAL (floating-point), STRING
- **Aggregate types**: Heterogeneous ordered collections `<1, 2, 3>`
- **References** created with `&` operator
- **First-class subroutines**

### Data Types

#### Scalars
- `INTEGER` - 16-bit signed integers (-32768 to 32767)
- `REAL` - Floating-point numbers
- `STRING` - Character sequences
- `REFERENCE` - References to variables (created by `&`)
- `IDENTIFIER` - Identifier objects (created by `$`)

#### Aggregates
```aml
<1, 2, 3>           -- Simple aggregate
<'a', 1, <2, 3>>    -- Heterogeneous, nested
<>                  -- Empty aggregate (null)
```

### Operators

#### Arithmetic
- `+, -, *, /` - Standard arithmetic
- `IDIV` - Integer division
- Automatic coercion: integer → real when needed

#### Relational
- `EQ, NE, LT, LE, GT, GE` - Comparisons (return -1 for true, 0 for false)
- `VS` - Three-way comparison (returns -1, 0, or 1)

#### Logical (Bitwise)
- `AND, OR, NOT, XOR` - Bitwise operations on integers
- `ROTL` - Circular left rotation
- `TRUE = -1`, `FALSE = 0`

#### Assignment
- `=` - Assignment operator
- `IS` - Type coercion operator

#### Aggregate Operations
- `<e1, e2, ...>` - Construction
- `#` - Concatenation
- `OF` - Replication (e.g., `3 OF 5` → `<5,5,5>`)
- `|` - String concatenation
- `(i)` - Indexing (1-based)

#### Special
- `&` - Reference operator
- `!` - Dereference operator
- `$` - Identifier creation
- `?` - Type query

### Operator Mapping

Scalar operators automatically map over aggregates:
```aml
<1,2,3> + <4,5,6>    -- Result: <5,7,9>
<1,2,3> * 2          -- Result: <2,4,6>
SQRT(<1,4,9>)        -- Result: <1,2,3>
```

### Control Structures

#### Conditional
```aml
IF condition THEN expression ELSE expression
```

#### Loops
```aml
WHILE condition DO expression
FOR var = start TO end DO expression
REPEAT expression UNTIL condition
```

### Subroutines

```aml
SUBNAME: SUBR(param1, !refparam, <a,b,c>);
    -- Local variables
    x: NEW 0;              -- Allocated on each call
    y: STATIC 10;          -- Persistent across calls
    
    -- Body
    RETURN(result);
END;
```

#### Parameter Types
- **Value parameters** - Pass by value
- **Reference parameters** (`!param`) - Pass by reference
- **Aggregate parameters** - Destructuring: `<a,b,c>`
- **Optional parameters** - Accessible via `PARMS` aggregate

### Built-in Functions (150+ functions!)

### Mathematical Functions
**Trigonometry:** `SIN, COS, TAN, ASIN, ACOS, ATAN, ATAN2, SINH, COSH, TANH`
**Exponential:** `EXP, LOG, LOG10, LOG2, POW, SQRT`
**Rounding:** `ROUND, FLOOR, CEIL, TRUNC`
**Other:** `ABS, SIGN, MAX, MIN, HYPOT, DEGREES, RADIANS, FACTORIAL, GCD, LCM`
**Constants:** `PI, E, TAU`

### Linear Algebra
**Vector Ops:** `DOTPRODUCT, CROSSPRODUCT, MAGNITUDE, NORMALIZE, DISTANCE`
**Matrix Ops:** `TRANSPOSE, MATMUL, DETERMINANT, INVERSE, TRACE`
**Matrix Creation:** `IDENTITY, ZEROS, ONES, DIAGONAL`

### Aggregate/Collection Functions
**Generation:** `IOTA, RANGE, REPLICATE`
**Sorting:** `SORT, REVERSE, UNIQUE`
**Slicing:** `TAKE, DROP, SLICE, FLATTEN`
**Pairing:** `ZIP, ENUMERATE`
**Searching:** `CONTAINS, INDEXOF, COUNT`
**Building:** `APPEND, PREPEND, JOIN, RESHAPE`

### String Functions
**Manipulation:** `SUBSTR, INDEX, REPLACE, TOUPPER, TOLOWER, TRIM`
**Padding:** `PADLEFT, PADRIGHT, REPEAT`
**Splitting:** `SPLIT, CHARAT`
**Testing:** `STARTSWITH, ENDSWITH`

### Statistics
**Descriptive:** `SUM, PRODUCT, MEAN, MEDIAN, MODE, VARIANCE, STDDEV`
**Quantiles:** `QUANTILE`
**Random:** `RANDOM, RANDOMINT, RANDCHOICE, SHUFFLE, SETSEED`

### File I/O
**Basic:** `READFILE, WRITEFILE, OPEN, CLOSE, READ, READALL, WRITE, WRITELINE`
**JSON:** `TOJSON, FROMJSON`
**Formatting:** `FORMAT`

### Database (SQLite)
**Connection:** `DBCONNECT, DBCLOSE`
**Operations:** `DBEXECUTE, DBQUERY, DBCREATETABLE, DBINSERT`

### Network
**HTTP:** `HTTPGET, HTTPPOST`
**URL:** `URLENCODE, URLDECODE, PARSEURL, DOWNLOADFILE`

### System
**Time:** `TIME, NOW, SLEEP`
**Environment:** `GETENV, SETENV, GETCWD, CHDIR`
**File System:** `LISTDIR, EXISTS, ISFILE, ISDIR, FILESIZE, DELETE, RENAME, MKDIR`
**Type:** `TYPEOF, TOSTRING`
**Control:** `EXIT`

### Basic I/O
- `PRINT(...)` - Print values
- `AGGSIZE(agg)` - Number of elements
- `LENGTH(str)` - String length
- `STRING(n)` - Create string of n blanks

## Installation

No external dependencies required. Just Python 3.7+.

```bash
cd aml-lang
```

## Usage

### Run AML File
```bash
python aml.py example.aml
```

### Execute Code String
```bash
python aml.py -e "PRINT(2 + 3)"
```

### Interactive REPL
```bash
python aml.py
```

Then type AML expressions:
```
AML> x: NEW 10;
AML> y: NEW 20;
AML> x + y
30
AML> vec: NEW <1, 2, 3>;
AML> vec * 2
<2, 4, 6>
AML> exit
```

## Examples

### Basic Arithmetic
```aml
x: NEW 10;
y: NEW 20;
result: NEW x + y;
PRINT('Result:', result);
```

### Aggregates
```aml
vec1: NEW <1, 2, 3>;
vec2: NEW <4, 5, 6>;
vec3: NEW vec1 + vec2;
PRINT('Sum:', vec3);  -- <5, 7, 9>
```

### Control Flow
```aml
FOR i = 1 TO 10 DO (
    IF i EQ 5 THEN
        PRINT('Found 5!')
    ELSE
        PRINT(i)
);
```

### Subroutines
```aml
FACTORIAL: SUBR(n);
    IF n LE 1 THEN
        RETURN(1)
    ELSE
        RETURN(n * FACTORIAL(n - 1));
END;

result: NEW FACTORIAL(5);
PRINT('5! =', result);  -- 120
```

### Matrix Operations
```aml
matrix: NEW <
    <1, 2, 3>,
    <4, 5, 6>
>;

scaled: NEW matrix * 2;
PRINT(scaled);  -- <<2,4,6>, <8,10,12>>
```

## Example Programs

See the `examples/` directory:

**Core Language:**
- `01_basic_arithmetic.aml` - Basic operations
- `02_aggregates.aml` - Aggregate operations
- `03_control_flow.aml` - Conditionals and loops
- `04_subroutines.aml` - Subroutine definitions
- `05_strings.aml` - String operations
- `06_matrix_operations.aml` - Vector and matrix math

**Advanced Features:**
- `07_advanced_math.aml` - Trigonometry, exponentials, rounding
- `08_linear_algebra.aml` - Vectors, matrices, transformations
- `09_aggregate_functions.aml` - Sorting, filtering, slicing
- `10_statistics.aml` - Statistical analysis and random numbers
- `11_strings_advanced.aml` - Advanced string manipulation
- `12_file_io.aml` - File operations and JSON
- `13_database.aml` - SQLite database operations
- `14_large_scale_app.aml` - Complete data analysis pipeline

## Language Specification

Based on: **"AML: A Manufacturing Language"** by R. H. Taylor, P. D. Summers, J. M. Meyer, IBM T. J. Watson Research Center (1982)

## Implementation Notes

This implementation:
- ✅ Follows the original AML specification
- ✅ Implements all core language features
- ✅ Supports expression-oriented programming
- ✅ Implements aggregate mapping semantics
- ✅ Provides interactive REPL
- ✅ Supports file execution
- ✅ 150+ built-in functions
- ✅ Complete mathematical library (trig, exp, stats)
- ✅ Linear algebra operations
- ✅ File I/O with JSON support
- ✅ Database operations (SQLite)
- ✅ Network communication (HTTP)
- ✅ System utilities
- ✅ Large-scale application support
- ❌ Omits robot hardware control (theoretical only)
- ❌ Does not implement real-time monitoring

## Architecture

```
aml_types.py          - Core data types
aml_lexer.py          - Tokenizer
aml_ast.py            - AST node definitions
aml_parser.py         - Parser
aml_runtime.py        - Environment & scope management
aml_interpreter.py    - AST evaluator
aml.py                - Main entry point (CLI + REPL)
```

## Future Extensions

Planned features:
- Additional built-in functions (trigonometry, statistics, etc.)
- File I/O operations
- Module system
- Debugger
- More comprehensive standard library

## License

Educational implementation. Original AML language designed by IBM Research.

## References

- Taylor, R. H., Summers, P. D., & Meyer, J. M. (1982). "AML: A Manufacturing Language." IBM T. J. Watson Research Center.
