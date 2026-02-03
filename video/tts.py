import edge_tts
import json
import asyncio

async def generate_audio_async(text, output_file):
    """
    Generates audio and extracts word timings.
    """
    voice = "en-US-AriaNeural" # Common, good quality
    communicate = edge_tts.Communicate(text, voice)
    
    # We need to capture the audio data and metadata
    # communicate.save() saves the audio, but we want timestamps too.
    # We iterate over the stream.
    
    word_events = []
    
    with open(output_file, "wb") as file:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                file.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                # Timestamp is in 100ns units (ticks), need seconds
                # offset + duration
                start_s = chunk["offset"] / 10_000_000
                end_s = (chunk["offset"] + chunk["duration"]) / 10_000_000
                word_events.append({
                    "word": chunk["text"],
                    "start": start_s,
                    "end": end_s
                })
                
    return word_events

def generate_audio(text, output_file):
    """
    Synchronous wrapper.
    """
    return asyncio.run(generate_audio_async(text, output_file))
