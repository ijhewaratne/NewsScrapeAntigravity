import argparse
import logging
import json
import os
import datetime
from newsbot import config, store, fetch, select, script
from video import tts, compose

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

def step_fetch(topics_list, hours):
    logger.info(">>> STEP 1: FETCH")
    store.init_db()
    conn = store.get_connection()
    
    sources = config.load_sources()
    all_topics = sources.get('topics', {})
    
    # Filter topics
    if topics_list:
        target_topics = {k: v for k, v in all_topics.items() if k in topics_list}
    else:
        target_topics = all_topics
        
    all_new_stories = []
    
    for topic, urls in target_topics.items():
        for url in urls:
            try:
                logger.info(f"Fetching {topic}: {url}")
                new_stories = fetch.process_feed(url, topic, conn, hours)
                logger.info(f"  Found {len(new_stories)} new stories.")
                all_new_stories.extend(new_stories)
            except Exception as e:
                logger.error(f"  Error fetching {url}: {e}")
                
    conn.close()
    
    # Save
    if not os.path.exists(config.OUTPUT_DIR):
        os.makedirs(config.OUTPUT_DIR)
        
    with open(config.OUTPUT_FILE, 'w') as f:
        json.dump(all_new_stories, f, indent=2)
        
    logger.info(f"Saved {len(all_new_stories)} raw items to {config.OUTPUT_FILE}")
    return all_new_stories

def step_select(stories, per_topic):
    logger.info(">>> STEP 2: SELECT")
    if not stories:
        logger.warning("No stories to select from.")
        return []
        
    selected_items = select.analyze_selection(stories, per_topic=per_topic)
    
    outfile = os.path.join(config.OUTPUT_DIR, 'selected.json')
    with open(outfile, 'w') as f:
        json.dump(selected_items, f, indent=2)
        
    logger.info(f"Selected {len(selected_items)} top stories. Saved to {outfile}")
    return selected_items

def step_script(selected_items):
    logger.info(">>> STEP 3: SCRIPT")
    if not selected_items:
        logger.warning("No items to script.")
        return []
        
    scripts = []
    for item in selected_items:
        s = script.generate_script(item)
        scripts.append(s)
        
    # Group by topic for saving
    by_topic = {}
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    
    for s in scripts:
        t = s['topic']
        if t not in by_topic:
            by_topic[t] = []
        by_topic[t].append(s)
        
    generated_files = []
    for topic, topic_scripts in by_topic.items():
        filename = f"script_{topic}_{today}.json"
        outfile = os.path.join(config.OUTPUT_DIR, filename)
        with open(outfile, 'w') as f:
            json.dump(topic_scripts, f, indent=2)
        generated_files.append(outfile)
        logger.info(f"Saved {len(topic_scripts)} scripts for {topic} to {outfile}")
        
    return scripts

def step_video(scripts):
    logger.info(">>> STEP 4: VIDEO")
    if not scripts:
        logger.warning("No scripts to produce.")
        return
        
    for i, script_data in enumerate(scripts):
        logger.info(f"Processing video {i+1}/{len(scripts)}: {script_data['title']}")
        
        base_name = f"video_{script_data['topic']}_{script_data['story_id']}"
        audio_path = os.path.join(config.OUTPUT_DIR, f"{base_name}.mp3")
        video_path = os.path.join(config.OUTPUT_DIR, f"{base_name}.mp4")
        
        # Audio
        if not os.path.exists(audio_path):
            logger.info("  Generating audio...")
            try:
                word_events = tts.generate_audio(script_data['voiceover_text'], audio_path)
                with open(audio_path + ".json", 'w') as f:
                    json.dump(word_events, f)
            except Exception as e:
                 logger.error(f"Failed to generate audio: {e}")
                 continue
        else:
            logger.info("  Audio exists, using cache.")
            with open(audio_path + ".json", 'r') as f:
                word_events = json.load(f)
                
        # Video
        logger.info("  Composing video...")
        try:
            compose.create_video(script_data, audio_path, word_events, video_path)
            logger.info(f"  SUCCESS: {video_path}")
        except Exception as e:
            logger.error(f"Failed to compose video: {e}")

def main():
    parser = argparse.ArgumentParser(description="Run the full NewsBot pipeline.")
    parser.add_argument("--topics", help="Comma-separated topics (e.g. AI,Space)")
    parser.add_argument("--hours", type=int, default=48, help="Lookback hours")
    parser.add_argument("--per-topic", type=int, default=1, help="Items per topic")
    parser.add_argument("--dry-run", action="store_true", help="Skip video generation")
    
    args = parser.parse_args()
    
    topics_list = [t.strip() for t in args.topics.split(',')] if args.topics else None
    
    # 1. Fetch
    stories = step_fetch(topics_list, args.hours)
    
    # 2. Select
    selected = step_select(stories, args.per_topic)
    
    # 3. Script
    scripts = step_script(selected)
    
    # 4. Video
    if args.dry_run:
        logger.info("Dry run enabled. Skipping video generation.")
    else:
        step_video(scripts)
        
    logger.info("Pipeline Complete.")

if __name__ == "__main__":
    main()
