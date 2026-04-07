"""
Selene API views — endpoints for Selene (jarvis.py) to communicate with the dashboard.
  POST /selene/refresh/   — signals the dashboard to reload (stores a timestamp)
  GET  /selene/calendar/  — returns upcoming Google Calendar events as JSON
"""
import os
import json
from datetime import datetime, timedelta
from pathlib import Path

from django.http import JsonResponse, StreamingHttpResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

_BASE = Path(__file__).resolve().parent.parent
_SIGNAL_FILE = _BASE / "selene_refresh_signal.json"
_TOKEN_FILE = Path("C:/Users/seank/OneDrive/Desktop/Fun Projects/token.json")
_CREDS_FILE = Path("C:/Users/seank/OneDrive/Desktop/Fun Projects/credentials.json")
_GCAL_SCOPES = ["https://www.googleapis.com/auth/calendar"]


def _write_signal():
    _SIGNAL_FILE.write_text(json.dumps({"ts": datetime.utcnow().isoformat()}))


def _read_signal_ts() -> str:
    if _SIGNAL_FILE.exists():
        try:
            return json.loads(_SIGNAL_FILE.read_text()).get("ts", "")
        except Exception:
            pass
    return ""


@method_decorator(csrf_exempt, name="dispatch")
class SeleneRefreshView(View):
    """Selene POSTs here after a DB import or any action that changes data."""
    def post(self, request):
        _write_signal()
        return JsonResponse({"status": "ok", "ts": _read_signal_ts()})

    def get(self, request):
        """Dashboard JS polls this to check if a refresh is needed."""
        return JsonResponse({"ts": _read_signal_ts()})


class SeleneCalendarView(View):
    """Returns upcoming Google Calendar events as JSON for the dashboard widget."""
    def get(self, request):
        days = int(request.GET.get("days", 3))
        max_results = int(request.GET.get("max", 8))
        try:
            from google.oauth2.credentials import Credentials
            from google.auth.transport.requests import Request
            from googleapiclient.discovery import build

            if not _TOKEN_FILE.exists():
                return JsonResponse({"error": "Not authenticated. Run Selene first to complete OAuth."}, status=401)

            creds = Credentials.from_authorized_user_file(str(_TOKEN_FILE), _GCAL_SCOPES)
            if creds.expired and creds.refresh_token:
                creds.refresh(Request())
                _TOKEN_FILE.write_text(creds.to_json())

            service = build("calendar", "v3", credentials=creds)
            now = datetime.utcnow()
            time_min = now.strftime("%Y-%m-%dT%H:%M:%SZ")
            time_max = (now + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")

            result = service.events().list(
                calendarId="primary",
                timeMin=time_min,
                timeMax=time_max,
                maxResults=max_results,
                singleEvents=True,
                orderBy="startTime"
            ).execute()

            events = []
            for e in result.get("items", []):
                start_raw = e["start"].get("dateTime", e["start"].get("date", ""))
                # Parse for display
                try:
                    if "T" in start_raw:
                        from dateutil import parser as _dp
                        dt = _dp.parse(start_raw)
                        display_time = dt.strftime("%a %b %d · %I:%M %p")
                        time_short = dt.strftime("%I:%M %p").lstrip("0")
                        is_today = dt.date() == datetime.utcnow().date()
                    else:
                        display_time = start_raw
                        time_short = "All day"
                        is_today = start_raw == datetime.utcnow().strftime("%Y-%m-%d")
                except Exception:
                    display_time = start_raw
                    time_short = ""
                    is_today = False

                events.append({
                    "id": e["id"],
                    "title": e.get("summary", "(No title)"),
                    "start": start_raw,
                    "display_time": display_time,
                    "time_short": time_short,
                    "is_today": is_today,
                    "location": e.get("location", ""),
                    "description": e.get("description", "")[:100],
                })

            return JsonResponse({"events": events})

        except Exception as ex:
            return JsonResponse({"error": str(ex)}, status=500)
