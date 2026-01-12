from fastapi import APIRouter ,FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, timedelta
import os
import json
import httpx
from dotenv import load_dotenv
from datetime import datetime, timedelta
import pytz
import re
 
 
load_dotenv()
 
router = APIRouter(tags=["Vapi Route"])
 
class MeetingRequest(BaseModel):
    name: str
    email: EmailStr
    time: str        
    timezone: str    
 
 
async def get_google_access_token():
    url = "https://oauth2.googleapis.com/token"
    data = {
        "client_id": os.getenv("GOOGLE_CLIENT_ID"),
        "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
        "refresh_token": os.getenv("GOOGLE_REFRESH_TOKEN"),
        "grant_type": "refresh_token"
    }
 
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, data=data)
        token_data = resp.json()
 
        if "access_token" not in token_data:
            raise Exception(f"Failed to refresh token: {token_data}")
 
        return token_data["access_token"]
   
 
async def get_graph_access_token():
    url = f"https://login.microsoftonline.com/{os.getenv('AZURE_TENANT_ID')}/oauth2/v2.0/token"
 
    data = {
        "client_id": os.getenv("AZURE_CLIENT_ID"),
        "client_secret": os.getenv("AZURE_CLIENT_SECRET"),
        "scope": "https://graph.microsoft.com/.default",
        "grant_type": "client_credentials"
    }
 
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, data=data)
        token_data = resp.json()
 
 
 
        if "access_token" not in token_data:
            raise Exception(f"Failed to get token: {token_data}")
 
        return token_data["access_token"]
 
 
async def convert_time_for_google(name: str, email: str, time: str, timezone: str) -> dict:
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise HTTPException(
            status_code=500,
            detail="OpenAI API key not configured. Please set OPENAI_API_KEY"
        )
 
    current_datetime = datetime.now()
 
    prompt = f"""
Convert the following time to BOTH the user's timezone and UTC in RFC3339 format.
 
Current UTC datetime: {current_datetime}
User timezone: {timezone}
User's provided time: {time}
 
Return ONLY valid JSON in this exact format:
{{
    "user_timezone": "{timezone}",
    "user_time_original": "{time}",
    "user_time_google_format": "YYYY-MM-DDTHH:MM:SS+XX:XX",
    "utc_time": "YYYY-MM-DDTHH:MM:SSZ",
    "formatted_for_google": "YYYY-MM-DDTHH:MM:SSZ"
}}
"""
    print(prompt)
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {openai_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "gpt-4",
                    "messages": [
                        {"role": "system", "content": "You are a time conversion assistant. Respond in JSON only, no markdown."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.2
                },
                timeout=30.0
            )
 
        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"OpenAI API error: {response.text}"
            )
 
        result = response.json()
        content = result["choices"][0]["message"]["content"].strip()
 
     
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()
 
        time_data = json.loads(content)
 
        return {
            "name": name,
            "email": email,
            "user_timezone": time_data["user_timezone"],
            "user_time_original": time_data["user_time_original"],
            "user_time_google_format": time_data["user_time_google_format"],
            "utc_time": time_data["utc_time"],
            "formatted_for_google": time_data["formatted_for_google"]  # UTC
        }
 
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error converting time: {str(e)}"
        )
 
 
