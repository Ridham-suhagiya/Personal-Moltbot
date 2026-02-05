import datetime
import os.path
import logging
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/calendar']
logger = logging.getLogger(__name__)

def get_calendar_service():
    """Authenticates and returns the Calendar service."""
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('credentials.json'):
                return None
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return build('calendar', 'v3', credentials=creds)

def list_upcoming_events(n: int = 5) -> str:
    """Lists the next n upcoming events."""
    service = get_calendar_service()
    if not service:
        return "Authentication required. Please set up credentials.json."

    now = datetime.datetime.utcnow().isoformat() + 'Z'
    events_result = service.events().list(calendarId='primary', timeMin=now,
                                          maxResults=n, singleEvents=True,
                                          orderBy='startTime').execute()
    events = events_result.get('items', [])

    if not events:
        return 'No upcoming events found.'
    
    result = []
    for event in events:
        start = event['start'].get('dateTime', event['start'].get('date'))
        result.append(f"{start} - {event['summary']}")
    return "\n".join(result)

def create_event(summary: str, start_time_iso: str, duration_minutes: int = 60, attendees: list = None) -> str:
    """
    Creates an event and returns the shareable Google Calendar link.
    start_time_iso should be 'YYYY-MM-DDTHH:MM:SS'. 
    attendees is a list of email strings.
    """
    service = get_calendar_service()
    if not service:
        return "Authentication required."

    try:
        start_dt = datetime.datetime.fromisoformat(start_time_iso)
        end_dt = start_dt + datetime.timedelta(minutes=duration_minutes)
        
        event = {
            'summary': summary,
            'start': {'dateTime': start_dt.isoformat(), 'timeZone': 'UTC'}, # User timezone handling needed ideally
            'end': {'dateTime': end_dt.isoformat(), 'timeZone': 'UTC'},
        }

        if attendees:
            event['attendees'] = [{'email': email} for email in attendees]
        
        event = service.events().insert(
            calendarId='primary', 
            body=event, 
            sendUpdates='all'
        ).execute()
        return f"Event created: {event.get('htmlLink')}"
    except Exception as e:
        return f"Error creating event: {e}"
