from moviepy import AudioFileClip, ColorClip, ImageClip, CompositeVideoClip
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import textwrap

SCREEN_SIZE = (1080, 1920)

def create_caption_clip(text, duration, start_time):
    # Create image with Pillow
    img = Image.new('RGBA', SCREEN_SIZE, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Load font - try to load a system font or default
    try:
        font = ImageFont.truetype("Arial.ttf", 90)
    except:
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 90)
        except:
             font = ImageFont.load_default()
    
    # Wrap text
    max_width = 20 # characters approx
    lines = textwrap.wrap(text, width=max_width)
    
    # Draw text centered
    # Calculate total height
    # Creating a dummy bbox to get height
    # Pillow 8.0+ uses getbbox or getlength
    
    current_h = SCREEN_SIZE[1] // 2 - (len(lines) * 50) # Rough center
    
    for line in lines:
        # draw text with outline for readability
        x = SCREEN_SIZE[0] // 2
        # Anchor 'mm' means middle-middle
        # But for multiline we iterate.
        # Let's use anchor='mm' for each line relative to center
        
        # Stroke
        draw.text((x, current_h), line, font=font, fill="black", anchor="mm", stroke_width=4, stroke_fill="black")
        # Fill
        draw.text((x, current_h), line, font=font, fill="white", anchor="mm")
        
        current_h += 110 # Line spacing
        
    # Convert to numpy for moviepy
    img_np = np.array(img)
    
    clip = ImageClip(img_np).with_duration(duration).with_start(start_time)
    return clip

def create_video(script_data, audio_path, word_events, output_path):
    # 1. Audio
    audio = AudioFileClip(audio_path)
    video_duration = audio.duration
    
    # 2. Background
    # Simple animated gradient or solid color
    # Let's do a solid color that changes slowly or just a static nice dark blue
    bg = ColorClip(size=SCREEN_SIZE, color=(20, 30, 60)).with_duration(video_duration)
    
    # 3. Captions
    # We have per-word events. We want to group them into chunks for readability.
    # Simple approach: 3-4 words per chunk.
    
    caption_clips = []
    
    chunk_size = 4
    for i in range(0, len(word_events), chunk_size):
        chunk = word_events[i:i+chunk_size]
        text = " ".join([c['word'] for c in chunk])
        start = chunk[0]['start']
        end = chunk[-1]['end']
        
        # Extend end to next start if possible to avoid flickering gaps
        if i + chunk_size < len(word_events):
            next_start = word_events[i+chunk_size]['start']
            end = next_start
        else:
            end = video_duration
            
        duration = end - start
        if duration <= 0: continue
        
        clip = create_caption_clip(text, duration, start)
        caption_clips.append(clip)
        
    # 4. Compose
    final = CompositeVideoClip([bg] + caption_clips).with_audio(audio)
    
    # 5. Write
    final.write_videofile(output_path, fps=24, codec='libx264', audio_codec='aac')
