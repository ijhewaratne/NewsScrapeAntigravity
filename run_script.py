import argparse
import json
import os
import datetime
from newsbot import config, script

def main():
    parser = argparse.ArgumentParser(description="Generate scripts from selected news.")
    args = parser.parse_args()
    
    infile = os.path.join(config.OUTPUT_DIR, 'selected.json')
    if not os.path.exists(infile):
        print(f"No selected items found at {infile}. Run select first.")
        return
        
    with open(infile, 'r') as f:
        selected_items = json.load(f)
        
    if not selected_items:
        print("No selected items to process.")
        return
        
    print(f"Generating scripts for {len(selected_items)} items...")
    
    scripts = []
    for item in selected_items:
        s = script.generate_script(item)
        scripts.append(s)
        
    # Save output
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    # For simplicity, saving all to one file or split by topic? 
    # Requirement said: "out/script_{topic}_{date}.json"
    # But we might have multiple topics. Let's group by topic.
    
    by_topic = {}
    for s in scripts:
        t = s['topic']
        if t not in by_topic:
            by_topic[t] = []
        by_topic[t].append(s)
        
    for topic, topic_scripts in by_topic.items():
        filename = f"script_{topic}_{today}.json"
        outfile = os.path.join(config.OUTPUT_DIR, filename)
        
        with open(outfile, 'w') as f:
            json.dump(topic_scripts, f, indent=2)
        print(f"Saved {len(topic_scripts)} scripts for {topic} to {outfile}")

if __name__ == "__main__":
    main()
