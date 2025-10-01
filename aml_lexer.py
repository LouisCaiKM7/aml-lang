"""
AML Lexer - Tokenizes AML source code
"""
import re
from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Optional


class TokenType(Enum):
    # Literals
    INTEGER = auto()
    REAL = auto()
    STRING = auto()
    
    # Identifiers
    IDENTIFIER = auto()
    
    # Keywords - Control Flow
    SUBR = auto()
    END = auto()
    NEW = auto()
    STATIC = auto()
    RETURN = auto()
    BRANCH = auto()
    IF = auto()
    THEN = auto()
    ELSE = auto()
    WHILE = auto()
    DO = auto()
    FOR = auto()
    TO = auto()
    REPEAT = auto()
    UNTIL = auto()
    QUIT = auto()
    CLEANUP = auto()
    ERRTRAP = auto()
    APPLY = auto()
    MAP = auto()
    
    # Type Keywords
    INT = auto()
    REAL_KW = auto()
    STRING_KW = auto()
    
    # Boolean Constants
    TRUE = auto()
    FALSE = auto()
    
    # Arithmetic Operators
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    IDIV = auto()
    
    # Assignment & Coercion
    ASSIGN = auto()
    IS = auto()
    
    # Relational Operators
    EQ = auto()
    NE = auto()
    LT = auto()
    LE = auto()
    GT = auto()
    GE = auto()
    VS = auto()
    
    # Logical Operators
    AND = auto()
    OR = auto()
    NOT = auto()
    XOR = auto()
    ROTL = auto()
    
    # Aggregate Operators
    HASH = auto()
    OF = auto()
    PIPE = auto()
    
    # Special Operators
    AMPERSAND = auto()
    DOLLAR = auto()
    EXCLAIM = auto()
    QUESTION = auto()
    
    # Delimiters
    LPAREN = auto()
    RPAREN = auto()
    LANGLE = auto()
    RANGLE = auto()
    COMMA = auto()
    SEMICOLON = auto()
    COLON = auto()
    
    # Special
    EOF = auto()
    NEWLINE = auto()


@dataclass
class Token:
    type: TokenType
    value: any
    line: int
    column: int
    
    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, {self.line}:{self.column})"


