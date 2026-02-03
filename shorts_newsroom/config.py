import yaml
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_FILE = os.path.join(BASE_DIR, 'config.yaml')
DB_FILE = os.path.join(BASE_DIR, 'news.db')
OUTPUT_DIR = os.path.join(BASE_DIR, 'out')
OUTPUT_FILE = os.path.join(OUTPUT_DIR, 'daily_briefing.json')

def load_config():
    if not os.path.exists(CONFIG_FILE):
        return {}
    with open(CONFIG_FILE, 'r') as f:
        return yaml.safe_load(f) or {}

def get_feeds(topic=None):
    conf = load_config()
    topics = conf.get('topics', {})
    if topic:
        return {topic: topics.get(topic, [])}
    return topics
