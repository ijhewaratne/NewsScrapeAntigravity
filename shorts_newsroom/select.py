import difflib
import re
from . import dedupe
from . import config

def is_finance_topic(topic):
    return topic.lower() == 'finance'

def analyze_safety(story_cluster, topic):
    """
    Returns confidence notes and safety flags.
    """
    notes = []
    
    # Check for opinion keywords in titles
    opinion_keywords = ['opinion', 'analysis', 'editorial', 'review', 'commentary']
    is_opinion = False
    for s in story_cluster:
        title_lower = s['title'].lower()
        if any(w in title_lower for w in opinion_keywords):
            is_opinion = True
            break
            
    if is_opinion:
        notes.append("Flagged as potential opinion/analysis.")
        confidence = "Low (Opinion)"
    else:
        # Source count check
        unique_sources = len(set(s['domain'] for s in story_cluster))
        if unique_sources > 1:
            confidence = "High (Multi-source)"
        else:
            confidence = "Medium (Single source)"
            
    # Finance disclaimer
    if is_finance_topic(topic):
        notes.append("This is not financial advice.")
        
    return confidence, "; ".join(notes)

def extract_takeaway(summary, title):
    # Simple heuristic: first sentence or title
    if summary:
        return summary.split('.')[0] + "."
    return title

def extract_keywords(text):
    # Very basic keywords
    words = re.findall(r'\b\w{5,}\b', text.lower())
    # Exclude common stop words (naive list)
    stop = {'about', 'their', 'there', 'would', 'could', 'which'}
    words = [w for w in words if w not in stop]
    return list(set(words))[:3]

def generate_bullets(summary):
    # If summary is long, split by sentences. If short, just return it as one.
    if not summary:
        return ["Details pending."]
    sentences = summary.split('. ')
    return [s.strip() + "." for s in sentences if s.strip()][:6]

def group_stories(stories):
    # ... reuse existing logic ...
    by_topic = {}
    for story in stories:
        topic = story.get('topic', 'Uncategorized')
        if topic not in by_topic: by_topic[topic] = []
        by_topic[topic].append(story)
        
    clustered = {}
    for topic, items in by_topic.items():
        processed = set()
        clusters = []
        for i, story in enumerate(items):
            if i in processed: continue
            cluster = [story]
            processed.add(i)
            for j, other in enumerate(items):
                if j in processed: continue
                if dedupe.is_similar_title(story['title'], other['title']):
                    cluster.append(other)
                    processed.add(j)
            clusters.append(cluster)
        clustered[topic] = clusters
    return clustered

def analyze_selection(stories, per_topic=3):
    clusters_by_topic = group_stories(stories)
    results = []
    
    for topic, clusters in clusters_by_topic.items():
        # Score
        scored = []
        for c in clusters:
            unique_sources = len(set(s['domain'] for s in c))
            recency = max(s['published_at'] for s in c)
            scored.append({'c': c, 'n': unique_sources, 't': recency})
            
        scored.sort(key=lambda x: (x['n'], x['t']), reverse=True)
        selected = scored[:per_topic]
        
        for item in selected:
            cluster = item['c']
            rep = cluster[0]
            
            # Use largest summary
            full_rep = max(cluster, key=lambda s: len(s.get('summary', '')))
            
            confidence, notes = analyze_safety(cluster, topic)
            takeaway = extract_takeaway(full_rep.get('summary', ''), full_rep['title'])
            bullets = generate_bullets(full_rep.get('summary', ''))
            keywords = extract_keywords(full_rep['title'] + " " + full_rep.get('summary', ''))
            
            out_item = {
                'topic': topic,
                'title': rep['title'],
                'source': rep['source'],
                'url': rep['url'],
                'published_at': rep['published_at'],
                'summary_6_bullets': bullets,
                '1_sentence_takeaway': takeaway,
                '3_keywords': keywords,
                'confidence_notes': f"{confidence}. {notes}".strip()
            }
            results.append(out_item)
            
    return results