async def schedule_google_meet(
    name: str,
    email: str,
    start_time: str,
    duration_minutes: int = 60,
    subject: Optional[str] = None
) -> dict:
   
    access_token = await get_google_access_token()
    if not access_token:
        raise HTTPException(
            status_code=500,
            detail="Google Calendar access token not configured. Please set GOOGLE_CALENDAR_ACCESS_TOKEN"
        )
 
    if not subject:
        subject = f"Meeting with {name}"
 
 
    start_dt = datetime.fromisoformat(start_time.replace("Z", "+00:00"))
    end_dt = start_dt + timedelta(minutes=duration_minutes)
    end_time = end_dt.isoformat().replace("+00:00", "Z")
 
    meeting_payload = {
        "summary": subject,
        "description": f"Meeting scheduled with {name}",
        "start": {
            "dateTime": start_time
        },
        "end": {
            "dateTime": end_time
        },
        "attendees": [
            {"email": email, "displayName": name, "responseStatus": "needsAction"}
        ],
        "conferenceData": {
            "createRequest": {
                "requestId": f"meet-{datetime.now().timestamp()}",
                "conferenceSolutionKey": {"type": "hangoutsMeet"}
            }
        },
        "reminders": {"useDefault": True}
    }
   
 
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://www.googleapis.com/calendar/v3/calendars/primary/events?conferenceDataVersion=1&sendUpdates=none%22",
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Content-Type": "application/json"
                },
                json=meeting_payload,
                timeout=30.0
            )
 
        if response.status_code not in [200, 201]:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Google Calendar API error: {response.text}"
            )
 
        meeting_data = response.json()
 
       
        join_url = None
        if "conferenceData" in meeting_data:
            for entry in meeting_data["conferenceData"].get("entryPoints", []):
                if entry.get("entryPointType") == "video":
                    join_url = entry.get("uri")
                    break
        if not join_url:
            join_url = meeting_data.get("hangoutLink")
 
        return {
            "meeting_id": meeting_data.get("id"),
            "join_url": join_url,
            "subject": subject,
            "start_time": start_time,
            "end_time": end_time,
            "timezone": "UTC",
            "attendees": [{"name": name, "email": email}],
            "status": "scheduled",
            "html_link": meeting_data.get("htmlLink"),
            "ical_uid": meeting_data.get("iCalUID")
        }
 
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error scheduling Google Meet: {str(e)}"
        )
 
async def send_email_to_qa_smartz(meeting_details):
    access_token = await get_graph_access_token()
 
    sender = os.getenv("SENDER_EMAIL")
    url = f"https://graph.microsoft.com/v1.0/users/{sender}/sendMail"
 
    subject = f"Client Meeting Scheduled – {meeting_details['client_name']}"
 
    body_html = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
            <p>Dear Sales Team,</p>
 
            <p>A client meeting has been successfully scheduled. Please find the details below:</p>
 
            <table style="border-collapse: collapse;">
                <tr>
                    <td><strong>Client Name:</strong></td>
                    <td>{meeting_details['client_name']}</td>
                </tr>
                <tr>
                    <td><strong>Date:</strong></td>
                    <td>{meeting_details['meeting_date']}</td>
                </tr>
                <tr>
                    <td><strong>Time:</strong></td>
                    <td>{meeting_details['meeting_time']}  {meeting_details.get('timezone',' ')}</td>
                </tr>
