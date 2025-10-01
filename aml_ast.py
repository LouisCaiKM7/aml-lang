"""
AML AST - Abstract Syntax Tree node definitions
"""
from dataclasses import dataclass
from typing import Any, List, Optional


class ASTNode:
    """Base class for all AST nodes"""
    pass


@dataclass
class IntegerLiteral(ASTNode):
    value: int


@dataclass
class RealLiteral(ASTNode):
    value: float


@dataclass
class StringLiteral(ASTNode):
    value: str


@dataclass
class Identifier(ASTNode):
    name: str


@dataclass
class AggregateLiteral(ASTNode):
    elements: List[ASTNode]


@dataclass
class BinaryOp(ASTNode):
    op: str
    left: ASTNode
    right: ASTNode


@dataclass
class UnaryOp(ASTNode):
    op: str
    operand: ASTNode


@dataclass
class Assignment(ASTNode):
    target: ASTNode
    value: ASTNode


@dataclass
class IndexAccess(ASTNode):
    aggregate: ASTNode
    indices: List[ASTNode]


@dataclass
class FunctionCall(ASTNode):
    name: str
    arguments: List[ASTNode]


@dataclass
class IfExpression(ASTNode):
    condition: ASTNode
    then_expr: ASTNode
    else_expr: Optional[ASTNode] = None


@dataclass
class WhileLoop(ASTNode):
    condition: ASTNode
    body: ASTNode


@dataclass
class ForLoop(ASTNode):
    variable: str
    start: ASTNode
    end: ASTNode
    body: ASTNode


@dataclass
class RepeatLoop(ASTNode):
    body: ASTNode
    condition: ASTNode


@dataclass
class SubroutineDecl(ASTNode):
    name: str
    params: List[Any]  # Can be identifiers or parameter specs
    body: List[ASTNode]


@dataclass
class VariableDecl(ASTNode):
    name: str
    mode: str  # 'NEW' or 'STATIC'
    init_expr: ASTNode


@dataclass
class ReturnStmt(ASTNode):
    value: Optional[ASTNode] = None


@dataclass
class BranchStmt(ASTNode):
    label: str


@dataclass
class LabeledStmt(ASTNode):
    label: str
    statement: ASTNode


@dataclass
class Block(ASTNode):
    statements: List[ASTNode]


@dataclass
class ReferenceOp(ASTNode):
    """& operator - creates reference"""
    name: str


@dataclass
class DereferenceOp(ASTNode):
    """! operator - dereferences"""
    operand: ASTNode


@dataclass
class IdentifierOp(ASTNode):
    """$ operator - creates identifier object"""
    name: str


@dataclass
class TypeQueryOp(ASTNode):
    """? operator - type checking"""
    operand: ASTNode


@dataclass
class Program(ASTNode):
    statements: List[ASTNode]
