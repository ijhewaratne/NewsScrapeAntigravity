import argparse
import json
import os
import glob
from video import tts, compose
from newsbot import config

def main():
    parser = argparse.ArgumentParser(description="Generate videos from scripts.")
    args = parser.parse_args()
    
    # Find latest script file
    script_pattern = os.path.join(config.OUTPUT_DIR, "script_*.json")
    files = glob.glob(script_pattern)
    if not files:
        print("No script files found.")
        return
        
    # Pick latest
    latest_file = max(files, key=os.path.getctime)
    print(f"Processing script file: {latest_file}")
    
    with open(latest_file, 'r') as f:
        scripts = json.load(f)
        
    for i, script_data in enumerate(scripts):
        print(f"Generating video for story {i+1}/{len(scripts)}: {script_data['title']}")
        
        # Paths
        base_name = f"video_{script_data['topic']}_{script_data['story_id']}"
        audio_path = os.path.join(config.OUTPUT_DIR, f"{base_name}.mp3")
        video_path = os.path.join(config.OUTPUT_DIR, f"{base_name}.mp4")
        
        # 1. TTS
        print("  Generating audio...")
        if not os.path.exists(audio_path):
            word_events = tts.generate_audio(script_data['voiceover_text'], audio_path)
            # Save events for debugging/reuse
            with open(audio_path + ".json", 'w') as f:
                json.dump(word_events, f)
        else:
            print("  Audio already exists, skipping TTS.")
            with open(audio_path + ".json", 'r') as f:
                word_events = json.load(f)
                
        # 2. Compose
        print("  Composing video...")
        compose.create_video(script_data, audio_path, word_events, video_path)
        print(f"  Saved video to {video_path}")

if __name__ == "__main__":
    main()
