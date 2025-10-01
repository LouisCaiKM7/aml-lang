"""
Database Functions for AML
SQLite support (no external dependencies)
"""
import sqlite3
from aml_types import *


# Global database connection registry
_db_connections = {}
_next_db_id = 1


def register_database_functions(interpreter):
    """Register database functions"""
    
    global _next_db_id, _db_connections
    
    def builtin_dbconnect(filename):
        """Connect to SQLite database"""
        global _next_db_id, _db_connections
        
        if not isinstance(filename, AMLString):
            raise RuntimeError("DBCONNECT requires string filename")
        
        try:
            conn = sqlite3.connect(filename.value)
            db_id = _next_db_id
            _db_connections[db_id] = conn
            _next_db_id += 1
            return AMLInteger(db_id)
        except Exception as e:
            raise RuntimeError(f"DBCONNECT failed: {e}")
    
    def builtin_dbclose(db_id):
        """Close database connection"""
        global _db_connections
        
        db_num = coerce_to_int(db_id).value
        if db_num in _db_connections:
            _db_connections[db_num].close()
            del _db_connections[db_num]
            return NULL_AGGREGATE
        raise RuntimeError(f"Invalid database ID: {db_num}")
    
    def builtin_dbexecute(db_id, sql, params=None):
        """Execute SQL statement"""
        global _db_connections
        
        db_num = coerce_to_int(db_id).value
        if db_num not in _db_connections:
            raise RuntimeError(f"Invalid database ID: {db_num}")
        
        if not isinstance(sql, AMLString):
            raise RuntimeError("DBEXECUTE requires SQL string")
        
        try:
            conn = _db_connections[db_num]
            cursor = conn.cursor()
            
            # Convert params if provided
            if params is not None:
                if isinstance(params, AMLAggregate):
                    param_list = [from_aml_value(p) for p in params.elements]
                    cursor.execute(sql.value, param_list)
                else:
                    cursor.execute(sql.value, [from_aml_value(params)])
            else:
                cursor.execute(sql.value)
            
            conn.commit()
            return AMLInteger(cursor.rowcount)
        except Exception as e:
            raise RuntimeError(f"DBEXECUTE failed: {e}")
    
    def builtin_dbquery(db_id, sql, params=None):
        """Execute SQL query and return results"""
        global _db_connections
        
        db_num = coerce_to_int(db_id).value
        if db_num not in _db_connections:
            raise RuntimeError(f"Invalid database ID: {db_num}")
        
        if not isinstance(sql, AMLString):
            raise RuntimeError("DBQUERY requires SQL string")
        
        try:
            conn = _db_connections[db_num]
            cursor = conn.cursor()
            
            # Convert params if provided
            if params is not None:
                if isinstance(params, AMLAggregate):
                    param_list = [from_aml_value(p) for p in params.elements]
                    cursor.execute(sql.value, param_list)
                else:
                    cursor.execute(sql.value, [from_aml_value(params)])
            else:
                cursor.execute(sql.value)
            
            # Fetch all results
            rows = cursor.fetchall()
            
            # Convert to AML aggregates
            result = []
            for row in rows:
                row_agg = []
                for value in row:
                    if isinstance(value, int):
                        row_agg.append(AMLInteger(value))
                    elif isinstance(value, float):
                        row_agg.append(AMLReal(value))
                    elif isinstance(value, str):
                        row_agg.append(AMLString(value))
                    elif value is None:
                        row_agg.append(AMLString(''))
                    else:
                        row_agg.append(AMLString(str(value)))
                result.append(AMLAggregate(row_agg))
            
            return AMLAggregate(result)
        except Exception as e:
            raise RuntimeError(f"DBQUERY failed: {e}")
    
    def builtin_dbcreatetable(db_id, table_name, columns):
        """Create database table"""
        global _db_connections
        
        db_num = coerce_to_int(db_id).value
        if db_num not in _db_connections:
            raise RuntimeError(f"Invalid database ID: {db_num}")
        
        if not isinstance(table_name, AMLString):
            raise RuntimeError("DBCREATETABLE requires table name string")
        
        if not isinstance(columns, AMLAggregate):
            raise RuntimeError("DBCREATETABLE requires column definitions aggregate")
        
        try:
            # Build column definitions
            col_defs = []
            for col in columns.elements:
                if isinstance(col, AMLString):
                    col_defs.append(col.value)
                else:
                    col_defs.append(str(from_aml_value(col)))
            
            sql = f"CREATE TABLE IF NOT EXISTS {table_name.value} ({', '.join(col_defs)})"
            
            conn = _db_connections[db_num]
            cursor = conn.cursor()
            cursor.execute(sql)
            conn.commit()
            
            return NULL_AGGREGATE
        except Exception as e:
            raise RuntimeError(f"DBCREATETABLE failed: {e}")
    
    def builtin_dbinsert(db_id, table_name, values):
        """Insert row into table"""
        global _db_connections
        
        db_num = coerce_to_int(db_id).value
        if db_num not in _db_connections:
            raise RuntimeError(f"Invalid database ID: {db_num}")
        
        if not isinstance(table_name, AMLString):
            raise RuntimeError("DBINSERT requires table name string")
        
        if not isinstance(values, AMLAggregate):
            raise RuntimeError("DBINSERT requires values aggregate")
        
        try:
            # Convert values
            val_list = [from_aml_value(v) for v in values.elements]
            placeholders = ','.join(['?'] * len(val_list))
            sql = f"INSERT INTO {table_name.value} VALUES ({placeholders})"
            
            conn = _db_connections[db_num]
            cursor = conn.cursor()
            cursor.execute(sql, val_list)
            conn.commit()
            
            return AMLInteger(cursor.lastrowid)
        except Exception as e:
            raise RuntimeError(f"DBINSERT failed: {e}")
    
    # Register functions
    funcs = {
        'DBCONNECT': builtin_dbconnect,
        'DBCLOSE': builtin_dbclose,
        'DBEXECUTE': builtin_dbexecute,
        'DBQUERY': builtin_dbquery,
        'DBCREATETABLE': builtin_dbcreatetable,
        'DBINSERT': builtin_dbinsert,
    }
    
    for name, func in funcs.items():
        interpreter.builtins[name] = func
