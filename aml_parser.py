"""
AML Parser - Builds Abstract Syntax Tree from tokens
Implements expression-oriented parsing with proper precedence
"""
from typing import List, Optional
from aml_lexer import Token, TokenType
from aml_ast import *


class Parser:
    """
    AML Parser - Recursive descent parser with operator precedence
    """
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
    
    def error(self, msg: str):
        token = self.current()
        raise SyntaxError(f"Parse error at {token.line}:{token.column}: {msg}")
    
    def current(self) -> Token:
        """Get current token"""
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]  # EOF
    
    def peek(self, offset: int = 0) -> Token:
        """Look ahead at token"""
        pos = self.pos + offset
        if pos < len(self.tokens):
            return self.tokens[pos]
        return self.tokens[-1]  # EOF
    
    def advance(self) -> Token:
        """Consume and return current token"""
        token = self.current()
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return token
    
    def expect(self, token_type: TokenType) -> Token:
        """Expect specific token type"""
        token = self.current()
        if token.type != token_type:
            self.error(f"Expected {token_type.name}, got {token.type.name}")
        return self.advance()
    
    def match(self, *token_types: TokenType) -> bool:
        """Check if current token matches any of the types"""
        return self.current().type in token_types
    
    def parse(self) -> Program:
        """Parse entire program"""
        statements = []
        while not self.match(TokenType.EOF):
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)
        return Program(statements)
    
    def parse_statement(self) -> Optional[ASTNode]:
        """Parse a single statement"""
        # Subroutine declaration
        if self.peek().type == TokenType.IDENTIFIER and self.peek(1).type == TokenType.COLON:
            stmt = self.parse_declaration()
            # Optional semicolon after declaration
            if self.match(TokenType.SEMICOLON):
                self.advance()
            return stmt
        
        # Control structures (parse as expressions but handle trailing semicolon)
        if self.match(TokenType.IF):
            stmt = self.parse_if()
            if self.match(TokenType.SEMICOLON):
                self.advance()
            return stmt
        if self.match(TokenType.WHILE):
            stmt = self.parse_while()
            if self.match(TokenType.SEMICOLON):
                self.advance()
            return stmt
        if self.match(TokenType.FOR):
            stmt = self.parse_for()
            if self.match(TokenType.SEMICOLON):
                self.advance()
            return stmt
        if self.match(TokenType.REPEAT):
            stmt = self.parse_repeat()
            if self.match(TokenType.SEMICOLON):
                self.advance()
            return stmt
        if self.match(TokenType.RETURN):
            stmt = self.parse_return()
            if self.match(TokenType.SEMICOLON):
                self.advance()
            return stmt
        if self.match(TokenType.BRANCH):
            stmt = self.parse_branch()
            if self.match(TokenType.SEMICOLON):
                self.advance()
            return stmt
        
        # Expression statement
        expr = self.parse_expression()
        
        # Optional semicolon
        if self.match(TokenType.SEMICOLON):
            self.advance()
        
        return expr
    
    def parse_declaration(self) -> ASTNode:
        """Parse variable or subroutine declaration"""
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.COLON)
        
        # Subroutine declaration
        if self.match(TokenType.SUBR):
            return self.parse_subroutine(name)
        
        # Variable declaration
        if self.match(TokenType.NEW, TokenType.STATIC):
            mode = self.advance().value
            init_expr = self.parse_expression()
            if self.match(TokenType.SEMICOLON):
                self.advance()
            return VariableDecl(name, mode, init_expr)
        
        # Just assignment with colon syntax
        self.error(f"Expected SUBR, NEW, or STATIC after ':'")
    
    def parse_subroutine(self, name: str) -> SubroutineDecl:
        """Parse subroutine declaration"""
        self.expect(TokenType.SUBR)
        
        # Parse parameters
        params = []
        if self.match(TokenType.LPAREN):
            self.advance()
            if not self.match(TokenType.RPAREN):
                params = self.parse_parameters()
            self.expect(TokenType.RPAREN)
        
        self.expect(TokenType.SEMICOLON)
        
        # Parse body
        body = []
        while not self.match(TokenType.END, TokenType.EOF):
            stmt = self.parse_statement()
            if stmt:
                body.append(stmt)
        
        self.expect(TokenType.END)
        if self.match(TokenType.SEMICOLON):
            self.advance()
        
        return SubroutineDecl(name, params, body)
    
    def parse_parameters(self) -> List:
        """Parse parameter list"""
        params = []
        
        while True:
            # Reference parameter (!param)
            if self.match(TokenType.EXCLAIM):
                self.advance()
                name = self.expect(TokenType.IDENTIFIER).value
                params.append(('ref', name))
            
            # Aggregate parameter <a, b, c>
            elif self.match(TokenType.LANGLE):
                agg_params = self.parse_aggregate_parameter()
                params.append(('aggregate', agg_params))
            
            # Regular parameter
            elif self.match(TokenType.IDENTIFIER):
                name = self.advance().value
                params.append(('value', name))
            
            else:
                self.error("Expected parameter")
            
            if not self.match(TokenType.COMMA):
                break
            self.advance()
        
        return params
    
    def parse_aggregate_parameter(self) -> List:
        """Parse aggregate parameter <a, b, c>"""
        self.expect(TokenType.LANGLE)
        params = []
        
        while not self.match(TokenType.RANGLE):
            if self.match(TokenType.IDENTIFIER):
                params.append(self.advance().value)
            else:
                self.error("Expected identifier in aggregate parameter")
            
            if not self.match(TokenType.RANGLE):
                self.expect(TokenType.COMMA)
        
        self.expect(TokenType.RANGLE)
        return params
    
    def parse_if(self) -> IfExpression:
        """Parse IF expression"""
        self.expect(TokenType.IF)
        condition = self.parse_expression()
        self.expect(TokenType.THEN)
        then_expr = self.parse_expression()
        
        else_expr = None
        if self.match(TokenType.ELSE):
            self.advance()
            else_expr = self.parse_expression()
        
        return IfExpression(condition, then_expr, else_expr)
    
    def parse_while(self) -> WhileLoop:
        """Parse WHILE loop"""
        self.expect(TokenType.WHILE)
        condition = self.parse_expression()
        self.expect(TokenType.DO)
        body = self.parse_expression()
        return WhileLoop(condition, body)
    
    def parse_for(self) -> ForLoop:
        """Parse FOR loop"""
        self.expect(TokenType.FOR)
        var = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.ASSIGN)
        start = self.parse_expression()
        self.expect(TokenType.TO)
        end = self.parse_expression()
        self.expect(TokenType.DO)
        body = self.parse_expression()
        return ForLoop(var, start, end, body)
    
    def parse_repeat(self) -> RepeatLoop:
        """Parse REPEAT loop"""
        self.expect(TokenType.REPEAT)
        body = self.parse_expression()
        self.expect(TokenType.UNTIL)
        condition = self.parse_expression()
        return RepeatLoop(body, condition)
    
    def parse_return(self) -> ReturnStmt:
        """Parse RETURN statement"""
        self.expect(TokenType.RETURN)
        
        value = None
        if self.match(TokenType.LPAREN):
            self.advance()
            if not self.match(TokenType.RPAREN):
                value = self.parse_expression()
            self.expect(TokenType.RPAREN)
        
        return ReturnStmt(value)
    
    def parse_branch(self) -> BranchStmt:
        """Parse BRANCH statement"""
        self.expect(TokenType.BRANCH)
        self.expect(TokenType.LPAREN)
        label = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.RPAREN)
        return BranchStmt(label)
    
    def parse_expression(self) -> ASTNode:
        """Parse expression (top level)"""
        return self.parse_assignment()
    
    def parse_assignment(self) -> ASTNode:
        """Parse assignment (lowest precedence)"""
        expr = self.parse_logical_or()
        
        if self.match(TokenType.ASSIGN):
            self.advance()
            value = self.parse_assignment()  # Right associative
            return Assignment(expr, value)
        
        return expr
    
    def parse_logical_or(self) -> ASTNode:
        """Parse OR expressions"""
        left = self.parse_logical_and()
        
        while self.match(TokenType.OR):
            op = self.advance().value
            right = self.parse_logical_and()
            left = BinaryOp(op, left, right)
        
        return left
    
    def parse_logical_and(self) -> ASTNode:
        """Parse AND expressions"""
        left = self.parse_relational()
        
        while self.match(TokenType.AND):
            op = self.advance().value
            right = self.parse_relational()
            left = BinaryOp(op, left, right)
        
        return left
    
    def parse_relational(self) -> ASTNode:
        """Parse relational operators"""
        left = self.parse_additive()
        
        while self.match(TokenType.EQ, TokenType.NE, TokenType.LT, 
                         TokenType.LE, TokenType.GT, TokenType.GE, TokenType.VS):
            op = self.advance().value
            right = self.parse_additive()
            left = BinaryOp(op, left, right)
        
        return left
    
    def parse_additive(self) -> ASTNode:
        """Parse addition and subtraction"""
        left = self.parse_multiplicative()
        
        while self.match(TokenType.PLUS, TokenType.MINUS, TokenType.HASH, TokenType.PIPE):
            op = self.advance()
            op_str = '+' if op.type == TokenType.PLUS else \
                    '-' if op.type == TokenType.MINUS else \
                    '#' if op.type == TokenType.HASH else '|'
            right = self.parse_multiplicative()
            left = BinaryOp(op_str, left, right)
        
        return left
    
    def parse_multiplicative(self) -> ASTNode:
        """Parse multiplication and division"""
        left = self.parse_unary()
        
        while self.match(TokenType.STAR, TokenType.SLASH, TokenType.IDIV, TokenType.OF):
            op = self.advance()
            op_str = '*' if op.type == TokenType.STAR else \
                    '/' if op.type == TokenType.SLASH else \
                    'IDIV' if op.type == TokenType.IDIV else 'OF'
            right = self.parse_unary()
            left = BinaryOp(op_str, left, right)
        
        return left
    
    def parse_unary(self) -> ASTNode:
        """Parse unary operators"""
        if self.match(TokenType.MINUS, TokenType.NOT):
            op = self.advance().value
            operand = self.parse_unary()
            return UnaryOp(op if op == 'NOT' else '-', operand)
        
        # Reference operator &
        if self.match(TokenType.AMPERSAND):
            self.advance()
            name = self.expect(TokenType.IDENTIFIER).value
            return ReferenceOp(name)
        
        # Dereference operator !
        if self.match(TokenType.EXCLAIM):
            self.advance()
            operand = self.parse_postfix()
            return DereferenceOp(operand)
        
        # Identifier operator $
        if self.match(TokenType.DOLLAR):
            self.advance()
            name = self.expect(TokenType.IDENTIFIER).value
            return IdentifierOp(name)
        
        # Type query operator ?
        if self.match(TokenType.QUESTION):
            self.advance()
            operand = self.parse_postfix()
            return TypeQueryOp(operand)
        
        return self.parse_postfix()
    
    def parse_postfix(self) -> ASTNode:
        """Parse postfix operations (function calls, indexing)"""
        expr = self.parse_primary()
        
        while True:
            # Function call or indexing
            if self.match(TokenType.LPAREN):
                self.advance()
                args = []
                if not self.match(TokenType.RPAREN):
                    args = self.parse_argument_list()
                self.expect(TokenType.RPAREN)
                
                # If expr is an identifier, it's a function call
                if isinstance(expr, Identifier):
                    expr = FunctionCall(expr.name, args)
                else:
                    # Index access
                    expr = IndexAccess(expr, args)
            
            else:
                break
        
        return expr
    
    def parse_argument_list(self) -> List[ASTNode]:
        """Parse function arguments"""
        args = []
        while True:
            args.append(self.parse_expression())
            if not self.match(TokenType.COMMA):
                break
            self.advance()
        return args
    
    def parse_primary(self) -> ASTNode:
        """Parse primary expressions"""
        # Control structures as expressions
        if self.match(TokenType.IF):
            return self.parse_if()
        
        if self.match(TokenType.WHILE):
            return self.parse_while()
        
        if self.match(TokenType.FOR):
            return self.parse_for()
        
        if self.match(TokenType.REPEAT):
            return self.parse_repeat()
        
        # RETURN and BRANCH can appear in expressions
        if self.match(TokenType.RETURN):
            return self.parse_return()
        
        if self.match(TokenType.BRANCH):
            return self.parse_branch()
        
        # Integer literal
        if self.match(TokenType.INTEGER):
            value = self.advance().value
            return IntegerLiteral(value)
        
        # Real literal
        if self.match(TokenType.REAL):
            value = self.advance().value
            return RealLiteral(value)
        
        # String literal
        if self.match(TokenType.STRING):
            value = self.advance().value
            return StringLiteral(value)
        
        # Boolean constants
        if self.match(TokenType.TRUE):
            self.advance()
            return IntegerLiteral(-1)
        
        if self.match(TokenType.FALSE):
            self.advance()
            return IntegerLiteral(0)
        
        # Type prototypes
        if self.match(TokenType.INT):
            self.advance()
            return IntegerLiteral(0)
        
        if self.match(TokenType.REAL_KW):
            self.advance()
            return RealLiteral(0.0)
        
        if self.match(TokenType.STRING_KW):
            self.advance()
            # STRING(n) - expect call syntax
            if self.match(TokenType.LPAREN):
                self.advance()
                n = self.parse_expression()
                self.expect(TokenType.RPAREN)
                return FunctionCall('STRING', [n])
            return StringLiteral('')
        
        # Aggregate literal <...>
        if self.match(TokenType.LANGLE):
            return self.parse_aggregate()
        
        # Parenthesized expression or block
        if self.match(TokenType.LPAREN):
            self.advance()
            
            # Check if this is a block (multiple statements)
            # Can contain declarations (name: NEW/STATIC expr) or expressions
            statements = []
            
            # Parse first statement (could be declaration or expression)
            if self.peek().type == TokenType.IDENTIFIER and self.peek(1).type == TokenType.COLON:
                # Variable declaration
                name = self.advance().value
                self.advance()  # consume :
                if self.match(TokenType.NEW, TokenType.STATIC):
                    mode = self.advance().value
                    init_expr = self.parse_expression()
                    statements.append(VariableDecl(name, mode, init_expr))
                else:
                    self.error("Expected NEW or STATIC after :")
            else:
                statements.append(self.parse_expression())
            
            # If we see semicolons, parse as block
            while self.match(TokenType.SEMICOLON):
                self.advance()
                # Allow trailing semicolon before )
                if self.match(TokenType.RPAREN):
                    break
                
                # Parse next statement (could be declaration or expression)
                if self.peek().type == TokenType.IDENTIFIER and self.peek(1).type == TokenType.COLON:
                    # Variable declaration
                    name = self.advance().value
                    self.advance()  # consume :
                    if self.match(TokenType.NEW, TokenType.STATIC):
                        mode = self.advance().value
                        init_expr = self.parse_expression()
                        statements.append(VariableDecl(name, mode, init_expr))
                    else:
                        self.error("Expected NEW or STATIC after :")
                else:
                    statements.append(self.parse_expression())
            
            self.expect(TokenType.RPAREN)
            
            # Return block if multiple statements, otherwise single expression
            if len(statements) == 1:
                return statements[0]
            else:
                return Block(statements)
        
        # Identifier
        if self.match(TokenType.IDENTIFIER):
            name = self.advance().value
            return Identifier(name)
        
        self.error(f"Unexpected token: {self.current().type.name}")
    
    def parse_aggregate(self) -> AggregateLiteral:
        """Parse aggregate literal <e1, e2, ...>"""
        self.expect(TokenType.LANGLE)
        
        elements = []
        while not self.match(TokenType.RANGLE):
            elements.append(self.parse_expression())
            if not self.match(TokenType.RANGLE):
                self.expect(TokenType.COMMA)
        
        self.expect(TokenType.RANGLE)
        return AggregateLiteral(elements)


def parse(tokens: List[Token]) -> Program:
    """Convenience function to parse tokens"""
    parser = Parser(tokens)
    return parser.parse()
