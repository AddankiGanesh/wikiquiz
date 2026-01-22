"""Test script to verify scraper improvements with various Wikipedia URLs."""
import sys
from backend.app.scraper import scrape_wikipedia, ScrapeError

# Test URLs covering different article types
test_urls = [
    "https://en.wikipedia.org/wiki/Python_(programming_language)",
    "https://en.wikipedia.org/wiki/Artificial_intelligence",
    "https://en.wikipedia.org/wiki/Berlin",
    "https://en.wikipedia.org/wiki/Alan_Turing",
    "https://en.wikipedia.org/wiki/SpaceX",
    "https://en.wikipedia.org/wiki/World_War_II",
    "https://en.wikipedia.org/wiki/Leonardo_da_Vinci",
]

def test_url(url):
    """Test a single URL and print results."""
    print(f"\n{'='*80}")
    print(f"Testing: {url}")
    print('='*80)
    
    try:
        result = scrape_wikipedia(url)
        
        print(f"✅ SUCCESS")
        print(f"   Title: {result['title']}")
        print(f"   Summary length: {len(result['summary'])} chars")
        print(f"   Sections: {len(result['sections'])}")
        print(f"   Section headings: {[s['heading'] for s in result['sections'][:5]]}")
        print(f"   Entities:")
        for entity_type, entities in result['key_entities'].items():
            print(f"      {entity_type}: {len(entities)} - {entities[:3]}")
        print(f"   Full text length: {len(result['full_text'])} chars")
        
        return True
        
    except ScrapeError as e:
        print(f"❌ SCRAPE ERROR: {e}")
        return False
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Test specific URL from command line
        test_url(sys.argv[1])
    else:
        # Test all URLs
        results = []
        for url in test_urls:
            results.append(test_url(url))
        
        print(f"\n{'='*80}")
        print(f"SUMMARY: {sum(results)}/{len(results)} tests passed")
        print('='*80)
