import argparse
import json
import os
from newsbot import config, select

def main():
    parser = argparse.ArgumentParser(description="Select top stories from fetched news.")
    parser.add_argument("--per-topic", type=int, default=3, help="Number of stories to select per topic")
    
    args = parser.parse_args()
    
    # Load input
    if not os.path.exists(config.OUTPUT_FILE):
        print(f"No news items found at {config.OUTPUT_FILE}. Run fetch first.")
        return
        
    with open(config.OUTPUT_FILE, 'r') as f:
        stories = json.load(f)
        
    if not stories:
        print("No stories to process.")
        return
        
    print(f"Processing {len(stories)} stories...")
    
    selected_items = select.analyze_selection(stories, per_topic=args.per_topic)
    
    # Save output
    outfile = os.path.join(config.OUTPUT_DIR, 'selected.json')
    with open(outfile, 'w') as f:
        json.dump(selected_items, f, indent=2)
        
    print(f"Selected {len(selected_items)} top stories. Saved to {outfile}")
    
    # Print preview
    for item in selected_items:
        print(f"\n[{item['topic']}] {item['hook_angle']} ({item['confidence']} Confidence)")
        for fact in item['facts']:
            print(f"  - {fact}")

if __name__ == "__main__":
    main()
