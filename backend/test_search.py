#!/usr/bin/env python3

import sys
import traceback

def test_imports():
    try:
        print("Testing imports...")
        from intelligent_search import IntelligentSearch
        print("✓ IntelligentSearch imported successfully")
        
        from target_finder import TargetFinder
        print("✓ TargetFinder imported successfully")
        
        # Test instantiation
        search_engine = IntelligentSearch()
        print("✓ IntelligentSearch instantiated successfully")
        
        finder = TargetFinder()
        print("✓ TargetFinder instantiated successfully")
        
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        traceback.print_exc()
        return False

def test_search():
    try:
        print("\nTesting search functionality...")
        from intelligent_search import IntelligentSearch
        search_engine = IntelligentSearch()
        
        # Test with empty parameters
        results = search_engine.smart_search_influencers()
        print(f"✓ smart_search_influencers returned {len(results)} results")
        
        return True
    except Exception as e:
        print(f"❌ Search error: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=== Intelligent Search Test ===")
    
    if test_imports():
        test_search()
    else:
        print("Cannot proceed with search test due to import errors")
