import re
import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Tuple

WIKI_HOSTS = ("wikipedia.org",)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (WikiQuizGenerator/1.0; +https://example.com)"
}

class ScrapeError(Exception):
    pass

def is_valid_wikipedia_url(url: str) -> bool:
    return any(h in url for h in WIKI_HOSTS) and \
           (url.startswith("http://") or url.startswith("https://"))


def fetch_article_html(url: str) -> str:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        if resp.status_code != 200:
            raise ScrapeError(f"HTTP {resp.status_code} fetching article")
        return resp.text
    except requests.RequestException as e:
        raise ScrapeError(str(e))


def extract_title_summary_sections(html: str) -> Tuple[str, str, List[Dict[str, str]]]:
    soup = BeautifulSoup(html, "html.parser")

    # Title
    title_tag = soup.find(id="firstHeading")
    title = title_tag.get_text(strip=True) if title_tag else "Unknown Article"

    # Remove unwanted elements from content
    content_div = soup.find("div", class_="mw-parser-output")
    if content_div:
        # Remove style, script, table, and other non-content elements
        for s in content_div(["style", "script", "sup", "link"]):
            s.decompose()
        # Remove reference lists and citation elements
        for elem in content_div.find_all(class_=["reference", "reflist", "navbox", "infobox", "sidebar"]):
            elem.decompose()

    # Summary: first real paragraph (with multiple fallback strategies)
    summary = ""
    if content_div:
        # Try to find paragraphs - both direct children and nested
        paragraphs = content_div.find_all("p", limit=10)
        for p in paragraphs:
            txt = p.get_text(" ", strip=True)
            # Filter out very short paragraphs and coordinate-only text
            if len(txt) > 50 and not txt.startswith("Coordinates:"):
                summary = txt
                break
        
        # Fallback: if no good summary found, try the first div with substantial text
        if not summary:
            for div in content_div.find_all("div", limit=5):
                txt = div.get_text(" ", strip=True)
                if len(txt) > 100:
                    summary = txt[:500]  # Cap it
                    break

    # Sections: h2/h3/h4 with following content (improved extraction)
    sections: List[Dict[str, str]] = []
    if content_div:
        current_header = None
        current_content = []
        
        # Get all headers and paragraphs in order
        elements = content_div.find_all(["h2", "h3", "h4", "p", "ul", "ol"])
        
        for elem in elements:
            if elem.name in ("h2", "h3", "h4"):
                # Save previous section if it has content
                if current_header and current_content:
                    sections.append({
                        "heading": current_header,
                        "content": "\n".join(current_content)
                    })
                
                # Extract heading text
                span = elem.find("span", class_="mw-headline")
                heading = span.get_text(strip=True) if span else elem.get_text(strip=True)
                
                # Filter noise sections
                noise_sections = {
                    "references", "see also", "external links", "notes", 
                    "further reading", "navigation menu", "bibliography",
                    "sources", "citations", "footnotes"
                }
                if heading.lower() in noise_sections:
                    current_header = None
                    current_content = []
                else:
                    current_header = heading
                    current_content = []
                    
            elif elem.name in ("p", "ul", "ol"):
                txt = elem.get_text(" ", strip=True)
                # Only add substantial text
                if txt and len(txt) > 20:
                    if current_header:
                        current_content.append(txt)
                    # If no header yet, this might be intro content - skip for sections
        
        # Save last section
        if current_header and current_content:
            sections.append({
                "heading": current_header,
                "content": "\n".join(current_content)
            })
    
    # Ensure we have at least some sections
    if not sections and summary:
        sections.append({
            "heading": "Overview",
            "content": summary
        })

    return title, summary, sections


def extract_key_entities(full_text: str) -> Dict[str, List[str]]:
    """Enhanced entity extraction with better heuristics."""
    # Look for capitalized sequences (potential named entities)
    candidates = set(re.findall(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b", full_text))
    
    people = []
    organizations = []
    locations = []
    
    # Expanded keyword sets for better classification
    org_keywords = {
        "University", "College", "Institute", "Academy", "School",
        "Company", "Corporation", "Inc", "Ltd", "LLC", "Group",
        "Association", "Society", "Foundation", "Organization",
        "Council", "Committee", "Department", "Ministry",
        "Federation", "Union", "League", "Agency", "Bureau",
        "Party", "Government", "Parliament", "Congress"
    }
    
    loc_keywords = {
        "City", "Town", "Village", "County", "State", "Province",
        "Region", "District", "Territory", "Area",
        "River", "Lake", "Ocean", "Sea", "Bay", "Gulf",
        "Mountain", "Mount", "Hill", "Valley", "Desert",
        "Island", "Peninsula", "Continent", "Forest",
        "Country", "Nation", "Republic", "Kingdom", "Empire",
        "Street", "Avenue", "Road", "Boulevard", "Square"
    }
    
    # Common titles that indicate people
    person_titles = {
        "Dr", "Professor", "President", "King", "Queen", "Prince",
        "Sir", "Lord", "Lady", "Duke", "Baron", "Emperor",
        "General", "Captain", "Admiral", "Colonel",
        "Saint", "Pope", "Bishop", "Father", "Sister"
    }

    for c in sorted(candidates):
        if len(c) < 3:
            continue
            
        # Check for person titles
        first_word = c.split()[0] if c.split() else ""
        if first_word in person_titles:
            people.append(c)
        # Check for organization keywords
        elif any(k in c for k in org_keywords):
            organizations.append(c)
        # Check for location keywords
        elif any(k in c for k in loc_keywords):
            locations.append(c)
        # Names are typically 2-4 words without special indicators
        elif 2 <= len(c.split()) <= 4:
            people.append(c)
            
    return {
        "people": list(set(people))[:20],
        "organizations": list(set(organizations))[:20],
        "locations": list(set(locations))[:20],
    }


def scrape_wikipedia(url: str) -> Dict:
    if not is_valid_wikipedia_url(url):
        raise ScrapeError("Invalid Wikipedia URL. Please provide a link like 'https://en.wikipedia.org/wiki/...'")
    
    html = fetch_article_html(url)
    title, summary, sections = extract_title_summary_sections(html)
    
    if not title:
        raise ScrapeError("Could not extract title from page.")
    
    # Validate we have meaningful content
    if not summary and not sections:
        raise ScrapeError("Could not extract meaningful content from this Wikipedia page. The page might be a redirect, disambiguation, or have an unusual structure.")
    
    # If no summary but have sections, use first section content as summary
    if not summary and sections:
        summary = sections[0].get("content", "")[:500]
        
    main_text_parts = [summary] + [s.get("content", "") for s in sections]
    full_text = "\n\n".join([t for t in main_text_parts if t])
    
    # Validate we have enough text for quiz generation
    if len(full_text) < 200:
        raise ScrapeError("Insufficient content extracted from this Wikipedia page. Please try a different article with more substantial content.")
    
    entities = extract_key_entities(full_text)
    
    return {
        "title": title,
        "summary": summary,
        "sections": sections,
        "key_entities": entities,
        "raw_html": html,
        "full_text": full_text[:50000], # Cap for LLM context limits if huge
    }
