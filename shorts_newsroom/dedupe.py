import urllib.parse

def normalize_url(url):
    """
    Normalizes URL by removing query parameters (often used for tracking).
    """
    parsed = urllib.parse.urlparse(url)
    # Rebuild without query or fragment
    return urllib.parse.urlunparse((parsed.scheme, parsed.netloc, parsed.path, '', '', ''))

def get_domain(url):
    parsed = urllib.parse.urlparse(url)
    return parsed.netloc

def is_duplicate(story, conn):
    """
    Checks if a story is a duplicate based on normalized URL.
    Future: Add title similarity check if needed.
    """
    # We rely on the database UNIQUE constraint on URL mostly,
    # but we can do a check here if we want to avoid the exception flow or do content matching.
    # For now, let's strictly check URL presence to be safe.
    
    # NOTE: The requirement was "Deduplicate stories across sources (same/similar title + same URL domain)"
    # A strict URL check covers the "exact same story" case.
    # If different sources link to the same article, they likely use the same URL (maybe with diff params).
    # If they are different articles (different URLs) but same content, we might miss it without title check.
    # Let's implement a 'similar title in same domain' check.
    
    from . import store
    
    # 1. Check exact URL
    if store.story_exists(conn, story['url']):
        return True
        
    # 2. Check same domain + similar title
    # This is expensive to do in SQL perfectly without FTS, so we'll do a basic check.
    # Fetch recent stories from this domain
    c = conn.cursor()
    c.execute("SELECT title FROM stories WHERE domain = ? ORDER BY id DESC LIMIT 50", (story['domain'],))
    recent_titles = [row[0] for row in c.fetchall()]
    
    for title in recent_titles:
        if is_similar_title(story['title'], title):
            return True
            
    return False

def is_similar_title(title1, title2):
    """
    Returns True if titles are very similar.
    Simple normalization check for now.
    """
    t1 = normalize_title(title1)
    t2 = normalize_title(title2)
    return t1 == t2

def normalize_title(title):
    return ''.join(e for e in title if e.isalnum()).lower()
