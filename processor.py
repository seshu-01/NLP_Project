import re
import sys
import dateparser.search
from datetime import datetime, timedelta
from transformers import pipeline

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Load Models
print("[1/2] Loading Local Intent Classifier...")
LOCAL_MODEL_PATH = "./results/final_model"
intent_expert = pipeline("text-classification", model=LOCAL_MODEL_PATH, tokenizer=LOCAL_MODEL_PATH)  #distilBERT

print("[2/2] Loading NER...")
ner_expert = pipeline("ner", model="dslim/bert-base-NER", aggregation_strategy="simple")  #Named Entity Recog - to identify names
print("All Experts Ready.\n")

# Constants
TASK_LABEL_ID = "LABEL_0"
ACK_PATTERN = re.compile(r"^(sure|okay|ok|got it|alright|i'll get that done|i can handle that|i will|i'm on it|no problem|i'll do that)\b", re.IGNORECASE)
TASK_BLACKLIST = ["get started", "handle that", "get that done", "got it", "i will", "send it"]
TASK_VERB_PATTERN = re.compile(r"\b(finish|complete|send|submit|prepare|write|review|check|update|fix|handle|look into|work on|finalize|create|share|deliver|follow up on|set up|schedule|book|arrange|test|build|get)\b[\w\s,'-]{2,150}", re.IGNORECASE)

# Helper Functions
def is_task(text):
    if len(text.split()) < 3: return False
    res = intent_expert(text)[0]
    return (res["label"] == TASK_LABEL_ID) and (res["score"] > 0.70)   #confidence score of 70%

def is_redundant_acknowledgment(text, speaker, assignee, last_task_phrase):
    if ACK_PATTERN.match(text.strip().lower()): return True
    if last_task_phrase and speaker == assignee:
        if last_task_phrase.lower() in text.lower() or text.lower() in last_task_phrase.lower():
            return True
    return False

def extract_task_phrase(text):
    match = TASK_VERB_PATTERN.search(text)
    if match:
        p = match.group(0).strip().rstrip(".,?!")
        return p[0].upper() + p[1:]
    return text.strip()

def extract_deadline(text, anchor):
    settings = {"PREFER_DATES_FROM": "future", "RELATIVE_BASE": anchor, "RETURN_AS_TIMEZONE_AWARE": False}
    results = dateparser.search.search_dates(text, settings=settings)
    if results:
        for phrase, dt in results:
            if len(phrase.strip()) > 3: return dt.strftime("%A, %d %b %Y")
    return "TBD"

def resolve_assignee(speaker, text, all_speakers, last_mentioned):
    for name in all_speakers:
        if re.search(rf"\b{re.escape(name)}\b", text, re.IGNORECASE) and name != speaker: return name
    if re.search(r"\byou\b", text, re.IGNORECASE):
        others = [s for s in all_speakers if s != speaker]
        return others[0] if others else "Unresolved"
    if re.search(r"\b(i|me|my|i'll|i am|i'm)\b", text, re.IGNORECASE): return speaker
    return last_mentioned or "Unresolved"

# Main Logic
def process_transcript(lines, anchor=None):
    anchor = anchor or datetime.now()
    tasks, all_speakers = [], []
    last_mentioned, last_task_phrase = None, None

    for line in lines:
        if ":" in line:
            spk = line.split(":", 1)[0].strip()
            if spk not in all_speakers: all_speakers.append(spk)

    print(f"Speakers detected: {', '.join(all_speakers)}\n")

    for line in lines:
        if ":" not in line: continue
        speaker, text = line.split(":", 1)[0].strip(), line.split(":", 1)[1].strip()
        
        # Live Trace Output
        short_text = text[:65] + "..." if len(text) > 65 else text
        print(f"  [{speaker}]: \"{short_text}\"")

        if not is_task(text):
        
            continue

        
        
        assignee = resolve_assignee(speaker, text, all_speakers, last_mentioned)
        deadline = extract_deadline(text, anchor)

        # Echo Logic
        if is_redundant_acknowledgment(text, speaker, assignee, last_task_phrase):
            if tasks and tasks[-1]["assigned_to"] in ["Unresolved", "Someone"]:
                tasks[-1]["assigned_to"] = speaker
            print(f"     -> [ACK] Confirmation linked to previous task.\n")
            continue

        phrase = extract_task_phrase(text)
        if phrase.lower() in TASK_BLACKLIST:
            print(f"     -> [SKIP] General noise phrase.\n")
            continue

        print(f"     -> Task: {phrase}")
        print(f"     -> To: {assignee}  |  By: {deadline}\n")

        tasks.append({
            "asked_by": speaker,
            "assigned_to": assignee,
            "task": phrase,
            "deadline": deadline
        })
        last_task_phrase, last_mentioned = phrase, assignee

    return tasks