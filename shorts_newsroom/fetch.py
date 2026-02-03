import feedparser
import datetime
from dateutil import parser as date_parser
from dateutil import tz
import time
from . import dedupe
from . import store

def fetch_feed(url):
    return feedparser.parse(url)

def get_published_time(entry):
    if hasattr(entry, 'published_parsed') and entry.published_parsed:
        return datetime.datetime.fromtimestamp(time.mktime(entry.published_parsed)).replace(tzinfo=tz.tzutc())
    elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
        return datetime.datetime.fromtimestamp(time.mktime(entry.updated_parsed)).replace(tzinfo=tz.tzutc())
    elif hasattr(entry, 'published'):
        try:
            return date_parser.parse(entry.published).replace(tzinfo=tz.tzutc()) # Ensure UTC
        except:
            return None
    return None

def filter_by_date(entries, hours):
    cutoff = datetime.datetime.now(tz.tzutc()) - datetime.timedelta(hours=hours)
    filtered = []
    for entry in entries:
        pub_time = None
        # Check for pre-parsed datetime (e.g. from scraper)
        if isinstance(entry, dict) and 'published_at' in entry and isinstance(entry['published_at'], datetime.datetime):
            pub_time = entry['published_at']
        else:
            # Fallback to parsing standard feed fields
            pub_time = get_published_time(entry)
            
        if pub_time and pub_time >= cutoff:
            # Attach the standardized dt object for later use
            # Use dict assignment if possible coverage for both FeedParserDict and dict
            try:
                entry['normalized_pub_date'] = pub_time
            except TypeError:
                pass # Should not happen with dict/FeedParserDict
            filtered.append(entry)
    return filtered

from . import scrape

def process_feed(url, topic, db_conn, hours):
    # Check if this is a scraper URL
    if 'cleanenergywire.org' in url: # Naive check based on config
        entries = scrape.scrape_fallback(url, 'cleanenergywire.org')
        # Adapt scraped items to feedparser-like objects or just process directly
        # Scrape returns list of dicts.
        recent_entries = filter_by_date(entries, hours) # Need to adapt filter_by_date logic for dicts too
        is_rss = False
    else:
        feed = fetch_feed(url)
        recent_entries = filter_by_date(feed.entries, hours)
        is_rss = True
    
    new_items = []
    
    for entry in recent_entries:
        if is_rss:
            link = dedupe.normalize_url(entry.link)
            title = entry.title
            raw_summary = getattr(entry, 'summary', '')
            # raw_text for RSS is usually the summary or content
            raw_text = raw_summary
            source = feed.feed.get('title', dedupe.get_domain(link))
            pub_date = entry['normalized_pub_date']
        else:
            # Scraped entry
            link = dedupe.normalize_url(entry['url'])
            title = entry['title']
            raw_summary = entry['summary']
            raw_text = entry['summary'] # Fallback
            source = entry['source']
            pub_date = entry['normalized_pub_date']

        domain = dedupe.get_domain(link)
        
        story = {
            'url': link,
            'title': title,
            'domain': domain,
            'topic': topic,
            'published_at': pub_date.isoformat(),
            'source': source,
            'summary': raw_summary,
            'raw_text': raw_text
        }
        
        # 2. Deduplicate
        if not dedupe.is_duplicate(story, db_conn):
            # 3. Add to DB
            if store.add_story(db_conn, story):
                new_items.append(story)
                
    return new_items