<tr>
            <td><strong>Agenda:</strong></td>
            <td>
            SDR Recap and alignment of QASmartz Capabilities to Your Needs
            </td>
        </tr>
                <tr>
                    <td><strong>Meeting Link:</strong></td>
                    <td>
                        <a href="{meeting_details.get('meeting_link', '#')}">
                            Join Meeting
                        </a>
                    </td>
                </tr>
            </table>
 
            <p>Please ensure appropriate follow-up and preparation.</p>
 
            <p>
                Best regards,<br>
                <strong>QASmartz Automation</strong>
            </p>
        </body>
    </html>
    """
 
    message = {
        "message": {
            "subject": subject,
            "body": {
                "contentType": "HTML",
                "content": body_html
            },
            "toRecipients": [
                {"emailAddress": {"address": "sales@qasmartz.com"}}
                # {"emailAddress": {"address": "test@galj.com"}}
            ]
        },
        "saveToSentItems": True
    }
 
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            url,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            },
            json=message
        )
 
    print("\n=== GRAPH RESPONSE DEBUG ===")
    print("Status Code:", resp.status_code)
    print("Response Body:", resp.text)
    print("============================\n")
 
    return resp.status_code in [200, 202]
 
 
async def send_email_to_client(client_details, meeting_details):
    access_token = await get_graph_access_token()
 
    subject = f"Meeting Confirmed - (Date: {meeting_details['meeting_date']})"
    # timezone = meeting_details.get('timezone')
    # timezone_display = f"({timezone})" if timezone else ""
 
    html_body = f"""
    <html>
      <body style="font-family: Arial, sans-serif; color: #333;">
        <p>Dear {client_details['name']},</p>
 
        <p>Thank you for connecting with us and sharing your details.</p>
 
        <p>
          Your meeting has been successfully scheduled.
          Please find the details below:
        </p>
 
        <table style="border-collapse: collapse;">
          <tr>
            <td><b>Date:</b></td>
            <td>{meeting_details['meeting_date']}</td>
          </tr>
          <tr>
            <td><b>Time:</b></td>
            <td>{meeting_details['meeting_time']} {meeting_details.get('timezone',' ')}</td>
          </tr>
          <tr>
            <td><strong>Agenda:</strong></td>
            <td>
            SDR Recap and alignment of QASmartz Capabilities to Your Needs
            </td>
        </tr>
            <td><b>Meeting Link:</b></td>
            <td style="padding-left: 8px;">
              <a href="{meeting_details.get('meeting_link', '#')}">
                Join Meeting
              </a>
            </td>
          </tr>
        </table>
 
        <p>We look forward to speaking with you.</p>
 
        <p>
          If you have any questions or need to reschedule,
          please feel free to contact us at <b>sales@qasmartz.com</b>.
        </p>
 
        <p>
          Best regards,<br>
          <b>QASmartz Team</b><br>
        </p>
      </body>
    </html>
    """
 
    message = {
        "message": {
            "subject": subject,
            "body": {
                "contentType": "HTML",
                "content": html_body
            },
            "toRecipients": [
                {"emailAddress": {"address": client_details["email"]}}
            ]
        },
        "saveToSentItems": "true"
    }
 
    url = f"https://graph.microsoft.com/v1.0/users/{os.getenv('SENDER_EMAIL')}/sendMail"
 
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            url,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            },
            json=message
        )
 
    if resp.status_code in [200, 202]:
        print(f"✓ Email sent to {client_details['email']}")
        return True
 
    print("✗ Email send failed:", resp.text)
    return False
 
 
@router.post("/convert-and-schedule", response_model=dict)
async def convert_and_schedule_endpoint(
    request: MeetingRequest,
    duration_minutes: int = 60,
    subject: Optional[str] = None
):
    try:
   
        time_data = await convert_time_for_google(
            name=request.name,
            email=request.email,
            time=request.time,
            timezone=request.timezone
        )
 
 
        meeting_data = await schedule_google_meet(
            name=request.name,
            email=request.email,
            start_time=time_data["formatted_for_google"],
            duration_minutes=duration_minutes,
            subject=subject
        )
 
        meeting_date = time_data["user_time_google_format"].split("T")[0]
        print(meeting_date)
        # meeting_time = time_data["user_time_google_format"].split("T")[1]
        dt = datetime.fromisoformat(time_data["user_time_google_format"])
        meeting_time = f"{dt.strftime('%H:%M')} ({time_data['user_timezone']})"
 
        print(meeting_time)
 
        await send_email_to_qa_smartz({
            "client_name": request.name,
            "meeting_date": meeting_date,
            "meeting_time": meeting_time,
            "meeting_link": meeting_data.get("join_url")
        })
 
        await send_email_to_client(
            {"name": request.name, "email": request.email},
            {
                "meeting_date": meeting_date,
                "meeting_time": meeting_time,
                "meeting_link": meeting_data.get("join_url")
            }
        )
 
     
 
        return {
            "time_conversion": time_data,
            "meeting_details": meeting_data
        }
 
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error in combined operation: {str(e)}"
        )