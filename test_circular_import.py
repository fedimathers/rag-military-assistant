#!/usr/bin/env python3
"""Test script to check for circular imports without calling any functions."""

import sys
import traceback

try:
    print("Testing imports...")
    sys.stdout.flush()
    
    # Import just the module, don't call any functions
    import app.rag.vector_store as vs_module
    print("OK: vector_store module imported successfully")
    sys.stdout.flush()
    
    # Check if similarity_search function exists
    if hasattr(vs_module, 'similarity_search'):
        print("OK: similarity_search function found in vector_store")
    
    if hasattr(vs_module, 'rebuild_vector_store'):
        print("OK: rebuild_vector_store function found in vector_store")
    
    print("\nSUCCESS: No circular import detected!")
    
except ImportError as e:
    error_msg = str(e)
    if "circular import" in error_msg.lower():
        print(f"FAILED: Circular import detected!")
        print(f"Error: {e}")
        traceback.print_exc()
    else:
        print(f"WARNING: Different import error (not circular):")
        print(f"Error: {e}")
        traceback.print_exc()

except Exception as e:
    print(f"WARNING: Other error during import:")
    print(f"Error: {type(e).__name__}: {e}")
    traceback.print_exc()
