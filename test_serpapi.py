"""Quick test to verify SERPAPI_KEY is working"""
import os
from dotenv import load_dotenv
load_dotenv()

# Test 1: Check if key is loaded
serpapi_key = os.getenv("SERPAPI_KEY")
print("=" * 50)
print("SERPAPI Key Test")
print("=" * 50)

if serpapi_key:
    print("[OK] Key loaded successfully!")
    print(f"     Key preview: {serpapi_key[:20]}...{serpapi_key[-10:]}")
else:
    print("[ERROR] Key NOT found!")
    exit(1)

# Test 2: Try actual search
print("\n" + "=" * 50)
print("Testing Search API")
print("=" * 50)

try:
    from serpapi import GoogleSearch
    
    params = {
        "engine": "duckduckgo",
        "q": "artificial intelligence",
        "api_key": serpapi_key,
    }
    
    search = GoogleSearch(params)
    results = search.get_dict()
    
    if results and "organic_results" in results:
        print(f"[SUCCESS] Search successful!")
        print(f"          Found {len(results['organic_results'])} results")
        print(f"\n          First result:")
        first = results['organic_results'][0]
        print(f"          - Title: {first.get('title', 'N/A')}")
        print(f"          - Link: {first.get('link', 'N/A')}")
    else:
        print("[WARNING] Search returned empty results")
        print(f"          Response: {results}")
        
except Exception as e:
    print(f"[ERROR] {str(e)}")
    print(f"        Error type: {type(e).__name__}")
    
print("\n" + "=" * 50)
