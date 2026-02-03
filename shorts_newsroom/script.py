import re
import datetime

def clean_text(text):
    return re.sub(r'[^\w\s\.\,\!\?\-]', '', text).strip()

def estimate_duration(text):
    # Avg speaking rate ~150 wpm -> 2.5 wps
    words = len(text.split())
    return words / 2.5

def extract_broll_keywords(text):
    # Heuristic: Find nouns or key phrases. For now, simple length filter + generic terms.
    # In a real system, use NLP. Here, use provided logic + safety.
    stop_words = {'about', 'their', 'there', 'would', 'could', 'which', 'breaking', 'news', 'story', 'today'}
    words = clean_text(text.lower()).split()
    keywords = [w for w in words if len(w) > 4 and w not in stop_words]
    
    # Add generic tech terms if empty
    defaults = ["technology", "innovation", "digital", "future", "screen"]
    return list(set(keywords + defaults))[:6]

def generate_script(item):
    """
    Generates a script dict from a selected item optimized for retention.
    Target: 35-55s.
    """
    topic = item.get('topic', 'News')
    title = item.get('title', '')
    source = item.get('source', 'Reports')
    
    # 1. Hook (1.5s)
    # Contrast or Curiosity. 
    # If we have a '1_sentence_takeaway', use that but punchier.
    hook = item.get('1_sentence_takeaway', title)
    hook = f"Here is why {clean_text(hook)}" if len(hook) < 40 else f"Breaking: {clean_text(hook)}"
    
    # 2. Key Points (3 points)
    # Use summary_6_bullets, take top 3.
    # "Tight, concrete"
    bullets = item.get('summary_6_bullets', [])[:3]
    points_text = ""
    captions = []  # short phrases
    
    for b in bullets:
        # Voiceover text
        points_text += f"{clean_text(b)} "
        # Caption: max 7 words
        caption_words = b.split()[:7]
        captions.append(" ".join(caption_words))

    # 3. Why it matters (1 sentence)
    # We don't have this explicitly in input, so derive from context or generic.
    # Actually, let's use the 'confidence_notes' or just a generic closing if missing.
    # Or format the last bullet as the "why it matters".
    # Let's add a bridge phrasing.
    why_matters = f"This matters because it changes the landscape for {topic}."

    # 4. Source Line
    # "reports / according to / announced"
    source_attribution = f"According to {source}."

    # 5. CTA
    cta = "Follow for daily updates."

    # Finance Disclaimer
    disclaimer = ""
    if topic.lower() == 'finance':
        disclaimer = "This is not financial advice."

    # Construct Voiceover
    # Order: Hook -> Source -> Points -> Why Matters -> Disclaimer -> CTA
    # User Rules: 
    # 1) Hook
    # 2) 3 Key points
    # 3) Why it matters
    # 4) Source line
    # 5) CTA
    
    # Let's weave Source into the start of points or after hook.
    # "According to {source}, [Point 1]..."
    
    full_voiceover = f"{hook}. {source_attribution} {points_text} {why_matters} {disclaimer} {cta}"
    
    # Duration Check
    duration = estimate_duration(full_voiceover)
    
    # Metadata
    keywords = extract_broll_keywords(title + " " + topic)
    hashtags = [f"#{topic.replace(' ', '')}", "#news", "#shorts", "#update", "#briefing"] + [f"#{k}" for k in keywords[:3]]

    script_obj = {
        "story_id": abs(hash(item.get('url', ''))),
        "topic": topic,
        "title": f"Why {clean_text(title)[:40]} Matters", # Max 60 chars
        "voiceover_text": full_voiceover.strip(),
        "estimated_duration_sec": round(duration, 1),
        "on_screen_captions": captions,
        "broll_keywords": keywords,
        "hashtags": hashtags,
        "source_credit": source # Explicit field for on-screen overlay
    }
    
    return script_obj
