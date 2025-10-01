"""
AML Interpreter - Evaluates AST nodes
"""
from typing import Any, List
from aml_ast import *
from aml_types import *
from aml_runtime import *
import math


class Interpreter:
    """AML Interpreter - evaluates AST and manages execution"""
    
    def __init__(self):
        self.global_env = Environment()
        self.current_env = self.global_env
        self.builtins = {}  # Store builtin functions
        self.setup_builtins()
    
    def setup_builtins(self):
        """Setup built-in constants and functions"""
        # Boolean constants
        self.global_env.define('TRUE', AMLInteger(TRUE))
        self.global_env.define('FALSE', AMLInteger(FALSE))
        
        # Load all builtin function libraries
        try:
            import sys
            import os
            import importlib.util
            
            # Get the directory containing this file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            builtins_init_path = os.path.join(current_dir, 'builtins', '__init__.py')
            
            # Load the module directly from file path to avoid naming conflicts
            spec = importlib.util.spec_from_file_location("aml_builtins_module", builtins_init_path)
            if spec and spec.loader:
                builtins_module = importlib.util.module_from_spec(spec)
                sys.modules['aml_builtins_module'] = builtins_module
                spec.loader.exec_module(builtins_module)
                
                # Register all builtins
                builtins_module.register_all_builtins(self)
            
        except Exception as e:
            # If builtins module not available, continue with basic functions
            print(f"Warning: Could not load extended builtins: {e}")
            import traceback
            traceback.print_exc()
    
    def eval(self, node: ASTNode, env: Environment = None) -> Any:
        """Evaluate an AST node"""
        if env is None:
            env = self.current_env
        
        # Literals
        if isinstance(node, IntegerLiteral):
            return AMLInteger(node.value)
        
        elif isinstance(node, RealLiteral):
            return AMLReal(node.value)
        
        elif isinstance(node, StringLiteral):
            return AMLString(node.value)
        
        elif isinstance(node, AggregateLiteral):
            elements = [self.eval(elem, env) for elem in node.elements]
            return AMLAggregate(elements)
        
        # Identifier
        elif isinstance(node, Identifier):
            return env.get(node.name)
        
        # Binary operations
        elif isinstance(node, BinaryOp):
            return self.eval_binary_op(node, env)
        
        # Unary operations
        elif isinstance(node, UnaryOp):
            return self.eval_unary_op(node, env)
        
        # Assignment
        elif isinstance(node, Assignment):
            return self.eval_assignment(node, env)
        
        # Index access
        elif isinstance(node, IndexAccess):
            return self.eval_index_access(node, env)
        
        # Function call
        elif isinstance(node, FunctionCall):
            return self.eval_function_call(node, env)
        
        # Control structures
        elif isinstance(node, IfExpression):
            return self.eval_if(node, env)
        
        elif isinstance(node, WhileLoop):
            return self.eval_while(node, env)
        
        elif isinstance(node, ForLoop):
            return self.eval_for(node, env)
        
        elif isinstance(node, RepeatLoop):
            return self.eval_repeat(node, env)
        
        # Subroutine declaration
        elif isinstance(node, SubroutineDecl):
            return self.eval_subroutine_decl(node, env)
        
        # Variable declaration
        elif isinstance(node, VariableDecl):
            return self.eval_variable_decl(node, env)
        
        # Return statement
        elif isinstance(node, ReturnStmt):
            value = NULL_AGGREGATE
            if node.value:
                value = self.eval(node.value, env)
            raise ReturnException(value)
        
        # Branch statement
        elif isinstance(node, BranchStmt):
            raise BranchException(node.label)
        
        # Special operators
        elif isinstance(node, ReferenceOp):
            return AMLReference(node.name, env)
        
        elif isinstance(node, DereferenceOp):
            ref = self.eval(node.operand, env)
            if isinstance(ref, AMLReference):
                return ref.env.get(ref.name)
            return ref
        
        elif isinstance(node, IdentifierOp):
            return AMLIdentifier(node.name)
        
        elif isinstance(node, TypeQueryOp):
            value = self.eval(node.operand, env)
            return AMLString(get_type_name(value))
        
        # Block
        elif isinstance(node, Block):
            result = NULL_AGGREGATE
            for stmt in node.statements:
                result = self.eval(stmt, env)
            return result
        
        # Program
        elif isinstance(node, Program):
            result = NULL_AGGREGATE
            for stmt in node.statements:
                result = self.eval(stmt, env)
            return result
        
        else:
            raise RuntimeError(f"Unknown node type: {type(node)}")
    
    def eval_binary_op(self, node: BinaryOp, env: Environment) -> Any:
        """Evaluate binary operation"""
        left = self.eval(node.left, env)
        right = self.eval(node.right, env)
        op = node.op
        
        # Handle special aggregate operators BEFORE mapping
        # These operators don't map over aggregates element-wise
        if op == '#':
            return self.concatenate(left, right)
        elif op == 'OF':
            return self.replicate(left, right)
        elif op == '|':
            return self.string_concat(left, right)
        
        # Handle aggregate operations (mapping) for other operators
        if isinstance(left, AMLAggregate) or isinstance(right, AMLAggregate):
            return self.eval_aggregate_binary_op(op, left, right)
        
        # Arithmetic operators
        if op == '+':
            return self.add(left, right)
        elif op == '-':
            return self.subtract(left, right)
        elif op == '*':
            return self.multiply(left, right)
        elif op == '/':
            return self.divide(left, right)
        elif op == 'IDIV':
            return self.idiv(left, right)
        
        # Relational operators
        elif op == 'EQ':
            return AMLInteger(TRUE if self.equals(left, right) else FALSE)
        elif op == 'NE':
            return AMLInteger(TRUE if not self.equals(left, right) else FALSE)
        elif op == 'LT':
            return AMLInteger(TRUE if self.compare(left, right) < 0 else FALSE)
        elif op == 'LE':
            return AMLInteger(TRUE if self.compare(left, right) <= 0 else FALSE)
        elif op == 'GT':
            return AMLInteger(TRUE if self.compare(left, right) > 0 else FALSE)
        elif op == 'GE':
            return AMLInteger(TRUE if self.compare(left, right) >= 0 else FALSE)
        elif op == 'VS':
            return AMLInteger(self.compare(left, right))
        
        # Logical operators (bitwise for integers)
        elif op == 'AND':
            return self.bitwise_and(left, right)
        elif op == 'OR':
            return self.bitwise_or(left, right)
        elif op == 'XOR':
            return self.bitwise_xor(left, right)
        elif op == 'ROTL':
            return self.rotate_left(left, right)
        
        else:
            raise RuntimeError(f"Unknown binary operator: {op}")
    
    def eval_aggregate_binary_op(self, op: str, left: Any, right: Any) -> Any:
        """
        Map binary operators over aggregates (per AML spec)
        Rules:
        - scalar op scalar => scalar
        - <u1,...,un> op scalar => <u1 op scalar, ..., un op scalar>
        - scalar op <v1,...,vn> => <scalar op v1, ..., scalar op vn>
        - <u1,...,un> op <v1,...,vn> => <u1 op v1, ..., un op vn>
        """
        if isinstance(left, AMLAggregate) and isinstance(right, AMLAggregate):
            # Both aggregates - element-wise operation
            max_len = max(left.size(), right.size())
            result = []
            for i in range(max_len):
                l_elem = left.elements[i] if i < left.size() else left.elements[-1]
                r_elem = right.elements[i] if i < right.size() else right.elements[-1]
                result.append(self.apply_binary_op(op, l_elem, r_elem))
            return AMLAggregate(result)
        
        elif isinstance(left, AMLAggregate):
            # Left is aggregate, right is scalar
            result = [self.apply_binary_op(op, elem, right) for elem in left.elements]
            return AMLAggregate(result)
        
        elif isinstance(right, AMLAggregate):
            # Right is aggregate, left is scalar
            result = [self.apply_binary_op(op, left, elem) for elem in right.elements]
            return AMLAggregate(result)
        
        return None
    
    def apply_binary_op(self, op: str, left: Any, right: Any) -> Any:
        """Apply binary operator recursively (handles nested aggregates)"""
        if isinstance(left, AMLAggregate) or isinstance(right, AMLAggregate):
            return self.eval_aggregate_binary_op(op, left, right)
        
        # Create temporary binary op node and eval
        from aml_ast import BinaryOp, IntegerLiteral, RealLiteral, StringLiteral
        # Direct operation
        if op == '+':
            return self.add(left, right)
        elif op == '-':
            return self.subtract(left, right)
        elif op == '*':
            return self.multiply(left, right)
        elif op == '/':
            return self.divide(left, right)
        elif op == 'EQ':
            return AMLInteger(TRUE if self.equals(left, right) else FALSE)
        # Add more operators as needed
        else:
            raise RuntimeError(f"Operator {op} not supported in aggregate mapping")
    
    def eval_unary_op(self, node: UnaryOp, env: Environment) -> Any:
        """Evaluate unary operation"""
        operand = self.eval(node.operand, env)
        op = node.op
        
        if isinstance(operand, AMLAggregate):
            # Map over aggregate
            result = [self.apply_unary_op(op, elem) for elem in operand.elements]
            return AMLAggregate(result)
        
        return self.apply_unary_op(op, operand)
    
    def apply_unary_op(self, op: str, operand: Any) -> Any:
        """Apply unary operator"""
        if isinstance(operand, AMLAggregate):
            result = [self.apply_unary_op(op, elem) for elem in operand.elements]
            return AMLAggregate(result)
        
        if op == '-':
            if isinstance(operand, AMLInteger):
                return AMLInteger(-operand.value)
            elif isinstance(operand, AMLReal):
                return AMLReal(-operand.value)
        
        elif op == 'NOT':
            if isinstance(operand, AMLInteger):
                return AMLInteger(~operand.value)
        
        raise RuntimeError(f"Invalid unary operation: {op} on {operand}")
    
    def eval_assignment(self, node: Assignment, env: Environment) -> Any:
        """Evaluate assignment"""
        value = self.eval(node.value, env)
        
        # Simple variable assignment
        if isinstance(node.target, Identifier):
            if env.exists(node.target.name):
                env.set(node.target.name, value)
            else:
                env.define(node.target.name, value)
            return value
        
        # Index assignment
        elif isinstance(node.target, IndexAccess):
            agg = self.eval(node.target.aggregate, env)
            if isinstance(agg, AMLAggregate):
                indices = [self.eval(idx, env) for idx in node.target.indices]
                # Simple single index
                if len(indices) == 1 and isinstance(indices[0], AMLInteger):
                    idx = indices[0].value
                    if 1 <= idx <= agg.size():
                        agg.elements[idx - 1] = value
            return value
        
        # Function call (which is actually index access on aggregate variable)
        elif isinstance(node.target, FunctionCall):
            # Check if it's actually index access
            if env.exists(node.target.name):
                agg = env.get(node.target.name)
                if isinstance(agg, AMLAggregate):
                    # Evaluate indices
                    indices = [self.eval(arg, env) for arg in node.target.arguments]
                    if len(indices) == 1 and isinstance(indices[0], AMLInteger):
                        idx = indices[0].value
                        if 1 <= idx <= agg.size():
                            agg.elements[idx - 1] = value
                        return value
            raise RuntimeError(f"Cannot assign to function call: {node.target.name}")
        
        # Aggregate assignment (parallel assignment)
        elif isinstance(node.target, AggregateLiteral):
            return self.eval_parallel_assignment(node.target, value, env)
        
        raise RuntimeError(f"Invalid assignment target: {node.target}")
    
    def eval_parallel_assignment(self, target: AggregateLiteral, value: Any, env: Environment) -> Any:
        """
        Evaluate parallel assignment: <&A, &B> = <1, 2>
        """
        if isinstance(value, AMLAggregate):
            for i, target_elem in enumerate(target.elements):
                if i < value.size():
                    val = value.elements[i]
                    # Handle reference in target
                    if isinstance(target_elem, ReferenceOp):
                        env.set(target_elem.name, val)
                    elif isinstance(target_elem, Identifier):
                        env.set(target_elem.name, val)
        return value
    
    def eval_index_access(self, node: IndexAccess, env: Environment) -> Any:
        """Evaluate index access"""
        agg = self.eval(node.aggregate, env)
        
        if isinstance(agg, AMLAggregate):
            indices = [self.eval(idx, env) for idx in node.indices]
            
            # Single index
            if len(indices) == 1:
                idx = indices[0]
                if isinstance(idx, AMLInteger):
                    return agg.get(idx.value)
            
            # Multiple indices - not yet implemented
            raise RuntimeError("Multiple indices not yet implemented")
        
        raise RuntimeError(f"Cannot index {type(agg)}")
    
    def eval_function_call(self, node: FunctionCall, env: Environment) -> Any:
        """Evaluate function call"""
        # Evaluate arguments
        args = [self.eval(arg, env) for arg in node.arguments]
        
        # Check if this is actually index access on a variable
        if env.exists(node.name):
            value = env.get(node.name)
            
            # If the value is an aggregate and we have arguments, treat as index access
            if isinstance(value, AMLAggregate) and len(args) > 0:
                # Single index
                if len(args) == 1 and isinstance(args[0], AMLInteger):
                    return value.get(args[0].value)
                # Multiple indices not yet implemented
                raise RuntimeError("Multiple indices not yet implemented")
            
            # If it's a subroutine, call it
            if isinstance(value, AMLSubroutine):
                return self.call_subroutine(value, args)
        
        # Check for built-in function
        builtin = self.get_builtin(node.name)
        if builtin:
            return builtin(*args)
        
        raise RuntimeError(f"Undefined function: {node.name}")
    
    def eval_if(self, node: IfExpression, env: Environment) -> Any:
        """Evaluate IF expression"""
        condition = self.eval(node.condition, env)
        
        if is_true(condition):
            return self.eval(node.then_expr, env)
        elif node.else_expr:
            return self.eval(node.else_expr, env)
        
        return NULL_AGGREGATE
    
    def eval_while(self, node: WhileLoop, env: Environment) -> Any:
        """Evaluate WHILE loop"""
        result = NULL_AGGREGATE
        
        while True:
            condition = self.eval(node.condition, env)
            if not is_true(condition):
                break
            result = self.eval(node.body, env)
        
        return result
    
    def eval_for(self, node: ForLoop, env: Environment) -> Any:
        """Evaluate FOR loop"""
        start_val = self.eval(node.start, env)
        end_val = self.eval(node.end, env)
        
        if not isinstance(start_val, AMLInteger) or not isinstance(end_val, AMLInteger):
            raise RuntimeError("FOR loop bounds must be integers")
        
        result = NULL_AGGREGATE
        for i in range(start_val.value, end_val.value + 1):
            env.define(node.variable, AMLInteger(i))
            result = self.eval(node.body, env)
        
        return result
    
    def eval_repeat(self, node: RepeatLoop, env: Environment) -> Any:
        """Evaluate REPEAT loop"""
        result = NULL_AGGREGATE
        
        while True:
            result = self.eval(node.body, env)
            condition = self.eval(node.condition, env)
            if is_true(condition):
                break
        
        return result
    
    def eval_subroutine_decl(self, node: SubroutineDecl, env: Environment) -> Any:
        """Evaluate subroutine declaration"""
        subroutine = AMLSubroutine(node.name, node.params, node.body, env)
        env.define(node.name, subroutine)
        return NULL_AGGREGATE
    
    def eval_variable_decl(self, node: VariableDecl, env: Environment) -> Any:
        """Evaluate variable declaration"""
        init_value = self.eval(node.init_expr, env)
        env.define(node.name, init_value)
        return NULL_AGGREGATE
    
    def call_subroutine(self, subroutine: AMLSubroutine, args: List[Any]) -> Any:
        """Call a user-defined subroutine"""
        # Create new environment for subroutine
        sub_env = Environment(subroutine.env)
        
        # Bind PARMS
        sub_env.define('PARMS', AMLAggregate(args))
        
        # Bind formal parameters
        for i, param_spec in enumerate(subroutine.params):
            if i < len(args):
                param_type, param_name = param_spec[0], param_spec[1]
                
                if param_type == 'value':
                    sub_env.define(param_name, args[i])
                elif param_type == 'ref':
                    # Reference parameter - bind directly
                    if isinstance(args[i], AMLReference):
                        # Create alias to referenced variable
                        sub_env.bindings[param_name] = args[i]
                    else:
                        sub_env.define(param_name, args[i])
                elif param_type == 'aggregate':
                    # Aggregate destructuring
                    if isinstance(args[i], AMLAggregate):
                        for j, name in enumerate(param_name):
                            if j < args[i].size():
                                sub_env.define(name, args[i].elements[j])
        
        # Execute subroutine body
        result = NULL_AGGREGATE
        try:
            for stmt in subroutine.body:
                result = self.eval(stmt, sub_env)
        except ReturnException as e:
            result = e.value
        
        return result
    
    def get_builtin(self, name: str):
        """Get built-in function"""
        # Check new builtin registry first
        if name.upper() in self.builtins:
            return self.builtins[name.upper()]
        
        # Fall back to basic builtins
        basic_builtins = {
            'PRINT': self.builtin_print,
            'SQRT': self.builtin_sqrt,
            'ABS': self.builtin_abs,
            'AGGSIZE': self.builtin_aggsize,
            'LENGTH': self.builtin_length,
            'STRING': self.builtin_string,
        }
        return basic_builtins.get(name.upper())
    
    # Arithmetic helper methods
    def add(self, left: Any, right: Any) -> Any:
        if isinstance(left, AMLInteger) and isinstance(right, AMLInteger):
            return AMLInteger(left.value + right.value)
        else:
            left_real = coerce_to_real(left)
            right_real = coerce_to_real(right)
            return AMLReal(left_real.value + right_real.value)
    
    def subtract(self, left: Any, right: Any) -> Any:
        if isinstance(left, AMLInteger) and isinstance(right, AMLInteger):
            return AMLInteger(left.value - right.value)
        else:
            left_real = coerce_to_real(left)
            right_real = coerce_to_real(right)
            return AMLReal(left_real.value - right_real.value)
    
    def multiply(self, left: Any, right: Any) -> Any:
        if isinstance(left, AMLInteger) and isinstance(right, AMLInteger):
            return AMLInteger(left.value * right.value)
        else:
            left_real = coerce_to_real(left)
            right_real = coerce_to_real(right)
            return AMLReal(left_real.value * right_real.value)
    
    def divide(self, left: Any, right: Any) -> Any:
        left_real = coerce_to_real(left)
        right_real = coerce_to_real(right)
        if right_real.value == 0:
            raise RuntimeError("Division by zero")
        return AMLReal(left_real.value / right_real.value)
    
    def idiv(self, left: Any, right: Any) -> Any:
        left_int = coerce_to_int(left)
        right_int = coerce_to_int(right)
        if right_int.value == 0:
            raise RuntimeError("Division by zero")
        return AMLInteger(left_int.value // right_int.value)
    
    def equals(self, left: Any, right: Any) -> bool:
        if type(left) != type(right):
            return False
        if isinstance(left, (AMLInteger, AMLReal, AMLString)):
            return left.value == right.value
        elif isinstance(left, AMLAggregate):
            if left.size() != right.size():
                return False
            return all(self.equals(l, r) for l, r in zip(left.elements, right.elements))
        return False
    
    def compare(self, left: Any, right: Any) -> int:
        """Compare values, return -1, 0, or 1"""
        if isinstance(left, (AMLInteger, AMLReal)) and isinstance(right, (AMLInteger, AMLReal)):
            left_val = left.value
            right_val = right.value
            if left_val < right_val:
                return -1
            elif left_val > right_val:
                return 1
            else:
                return 0
        elif isinstance(left, AMLString) and isinstance(right, AMLString):
            if left.value < right.value:
                return -1
            elif left.value > right.value:
                return 1
            else:
                return 0
        return 0
    
    def bitwise_and(self, left: Any, right: Any) -> AMLInteger:
        left_int = coerce_to_int(left)
        right_int = coerce_to_int(right)
        return AMLInteger(left_int.value & right_int.value)
    
    def bitwise_or(self, left: Any, right: Any) -> AMLInteger:
        left_int = coerce_to_int(left)
        right_int = coerce_to_int(right)
        return AMLInteger(left_int.value | right_int.value)
    
    def bitwise_xor(self, left: Any, right: Any) -> AMLInteger:
        left_int = coerce_to_int(left)
        right_int = coerce_to_int(right)
        return AMLInteger(left_int.value ^ right_int.value)
    
    def rotate_left(self, left: Any, right: Any) -> AMLInteger:
        left_int = coerce_to_int(left)
        right_int = coerce_to_int(right)
        # 16-bit rotation
        value = left_int.value & 0xFFFF
        shift = right_int.value % 16
        result = ((value << shift) | (value >> (16 - shift))) & 0xFFFF
        return AMLInteger(result)
    
    def concatenate(self, left: Any, right: Any) -> AMLAggregate:
        """Aggregate concatenation (#)"""
        left_agg = left if isinstance(left, AMLAggregate) else AMLAggregate([left])
        right_agg = right if isinstance(right, AMLAggregate) else AMLAggregate([right])
        return AMLAggregate(left_agg.elements + right_agg.elements)
    
    def replicate(self, left: Any, right: Any) -> AMLAggregate:
        """Replication operator (OF)"""
        if isinstance(left, AMLInteger):
            count = left.value
            return AMLAggregate([right] * count)
        raise RuntimeError("Left operand of OF must be integer")
    
    def string_concat(self, left: Any, right: Any) -> AMLString:
        """String concatenation (|)"""
        if isinstance(left, AMLString) and isinstance(right, AMLString):
            return AMLString(left.value + right.value)
        raise RuntimeError("String concatenation requires string operands")
    
    # Built-in functions
    def builtin_print(self, *args) -> Any:
        """PRINT function"""
        for arg in args:
            print(arg)
        return NULL_AGGREGATE
    
    def builtin_sqrt(self, value: Any) -> Any:
        """SQRT function - maps over aggregates"""
        if isinstance(value, AMLAggregate):
            result = [self.builtin_sqrt(elem) for elem in value.elements]
            return AMLAggregate(result)
        
        real_val = coerce_to_real(value)
        return AMLReal(math.sqrt(real_val.value))
    
    def builtin_abs(self, value: Any) -> Any:
        """ABS function"""
        if isinstance(value, AMLAggregate):
            result = [self.builtin_abs(elem) for elem in value.elements]
            return AMLAggregate(result)
        
        if isinstance(value, AMLInteger):
            return AMLInteger(abs(value.value))
        elif isinstance(value, AMLReal):
            return AMLReal(abs(value.value))
        return value
    
    def builtin_aggsize(self, agg: Any) -> AMLInteger:
        """AGGSIZE function - returns number of elements"""
        if isinstance(agg, AMLAggregate):
            return AMLInteger(agg.size())
        return AMLInteger(1)
    
    def builtin_length(self, string: Any) -> AMLInteger:
        """LENGTH function - returns string length"""
        if isinstance(string, AMLString):
            return AMLInteger(len(string.value))
        return AMLInteger(0)
    
    def builtin_string(self, n: Any) -> AMLString:
        """STRING(n) function - returns string of n blanks"""
        if isinstance(n, AMLInteger):
            return AMLString(' ' * n.value)
        return AMLString('')
    
    def run(self, ast: Program) -> Any:
        """Run the program"""
        return self.eval(ast, self.global_env)
