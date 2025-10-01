"""
AML Runtime - Environment and scope management
"""
from typing import Dict, Any, Optional
from aml_types import *


class Environment:
    """
    Environment for variable bindings
    Supports lexical scoping with parent environments
    """
    
    def __init__(self, parent: Optional['Environment'] = None):
        self.parent = parent
        self.bindings: Dict[str, Any] = {}
        self.labels: Dict[str, int] = {}  # Label positions
    
    def define(self, name: str, value: Any):
        """Define a new binding in this environment"""
        self.bindings[name] = value
    
    def get(self, name: str) -> Any:
        """Get value of variable"""
        if name in self.bindings:
            return self.bindings[name]
        elif self.parent:
            return self.parent.get(name)
        else:
            raise NameError(f"Undefined variable: {name}")
    
    def set(self, name: str, value: Any):
        """Set value of existing variable"""
        if name in self.bindings:
            self.bindings[name] = value
        elif self.parent:
            self.parent.set(name, value)
        else:
            raise NameError(f"Undefined variable: {name}")
    
    def exists(self, name: str) -> bool:
        """Check if variable exists"""
        if name in self.bindings:
            return True
        elif self.parent:
            return self.parent.exists(name)
        return False
    
    def define_label(self, label: str, position: int):
        """Define a label for branching"""
        self.labels[label] = position
    
    def get_label(self, label: str) -> Optional[int]:
        """Get label position"""
        if label in self.labels:
            return self.labels[label]
        elif self.parent:
            return self.parent.get_label(label)
        return None


class ReturnException(Exception):
    """Exception used to implement RETURN"""
    def __init__(self, value):
        self.value = value


class BranchException(Exception):
    """Exception used to implement BRANCH"""
    def __init__(self, label: str):
        self.label = label


class QuitException(Exception):
    """Exception used to implement QUIT"""
    def __init__(self, level: int = 1):
        self.level = level
