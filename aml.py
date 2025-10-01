"""
AML - Main entry point
Supports both file execution and interactive REPL
Usage:
    python aml.py              # Start REPL
    python aml.py file.aml     # Execute file
    python aml.py -e "code"    # Execute code string
"""
import sys
import os
from aml_lexer import tokenize
from aml_parser import parse
from aml_interpreter import Interpreter
from aml_types import *


def run_file(filename: str):
    """Execute an AML file"""
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found")
        return 1
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            source = f.read()
        
        # Tokenize
        tokens = tokenize(source)
        
        # Parse
        ast = parse(tokens)
        
        # Interpret
        interpreter = Interpreter()
        result = interpreter.run(ast)
        
        # Print result if not null
        if not (isinstance(result, AMLAggregate) and result.is_empty()):
            print(result)
        
        return 0
    
    except SyntaxError as e:
        print(f"Syntax Error: {e}")
        return 1
    except RuntimeError as e:
        print(f"Runtime Error: {e}")
        return 1
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


def run_code(code: str):
    """Execute AML code string"""
    try:
        # Tokenize
        tokens = tokenize(code)
        
        # Parse
        ast = parse(tokens)
        
        # Interpret
        interpreter = Interpreter()
        result = interpreter.run(ast)
        
        # Print result if not null
        if not (isinstance(result, AMLAggregate) and result.is_empty()):
            print(result)
        
        return 0
    
    except SyntaxError as e:
        print(f"Syntax Error: {e}")
        return 1
    except RuntimeError as e:
        print(f"Runtime Error: {e}")
        return 1
    except Exception as e:
        print(f"Error: {e}")
        return 1


def repl():
    """Interactive REPL"""
    print("AML - A Manufacturing Language")
    print("Version 1.0 (Python Implementation)")
    print("Type 'exit' or 'quit' to exit\n")
    
    interpreter = Interpreter()
    
    while True:
        try:
            # Read input
            line = input("AML> ")
            
            # Check for exit
            if line.strip().lower() in ['exit', 'quit']:
                break
            
            # Skip empty lines
            if not line.strip():
                continue
            
            # Tokenize
            tokens = tokenize(line)
            
            # Parse
            ast = parse(tokens)
            
            # Evaluate
            result = interpreter.run(ast)
            
            # Print result if not null
            if not (isinstance(result, AMLAggregate) and result.is_empty()):
                print(result)
        
        except EOFError:
            print("\nExiting...")
            break
        except KeyboardInterrupt:
            print("\nInterrupted. Type 'exit' to quit.")
            continue
        except SyntaxError as e:
            print(f"Syntax Error: {e}")
        except RuntimeError as e:
            print(f"Runtime Error: {e}")
        except Exception as e:
            print(f"Error: {e}")


def print_help():
    """Print usage help"""
    help_text = """
AML - A Manufacturing Language (Python Implementation)

Usage:
    python aml.py                  Start interactive REPL
    python aml.py <file.aml>       Execute AML file
    python aml.py -e "<code>"      Execute code string
    python aml.py -h, --help       Show this help

Examples:
    python aml.py                  # Start REPL
    python aml.py example.aml      # Run example.aml
    python aml.py -e "2 + 3"       # Evaluate expression

AML Language Features:
- Expression-oriented programming
- Scalar types: INTEGER, REAL, STRING
- Aggregate types: <1, 2, 3>
- Operators: +, -, *, /, IDIV, EQ, LT, AND, OR, etc.
- Control flow: IF/THEN/ELSE, WHILE, FOR, REPEAT
- Subroutines with value/reference/aggregate parameters
- Built-in functions: SQRT, ABS, PRINT, etc.
"""
    print(help_text)


def main():
    """Main entry point"""
    if len(sys.argv) == 1:
        # No arguments - start REPL
        repl()
        return 0
    
    # Parse command line arguments
    if sys.argv[1] in ['-h', '--help']:
        print_help()
        return 0
    
    elif sys.argv[1] == '-e':
        # Execute code string
        if len(sys.argv) < 3:
            print("Error: No code provided")
            print("Usage: python aml.py -e \"<code>\"")
            return 1
        code = sys.argv[2]
        return run_code(code)
    
    else:
        # Execute file
        filename = sys.argv[1]
        return run_file(filename)


if __name__ == '__main__':
    sys.exit(main())
