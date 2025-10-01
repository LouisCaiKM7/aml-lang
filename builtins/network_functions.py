"""
Network Communication Functions for AML
HTTP requests, sockets, etc.
"""
from aml_types import *
import urllib.request
import urllib.parse
import json


def register_network_functions(interpreter):
    """Register network communication functions"""
    
    def builtin_httpget(url):
        """HTTP GET request"""
        if not isinstance(url, AMLString):
            raise RuntimeError("HTTPGET requires string URL")
        
        try:
            with urllib.request.urlopen(url.value) as response:
                content = response.read().decode('utf-8')
                return AMLString(content)
        except Exception as e:
            raise RuntimeError(f"HTTPGET failed: {e}")
    
    def builtin_httppost(url, data):
        """HTTP POST request"""
        if not isinstance(url, AMLString):
            raise RuntimeError("HTTPPOST requires string URL")
        
        try:
            # Convert data to JSON if aggregate
            if isinstance(data, AMLAggregate):
                post_data = json.dumps([from_aml_value(e) for e in data.elements])
            elif isinstance(data, AMLString):
                post_data = data.value
            else:
                post_data = str(from_aml_value(data))
            
            post_bytes = post_data.encode('utf-8')
            req = urllib.request.Request(url.value, data=post_bytes, 
                                        headers={'Content-Type': 'application/json'})
            
            with urllib.request.urlopen(req) as response:
                content = response.read().decode('utf-8')
                return AMLString(content)
        except Exception as e:
            raise RuntimeError(f"HTTPPOST failed: {e}")
    
    def builtin_urlencode(data):
        """URL encode string"""
        if not isinstance(data, AMLString):
            raise RuntimeError("URLENCODE requires string")
        
        encoded = urllib.parse.quote(data.value)
        return AMLString(encoded)
    
    def builtin_urldecode(data):
        """URL decode string"""
        if not isinstance(data, AMLString):
            raise RuntimeError("URLDECODE requires string")
        
        decoded = urllib.parse.unquote(data.value)
        return AMLString(decoded)
    
    def builtin_parseurl(url):
        """Parse URL into components"""
        if not isinstance(url, AMLString):
            raise RuntimeError("PARSEURL requires string")
        
        try:
            parsed = urllib.parse.urlparse(url.value)
            result = AMLAggregate([
                AMLString(parsed.scheme),
                AMLString(parsed.netloc),
                AMLString(parsed.path),
                AMLString(parsed.query),
            ])
            return result
        except Exception as e:
            raise RuntimeError(f"PARSEURL failed: {e}")
    
    def builtin_downloadfile(url, filename):
        """Download file from URL"""
        if not isinstance(url, AMLString) or not isinstance(filename, AMLString):
            raise RuntimeError("DOWNLOADFILE requires two strings")
        
        try:
            urllib.request.urlretrieve(url.value, filename.value)
            return AMLString(filename.value)
        except Exception as e:
            raise RuntimeError(f"DOWNLOADFILE failed: {e}")
    
    # Register functions
    funcs = {
        'HTTPGET': builtin_httpget,
        'HTTPPOST': builtin_httppost,
        'URLENCODE': builtin_urlencode,
        'URLDECODE': builtin_urldecode,
        'PARSEURL': builtin_parseurl,
        'DOWNLOADFILE': builtin_downloadfile,
    }
    
    for name, func in funcs.items():
        interpreter.builtins[name] = func
