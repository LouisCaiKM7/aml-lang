"""
Linear Algebra Functions for AML
Matrix operations, vector operations, transformations
"""
import math
from aml_types import *


def register_linalg_functions(interpreter):
    """Register linear algebra functions"""
    
    def builtin_dotproduct(v1, v2):
        """Dot product of two vectors"""
        if not isinstance(v1, AMLAggregate) or not isinstance(v2, AMLAggregate):
            raise RuntimeError("DOTPRODUCT requires two aggregates")
        
        if v1.size() != v2.size():
            raise RuntimeError("DOTPRODUCT: vectors must have same size")
        
        result = 0.0
        for i in range(v1.size()):
            a = from_aml_value(v1.elements[i])
            b = from_aml_value(v2.elements[i])
            result += a * b
        
        return AMLReal(result)
    
    def builtin_crossproduct(v1, v2):
        """Cross product of two 3D vectors"""
        if not isinstance(v1, AMLAggregate) or not isinstance(v2, AMLAggregate):
            raise RuntimeError("CROSSPRODUCT requires two aggregates")
        
        if v1.size() != 3 or v2.size() != 3:
            raise RuntimeError("CROSSPRODUCT requires 3D vectors")
        
        a = [from_aml_value(v1.elements[i]) for i in range(3)]
        b = [from_aml_value(v2.elements[i]) for i in range(3)]
        
        result = [
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0]
        ]
        
        return AMLAggregate([AMLReal(x) for x in result])
    
    def builtin_magnitude(vec):
        """Magnitude/length of a vector"""
        if not isinstance(vec, AMLAggregate):
            raise RuntimeError("MAGNITUDE requires aggregate")
        
        sum_sq = 0.0
        for elem in vec.elements:
            val = from_aml_value(elem)
            sum_sq += val * val
        
        return AMLReal(math.sqrt(sum_sq))
    
    def builtin_normalize(vec):
        """Normalize a vector to unit length"""
        if not isinstance(vec, AMLAggregate):
            raise RuntimeError("NORMALIZE requires aggregate")
        
        mag = from_aml_value(builtin_magnitude(vec))
        if mag == 0:
            raise RuntimeError("Cannot normalize zero vector")
        
        result = []
        for elem in vec.elements:
            val = from_aml_value(elem)
            result.append(AMLReal(val / mag))
        
        return AMLAggregate(result)
    
    def builtin_distance(v1, v2):
        """Euclidean distance between two vectors"""
        if not isinstance(v1, AMLAggregate) or not isinstance(v2, AMLAggregate):
            raise RuntimeError("DISTANCE requires two aggregates")
        
        if v1.size() != v2.size():
            raise RuntimeError("DISTANCE: vectors must have same size")
        
        sum_sq = 0.0
        for i in range(v1.size()):
            a = from_aml_value(v1.elements[i])
            b = from_aml_value(v2.elements[i])
            diff = a - b
            sum_sq += diff * diff
        
        return AMLReal(math.sqrt(sum_sq))
    
    def builtin_transpose(matrix):
        """Transpose a matrix"""
        if not isinstance(matrix, AMLAggregate):
            raise RuntimeError("TRANSPOSE requires aggregate")
        
        if matrix.is_empty():
            return AMLAggregate([])
        
        # Get dimensions
        rows = matrix.size()
        if not isinstance(matrix.elements[0], AMLAggregate):
            raise RuntimeError("TRANSPOSE requires matrix (aggregate of aggregates)")
        
        cols = matrix.elements[0].size()
        
        # Build transpose
        result = []
        for j in range(cols):
            row = []
            for i in range(rows):
                if not isinstance(matrix.elements[i], AMLAggregate):
                    raise RuntimeError("TRANSPOSE: inconsistent matrix structure")
                if matrix.elements[i].size() <= j:
                    raise RuntimeError("TRANSPOSE: inconsistent matrix structure")
                row.append(matrix.elements[i].elements[j])
            result.append(AMLAggregate(row))
        
        return AMLAggregate(result)
    
    def builtin_matmul(m1, m2):
        """Matrix multiplication"""
        if not isinstance(m1, AMLAggregate) or not isinstance(m2, AMLAggregate):
            raise RuntimeError("MATMUL requires two aggregates")
        
        # Check if m2 is a vector or matrix
        if isinstance(m2.elements[0], AMLAggregate):
            # Matrix * Matrix
            rows1 = m1.size()
            cols1 = m1.elements[0].size()
            rows2 = m2.size()
            cols2 = m2.elements[0].size()
            
            if cols1 != rows2:
                raise RuntimeError(f"MATMUL: incompatible dimensions {cols1} != {rows2}")
            
            result = []
            for i in range(rows1):
                row = []
                for j in range(cols2):
                    sum_val = 0.0
                    for k in range(cols1):
                        a = from_aml_value(m1.elements[i].elements[k])
                        b = from_aml_value(m2.elements[k].elements[j])
                        sum_val += a * b
                    row.append(AMLReal(sum_val))
                result.append(AMLAggregate(row))
            
            return AMLAggregate(result)
        else:
            # Matrix * Vector
            rows = m1.size()
            cols = m1.elements[0].size()
            
            if cols != m2.size():
                raise RuntimeError("MATMUL: incompatible dimensions")
            
            result = []
            for i in range(rows):
                sum_val = 0.0
                for j in range(cols):
                    a = from_aml_value(m1.elements[i].elements[j])
                    b = from_aml_value(m2.elements[j])
                    sum_val += a * b
                result.append(AMLReal(sum_val))
            
            return AMLAggregate(result)
    
    def builtin_identity(n):
        """Create n x n identity matrix"""
        if not isinstance(n, AMLInteger):
            raise RuntimeError("IDENTITY requires integer")
        
        size = n.value
        result = []
        for i in range(size):
            row = []
            for j in range(size):
                row.append(AMLReal(1.0 if i == j else 0.0))
            result.append(AMLAggregate(row))
        
        return AMLAggregate(result)
    
    def builtin_zeros(rows, cols=None):
        """Create matrix of zeros"""
        if not isinstance(rows, AMLInteger):
            raise RuntimeError("ZEROS requires integer")
        
        rows_val = rows.value
        cols_val = rows_val if cols is None else coerce_to_int(cols).value
        
        result = []
        for i in range(rows_val):
            row = [AMLReal(0.0) for j in range(cols_val)]
            result.append(AMLAggregate(row))
        
        return AMLAggregate(result)
    
    def builtin_ones(rows, cols=None):
        """Create matrix of ones"""
        if not isinstance(rows, AMLInteger):
            raise RuntimeError("ONES requires integer")
        
        rows_val = rows.value
        cols_val = rows_val if cols is None else coerce_to_int(cols).value
        
        result = []
        for i in range(rows_val):
            row = [AMLReal(1.0) for j in range(cols_val)]
            result.append(AMLAggregate(row))
        
        return AMLAggregate(result)
    
    def builtin_diagonal(vec):
        """Create diagonal matrix from vector"""
        if not isinstance(vec, AMLAggregate):
            raise RuntimeError("DIAGONAL requires aggregate")
        
        n = vec.size()
        result = []
        for i in range(n):
            row = []
            for j in range(n):
                if i == j:
                    row.append(vec.elements[i])
                else:
                    row.append(AMLReal(0.0))
            result.append(AMLAggregate(row))
        
        return AMLAggregate(result)
    
    def builtin_trace(matrix):
        """Trace of a matrix (sum of diagonal)"""
        if not isinstance(matrix, AMLAggregate):
            raise RuntimeError("TRACE requires matrix")
        
        trace = 0.0
        n = min(matrix.size(), matrix.elements[0].size() if isinstance(matrix.elements[0], AMLAggregate) else 0)
        
        for i in range(n):
            if isinstance(matrix.elements[i], AMLAggregate) and i < matrix.elements[i].size():
                trace += from_aml_value(matrix.elements[i].elements[i])
        
        return AMLReal(trace)
    
    def builtin_determinant(matrix):
        """Determinant of a matrix (2x2 and 3x3 only for now)"""
        if not isinstance(matrix, AMLAggregate):
            raise RuntimeError("DETERMINANT requires matrix")
        
        n = matrix.size()
        if n == 2:
            # 2x2 determinant
            a = from_aml_value(matrix.elements[0].elements[0])
            b = from_aml_value(matrix.elements[0].elements[1])
            c = from_aml_value(matrix.elements[1].elements[0])
            d = from_aml_value(matrix.elements[1].elements[1])
            return AMLReal(a * d - b * c)
        
        elif n == 3:
            # 3x3 determinant
            m = [[from_aml_value(matrix.elements[i].elements[j]) for j in range(3)] for i in range(3)]
            det = (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) -
                   m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) +
                   m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
            return AMLReal(det)
        
        else:
            raise RuntimeError("DETERMINANT only supports 2x2 and 3x3 matrices")
    
    def builtin_inverse(matrix):
        """Inverse of a matrix (2x2 and 3x3 only)"""
        if not isinstance(matrix, AMLAggregate):
            raise RuntimeError("INVERSE requires matrix")
        
        n = matrix.size()
        det = from_aml_value(builtin_determinant(matrix))
        
        if abs(det) < 1e-10:
            raise RuntimeError("Matrix is singular (determinant = 0)")
        
        if n == 2:
            # 2x2 inverse
            a = from_aml_value(matrix.elements[0].elements[0])
            b = from_aml_value(matrix.elements[0].elements[1])
            c = from_aml_value(matrix.elements[1].elements[0])
            d = from_aml_value(matrix.elements[1].elements[1])
            
            inv = [
                [d / det, -b / det],
                [-c / det, a / det]
            ]
            
            result = []
            for row in inv:
                result.append(AMLAggregate([AMLReal(x) for x in row]))
            return AMLAggregate(result)
        
        elif n == 3:
            # 3x3 inverse using cofactor method
            m = [[from_aml_value(matrix.elements[i].elements[j]) for j in range(3)] for i in range(3)]
            
            cofactor = [
                [
                    m[1][1] * m[2][2] - m[1][2] * m[2][1],
                    -(m[1][0] * m[2][2] - m[1][2] * m[2][0]),
                    m[1][0] * m[2][1] - m[1][1] * m[2][0]
                ],
                [
                    -(m[0][1] * m[2][2] - m[0][2] * m[2][1]),
                    m[0][0] * m[2][2] - m[0][2] * m[2][0],
                    -(m[0][0] * m[2][1] - m[0][1] * m[2][0])
                ],
                [
                    m[0][1] * m[1][2] - m[0][2] * m[1][1],
                    -(m[0][0] * m[1][2] - m[0][2] * m[1][0]),
                    m[0][0] * m[1][1] - m[0][1] * m[1][0]
                ]
            ]
            
            # Transpose and divide by determinant
            result = []
            for j in range(3):
                row = []
                for i in range(3):
                    row.append(AMLReal(cofactor[i][j] / det))
                result.append(AMLAggregate(row))
            
            return AMLAggregate(result)
        
        else:
            raise RuntimeError("INVERSE only supports 2x2 and 3x3 matrices")
    
    # Register functions
    funcs = {
        'DOTPRODUCT': builtin_dotproduct,
        'CROSSPRODUCT': builtin_crossproduct,
        'MAGNITUDE': builtin_magnitude,
        'NORMALIZE': builtin_normalize,
        'DISTANCE': builtin_distance,
        'TRANSPOSE': builtin_transpose,
        'MATMUL': builtin_matmul,
        'IDENTITY': builtin_identity,
        'ZEROS': builtin_zeros,
        'ONES': builtin_ones,
        'DIAGONAL': builtin_diagonal,
        'TRACE': builtin_trace,
        'DETERMINANT': builtin_determinant,
        'INVERSE': builtin_inverse,
    }
    
    for name, func in funcs.items():
        interpreter.builtins[name] = func
