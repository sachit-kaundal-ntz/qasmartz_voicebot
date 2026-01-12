from src.utils.logger import log_info
import aiohttp
import asyncio
from src.database.database import SessionLocal
from src.models.models import CallRecord
 
async def handle_single_contact(
    session: aiohttp.ClientSession,
    contact: dict,
    csv_process_id: int
):
    try:
        payload = {
            "assistantId": "6641a718-2ea4-48eb-85b2-601aedf53ecf",
            "phoneNumberId": "9fc8a43a-c3e1-406e-8600-5ce37927846f",
            "customer": {
                "number": contact["phone_number"],
                "name": contact["name"]
            },
            "assistantOverrides": {
                "variableValues": contact
            }
        }
 
        async with session.post(
            "https://api.vapi.ai/call",
            json=payload,
            headers={
                "Authorization": "Bearer 30bad772-b517-440b-b174-683c4bf87d6e",
                "Content-Type": "application/json"
            }
        ) as response:
            data = await response.json()
            call_id = data.get("id")
 
            if not call_id:
                log_info(f"Failed to initiate call: {data}")
                return
 
        await monitor_call_and_save(
            session=session,
            call_id=call_id,
            contact=contact,
            csv_process_id=csv_process_id
        )
 
    except Exception as e:
        log_info(f"Call error for {contact['phone_number']}: {e}")
 
 
async def monitor_call_and_save(
    session: aiohttp.ClientSession,
    call_id: str,
    contact: dict,
    csv_process_id: int
):
    print("monitor")
    POLL_INTERVAL = 5     # seconds
    elapsed = 0
 
    was_answered = False
    recording_url = None
    summary = None
 
    while True:
        await asyncio.sleep(POLL_INTERVAL)
        elapsed += POLL_INTERVAL
 
        async with session.get(
            f"https://api.vapi.ai/call/{call_id}",
            headers={
                "Authorization": "Bearer 30bad772-b517-440b-b174-683c4bf87d6e"
            }
        ) as resp:
            if resp.status != 200:
                continue
 
            data = await resp.json()
            status = data.get("status")
 
            if status == "in-progress":
                was_answered = True
 
            if status == "ended":
                recording_url = data.get("recordingUrl")
                summary = data.get("summary")
                break
 
    # 🔹 Save result (SYNC DB, short-lived)
    db = SessionLocal()
    try:
        record = CallRecord(
            call_id=call_id,
            csv_process_id=csv_process_id,
            name=contact.get("name"),
            phone_number=contact.get("phone_number"),
            email=contact.get("email"),
            was_answered=was_answered,
            recording_url=recording_url,
            summary=summary,
            status="completed" if was_answered else "unanswered"
        )
        db.add(record)
        db.commit()
    finally:
        db.close()