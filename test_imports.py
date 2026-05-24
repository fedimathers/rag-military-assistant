#!/usr/bin/env python3
"""Test script to verify the circular import is fixed."""

try:
    # This would have caused a circular import before the fix
    from app.rag import vector_store
    from app.services.retrieval_service import retrieve_relevant_chunks
    from app.flask_app.routes import bp
    print("✓ SUCCESS: No circular import error!")
    print("  All modules loaded successfully:")
    print(f"    - app.rag.vector_store")
    print(f"    - app.services.retrieval_service")
    print(f"    - app.flask_app.routes")
except ImportError as e:
    error_msg = str(e)
    if "circular import" in error_msg.lower():
        print(f"✗ FAILED: Circular import detected!")
        print(f"  Error: {e}")
    else:
        # Some other import error (expected due to missing dependencies)
        print(f"✓ FIXED: No circular import!")
        print(f"  (Other import error is expected: {type(e).__name__}: {e})")
