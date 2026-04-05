import os.path
import json
from datetime import datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials      #OAuth 2 - authenticate with calendar 
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/calendar.events']

def get_calendar_service():
    """Authenticates the user and returns the Google Calendar service object."""
    creds = None
    # The file token.json stores the user's access and refresh tokens.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return build('calendar', 'v3', credentials=creds)

def sync_tasks_to_calendar(json_file="output.json"):
    if not os.path.exists(json_file):
        print(f"Error: {json_file} not found. Run main.py first.")
        return

    with open(json_file, 'r') as f:
        tasks = json.load(f)

    service = get_calendar_service()
    print(f"Connected to Google Calendar. Syncing {len(tasks)} tasks...\n")

    for t in tasks:
        # Convert your "Thursday, 02 Apr 2026" string to ISO format (YYYY-MM-DD)
        try:
            date_obj = datetime.strptime(t['deadline'], "%A, %d %b %Y")
            date_str = date_obj.strftime("%Y-%m-%d")
        except ValueError:
            print(f"Skipping task '{t['task']}' - Invalid or TBD deadline.")
            continue

        event_body = {
            'summary': f"TASK: {t['task']}",
            'description': f"Asked by: {t['asked_by']}\nAssigned to: {t['assigned_to']}\nSource: Meeting Transcript",
            'start': {
                'date': date_str,
                'timeZone': 'UTC',
            },
            'end': {
                'date': date_str,
                'timeZone': 'UTC',
            },
            'reminders': {
                'useDefault': True,
            },
        }

        try:
            event = service.events().insert(calendarId='primary', body=event_body).execute()
            print(f"Created: {t['task']} (ID: {event.get('id')})")
        except HttpError as error:
            print(f"An error occurred: {error}")

if __name__ == '__main__':
    sync_tasks_to_calendar()