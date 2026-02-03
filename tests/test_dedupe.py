import unittest
import sqlite3
import os
from shorts_newsroom import dedupe, store

class TestDedupe(unittest.TestCase):

    def setUp(self):
        # Use in-memory DB for testing
        self.conn = sqlite3.connect(':memory:')
        c = self.conn.cursor()
        c.execute('''
            CREATE TABLE stories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE,
                title TEXT,
                domain TEXT,
                published_at TEXT,
                topic TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                raw_text TEXT
            )
        ''')
        self.conn.commit()

    def tearDown(self):
        self.conn.close()

    def test_normalize_url(self):
        url = "http://example.com/article?utm_source=rss&foo=bar"
        expected = "http://example.com/article"
        self.assertEqual(dedupe.normalize_url(url), expected)

    def test_is_duplicate_exact_url(self):
        story = {
            'url': 'http://example.com/1',
            'title': 'Test Story',
            'domain': 'example.com',
            'topic': 'test'
        }
        store.add_story(self.conn, story)
        self.assertTrue(dedupe.is_duplicate(story, self.conn))
        
        story2 = {'url': 'http://example.com/2', 'title': 'New Story', 'domain': 'example.com', 'topic': 'test'}
        self.assertFalse(dedupe.is_duplicate(story2, self.conn))

    def test_is_duplicate_similar_title(self):
        story1 = {
            'url': 'http://example.com/1',
            'title': 'The Quick Brown Fox Jumps',
            'domain': 'example.com',
            'topic': 'test'
        }
        store.add_story(self.conn, story1)
        
        # Different URL, same domain, similar title
        story2 = {
            'url': 'http://example.com/1-alt',
            'title': 'The Quick Brown Fox Jumps!',  # Punctuation diff
            'domain': 'example.com',
            'topic': 'test'
        }
        self.assertTrue(dedupe.is_duplicate(story2, self.conn))
        
        # Different URL, same domain, different title
        story3 = {
            'url': 'http://example.com/2',
            'title': 'A Lazy Dog', 
            'domain': 'example.com',
            'topic': 'test'
        }
        self.assertFalse(dedupe.is_duplicate(story3, self.conn))

if __name__ == '__main__':
    unittest.main()