class Lexer:
    """AML Lexer - converts source code into tokens"""
    
    KEYWORDS = {
        'SUBR': TokenType.SUBR,
        'END': TokenType.END,
        'NEW': TokenType.NEW,
        'STATIC': TokenType.STATIC,
        'RETURN': TokenType.RETURN,
        'BRANCH': TokenType.BRANCH,
        'IF': TokenType.IF,
        'THEN': TokenType.THEN,
        'ELSE': TokenType.ELSE,
        'WHILE': TokenType.WHILE,
        'DO': TokenType.DO,
        'FOR': TokenType.FOR,
        'TO': TokenType.TO,
        'REPEAT': TokenType.REPEAT,
        'UNTIL': TokenType.UNTIL,
        'QUIT': TokenType.QUIT,
        'CLEANUP': TokenType.CLEANUP,
        'ERRTRAP': TokenType.ERRTRAP,
        'APPLY': TokenType.APPLY,
        'MAP': TokenType.MAP,
        'INT': TokenType.INT,
        'REAL': TokenType.REAL_KW,
        'STRING': TokenType.STRING_KW,
        'TRUE': TokenType.TRUE,
        'FALSE': TokenType.FALSE,
        'IDIV': TokenType.IDIV,
        'IS': TokenType.IS,
        'EQ': TokenType.EQ,
        'NE': TokenType.NE,
        'LT': TokenType.LT,
        'LE': TokenType.LE,
        'GT': TokenType.GT,
        'GE': TokenType.GE,
        'VS': TokenType.VS,
        'AND': TokenType.AND,
        'OR': TokenType.OR,
        'NOT': TokenType.NOT,
        'XOR': TokenType.XOR,
        'ROTL': TokenType.ROTL,
        'OF': TokenType.OF,
    }
    
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []
    
    def error(self, msg: str):
        raise SyntaxError(f"Lexer error at {self.line}:{self.column}: {msg}")
    
    def peek(self, offset: int = 0) -> Optional[str]:
        """Look ahead at character"""
        pos = self.pos + offset
        if pos < len(self.source):
            return self.source[pos]
        return None
    
    def advance(self) -> Optional[str]:
        """Consume and return current character"""
        if self.pos >= len(self.source):
            return None
        char = self.source[self.pos]
        self.pos += 1
        if char == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char
    
    def skip_whitespace(self):
        """Skip whitespace except newlines"""
        while self.peek() and self.peek() in ' \t\r':
            self.advance()
    
    def skip_comment(self):
        """Skip -- comments"""
        if self.peek() == '-' and self.peek(1) == '-':
            while self.peek() and self.peek() != '\n':
                self.advance()
    
    def read_number(self) -> Token:
        """Read integer or real number"""
        start_line = self.line
        start_col = self.column
        num_str = ''
        is_real = False
        
        while self.peek() and (self.peek().isdigit() or self.peek() == '.'):
            if self.peek() == '.':
                if is_real:
                    break  # Second dot, stop
                is_real = True
            num_str += self.advance()
        
        # Check for scientific notation
        if self.peek() and self.peek() in 'eE':
            is_real = True
            num_str += self.advance()
            if self.peek() and self.peek() in '+-':
                num_str += self.advance()
            while self.peek() and self.peek().isdigit():
                num_str += self.advance()
        
        if is_real:
            return Token(TokenType.REAL, float(num_str), start_line, start_col)
        else:
            return Token(TokenType.INTEGER, int(num_str), start_line, start_col)
    
    def read_string(self) -> Token:
        """Read string literal enclosed in single quotes"""
        start_line = self.line
        start_col = self.column
        self.advance()  # Skip opening quote
        
        string_val = ''
        while self.peek() and self.peek() != "'":
            char = self.advance()
            if char == '\\' and self.peek():
                # Handle escape sequences
                next_char = self.advance()
                escape_map = {
                    'n': '\n',
                    't': '\t',
                    'r': '\r',
                    '\\': '\\',
                    "'": "'",
                }
                string_val += escape_map.get(next_char, next_char)
            else:
                string_val += char
        
        if not self.peek():
            self.error("Unterminated string")
        
        self.advance()  # Skip closing quote
        return Token(TokenType.STRING, string_val, start_line, start_col)
    
    def read_identifier(self) -> Token:
        """Read identifier or keyword"""
        start_line = self.line
        start_col = self.column
        ident = ''
        
        while self.peek() and (self.peek().isalnum() or self.peek() in '_'):
            ident += self.advance()
        
        # Check if it's a keyword
        token_type = self.KEYWORDS.get(ident.upper(), TokenType.IDENTIFIER)
        
        # Keep original case for identifiers, uppercase for keywords
        value = ident if token_type == TokenType.IDENTIFIER else ident.upper()
        
        return Token(token_type, value, start_line, start_col)
    
    def tokenize(self) -> List[Token]:
        """Convert source code into tokens"""
        while self.pos < len(self.source):
            self.skip_whitespace()
            self.skip_comment()
            
            if self.pos >= len(self.source):
                break
            
            char = self.peek()
            start_line = self.line
            start_col = self.column
            
            # Newline
            if char == '\n':
                self.advance()
                continue  # Skip newlines for now
            
            # Numbers
            elif char.isdigit():
                self.tokens.append(self.read_number())
            
            # Strings
            elif char == "'":
                self.tokens.append(self.read_string())
            
            # Identifiers and keywords
            elif char.isalpha() or char == '_':
                self.tokens.append(self.read_identifier())
            
            # Operators and delimiters
            elif char == '+':
                self.advance()
                self.tokens.append(Token(TokenType.PLUS, '+', start_line, start_col))
            
            elif char == '-':
                self.advance()
                # Check for comment
                if self.peek() == '-':
                    self.skip_comment()
                    continue
                self.tokens.append(Token(TokenType.MINUS, '-', start_line, start_col))
            
            elif char == '*':
                self.advance()
                self.tokens.append(Token(TokenType.STAR, '*', start_line, start_col))
            
            elif char == '/':
                self.advance()
                self.tokens.append(Token(TokenType.SLASH, '/', start_line, start_col))
            
            elif char == '=':
                self.advance()
                self.tokens.append(Token(TokenType.ASSIGN, '=', start_line, start_col))
            
            elif char == '<':
                self.advance()
                self.tokens.append(Token(TokenType.LANGLE, '<', start_line, start_col))
            
            elif char == '>':
                self.advance()
                self.tokens.append(Token(TokenType.RANGLE, '>', start_line, start_col))
            
            elif char == '(':
                self.advance()
                self.tokens.append(Token(TokenType.LPAREN, '(', start_line, start_col))
            
            elif char == ')':
                self.advance()
                self.tokens.append(Token(TokenType.RPAREN, ')', start_line, start_col))
            
            elif char == ',':
                self.advance()
                self.tokens.append(Token(TokenType.COMMA, ',', start_line, start_col))
            
            elif char == ';':
                self.advance()
                self.tokens.append(Token(TokenType.SEMICOLON, ';', start_line, start_col))
            
            elif char == ':':
                self.advance()
                self.tokens.append(Token(TokenType.COLON, ':', start_line, start_col))
            
            elif char == '#':
                self.advance()
                self.tokens.append(Token(TokenType.HASH, '#', start_line, start_col))
            
            elif char == '|':
                self.advance()
                self.tokens.append(Token(TokenType.PIPE, '|', start_line, start_col))
            
            elif char == '&':
                self.advance()
                self.tokens.append(Token(TokenType.AMPERSAND, '&', start_line, start_col))
            
            elif char == '$':
                self.advance()
                self.tokens.append(Token(TokenType.DOLLAR, '$', start_line, start_col))
            
            elif char == '!':
                self.advance()
                self.tokens.append(Token(TokenType.EXCLAIM, '!', start_line, start_col))
            
            elif char == '?':
                self.advance()
                self.tokens.append(Token(TokenType.QUESTION, '?', start_line, start_col))
            
            else:
                self.error(f"Unexpected character: {char}")
        
        # Add EOF token
        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return self.tokens


def tokenize(source: str) -> List[Token]:
    """Convenience function to tokenize source code"""
    lexer = Lexer(source)
    return lexer.tokenize()
