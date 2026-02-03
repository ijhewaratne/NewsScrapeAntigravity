import argparse
import json
import os
from newsbot import config, store, fetch

def main():
    parser = argparse.ArgumentParser(description="Fetch news from RSS feeds.")
    parser.add_argument("--topic", help="Filter by specific topic")
    parser.add_argument("--hours", type=int, default=48, help="Fetch items from last N hours")
    parser.add_argument("--max-items", type=int, default=100, help="Max items to output")
    
    args = parser.parse_args()
    
    # Init DB
    store.init_db()
    conn = store.get_connection()
    
    # Load sources
    sources = config.load_sources()
    topics = sources.get('topics', {})
    
    if args.topic:
        if args.topic not in topics:
            print(f"Topic '{args.topic}' not found in sources.yml")
            return
        target_topics = {args.topic: topics[args.topic]}
    else:
        target_topics = topics
        
    all_new_stories = []
    
    print(f"Fetching news for {list(target_topics.keys())}...")
    
    for topic, urls in target_topics.items():
        for url in urls:
            try:
                print(f"  Fetching {url}...")
                new_stories = fetch.process_feed(url, topic, conn, args.hours)
                print(f"    Found {len(new_stories)} new stories.")
                all_new_stories.extend(new_stories)
            except Exception as e:
                print(f"    Error fetching {url}: {e}")
                
    conn.close()
    
    # Sort by date descending
    all_new_stories.sort(key=lambda x: x['published_at'], reverse=True)
    
    # Limit items
    final_output = all_new_stories[:args.max_items]
    
    # Save output
    if not os.path.exists(config.OUTPUT_DIR):
        os.makedirs(config.OUTPUT_DIR)
        
    with open(config.OUTPUT_FILE, 'w') as f:
        json.dump(final_output, f, indent=2)
        
    print(f"Done. Saved {len(final_output)} items to {config.OUTPUT_FILE}")

if __name__ == "__main__":
    main()
