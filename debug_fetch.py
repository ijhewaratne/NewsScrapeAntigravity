import feedparser
import datetime
from dateutil import tz
from shorts_newsroom import fetch, dedupe

url = "https://www.technologyreview.com/topnews.rss"
print(f"Fetching {url}")
feed = feedparser.parse(url)
print(f"Feed entries: {len(feed.entries)}")

if feed.entries:
    e = feed.entries[0]
    print(f"Sample entry title: {e.title}")
    pub = fetch.get_published_time(e)
    print(f"Parsed pub time: {pub}")
    
    now = datetime.datetime.now(tz.tzutc())
    cutoff = now - datetime.timedelta(hours=48)
    print(f"Now: {now}, Cutoff: {cutoff}")
    
    if pub:
        print(f"Is recent? {pub >= cutoff}")
        
    filtered = fetch.filter_by_date(feed.entries, 48)
    print(f"Filtered count: {len(filtered)}")
