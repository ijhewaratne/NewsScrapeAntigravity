import unittest
import datetime
from dateutil import tz
from dateutil import parser as date_parser
from shorts_newsroom import fetch

class MockEntry:
    def __init__(self, published=None, published_parsed=None, title="Test"):
        self.published = published
        self.published_parsed = published_parsed
        self.title = title
        # Mocking dunder methods if needed or just attributes

class TestDateFiltering(unittest.TestCase):

    def test_filter_by_date(self):
        now = datetime.datetime.now(tz.tzutc())
        
        # Entry 1: 1 hour ago (Should pass)
        entry1 = {'published': (now - datetime.timedelta(hours=1)).isoformat()}
        
        # Entry 2: 50 hours ago (Should fail default 48h)
        entry2 = {'published': (now - datetime.timedelta(hours=50)).isoformat()}
        
        entries = [entry1, entry2]
        # Need to handle dictionary vs object based on how feedparser works. 
        # In my code I assumed feedparser object access but my filter_by_date uses getattr?
        # Let's check fetch.py implementation.
        # It calls `get_published_time(entry)`. 
        # get_published_time checks attributes .published_parsed or .published.
        # If I pass a dict, `hasattr` checks attributes on the object. 
        # `feedparser` returns a `FeedParserDict` which allows attr access.
        # But here I am passing raw dicts. `hasattr(dict, 'key')` is False.
        # So I should mock objects.
        
        class FeedEntry(dict):
            def __init__(self, published_str):
                self.published = published_str
                self.published_parsed = None 
                self['published'] = published_str

        obj1 = FeedEntry(entry1['published'])
        obj2 = FeedEntry(entry2['published'])
        
        if isinstance(obj1, dict):
            # Simulate scraper dict structure
            obj1['published_at'] = date_parser.parse(entry1['published']).replace(tzinfo=tz.tzutc())
            obj1['normalized_pub_date'] = None
        if isinstance(obj2, dict):
            obj2['published_at'] = date_parser.parse(entry2['published']).replace(tzinfo=tz.tzutc())
            obj2['normalized_pub_date'] = None

        filtered = fetch.filter_by_date([obj1, obj2], 48)
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0], obj1)

if __name__ == '__main__':
    unittest.main()
