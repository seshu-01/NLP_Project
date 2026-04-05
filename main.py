import json
import sys
from datetime import datetime
from processor import process_transcript

# Force UTF-8 output
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def run(file_path="input.txt"):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip()]
    except FileNotFoundError:
        print(f"ERROR: Could not find {file_path}")
        return

    today_str = datetime.now().strftime("%A, %d %b %Y")
    
    # HEADER SECTION 
    print(f"\nTranscript: {file_path}  |  {len(lines)} lines")
    print(f"Today     : {today_str}")
    print("=" * 60)

    # Process transcript - line by line trace
    tasks = process_transcript(lines, anchor=datetime.now())

    # FINAL REPORT SECTION 
    print("\n" + "=" * 60)
    print("         TASK INTELLIGENCE REPORT")
    print("=" * 60)

    if not tasks:
        print("\nNo tasks found in the transcript.")
    else:
        for i, t in enumerate(tasks, 1):
            print(f"\n  TASK {i}")
            print(f"  Task        : {t['task']}")
            print(f"  Asked By    : {t['asked_by']}")
            print(f"  Assigned To : {t['assigned_to']}")
            print(f"  Due         : {t['deadline']}")
            print(f"  " + "-" * 40)

    print("=" * 60)

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)
    print(f"\nResults saved to output.json")

if __name__ == "__main__":
    run()