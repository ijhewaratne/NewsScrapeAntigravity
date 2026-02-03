import argparse
import logging
import json
import os
import datetime
from . import config, store, fetch, select

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="Run shorts_newsroom daily fetch.")
    parser.add_argument("--hours", type=int, default=48, help="Lookback hours")
    args = parser.parse_args()
    
    store.init_db()
    conn = store.get_connection()
    
    # Load config
    # We want to iterate over topics in config.yaml
    conf = config.load_config()
    topics = conf.get('topics', {})
    
    all_stories = []
    
    logger.info(">>> Fetching News...")
    for topic, urls in topics.items():
        for url in urls:
            try:
                stories = fetch.process_feed(url, topic, conn, args.hours)
                all_stories.extend(stories)
                logger.info(f"[{topic}] Fetched {len(stories)} items from {url}")
            except Exception as e:
                logger.error(f"Failed {url}: {e}")
                
    conn.close()
    
    logger.info(">>> Selecting Top Stories...")
    # Requirement: "Output: a single JSON file per run with the top 3 items per topic"
    final_output = select.analyze_selection(all_stories, per_topic=3)
    
    # Save
    if not os.path.exists(config.OUTPUT_DIR):
        os.makedirs(config.OUTPUT_DIR)
        
    date_str = datetime.datetime.now().strftime("%Y-%m-%d")
    outfile = os.path.join(config.OUTPUT_DIR, f"daily_briefing_{date_str}.json")
    
    with open(outfile, 'w') as f:
        json.dump(final_output, f, indent=2)
        
    logger.info(f"Saved {len(final_output)} items to {outfile}")
    
    logger.info(f"Saved {len(final_output)} items to {outfile}")
    
    # 4. Generate Scripts (New Requirement)
    logger.info(">>> Generating Scripts...")
    from . import script
    
    all_scripts = []
    for item in final_output:
        try:
            s_obj = script.generate_script(item)
            all_scripts.append(s_obj)
        except Exception as e:
            logger.error(f"Script gen failed for {item.get('title')}: {e}")
            
    script_outfile = os.path.join(config.OUTPUT_DIR, f"daily_scripts_{date_str}.json")
    with open(script_outfile, 'w') as f:
        json.dump(all_scripts, f, indent=2)
    logger.info(f"Saved {len(all_scripts)} scripts to {script_outfile}")
    
    # Save raw audit
    
    audit_file = os.path.join(config.OUTPUT_DIR, f"daily_raw_audit_{date_str}.json")
    with open(audit_file, 'w') as f:
        # Dump all stories including raw text
        json.dump(all_stories, f, indent=2)
    logger.info(f"Saved raw audit to {audit_file}")

if __name__ == "__main__":
    main()
