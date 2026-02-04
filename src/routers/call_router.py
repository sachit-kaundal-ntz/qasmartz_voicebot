# from fastapi import APIRouter, Request
# import asyncio
# from datetime import datetime, timedelta
# import pytz
# from src.service.call_service import trigger_vapi_call
 
# router = APIRouter()
 
 
# @router.post("/vapi-webhook")
# async def vapi_webhook(request: Request):
#     """
#     Webhook handler for VAPI tool execution events.
#     Schedules callback when user requests one through the call_schedule tool.
#     """
#     payload = await request.json()
#     print("Received VAPI webhook payload:", payload)
   
#     # Get event type
#     event = payload.get("message", {}).get("type")
   
#     # We only care about tool-calls events
#     if event != "tool-calls":
#         return {"result": "Event ignored"}
   
#     # Extract tool call information
#     tool_calls = payload.get("message", {}).get("toolCalls", [])
   
#     if not tool_calls:
#         return {"result": "No tool calls found"}
   
#     # Process each tool call
#     for tool_call in tool_calls:
#         function = tool_call.get("function", {})
#         tool_name = function.get("name")
       
#         # Check if it's our call_schedule tool
#         if tool_name == "call_schedule":
#             arguments = function.get("arguments", {})
           
#             phone_number = arguments.get("phone_number")
#             user_name = arguments.get("name", "")
#             delay_minutes = arguments.get("time")  # Time in minutes
           
#             # Validate required fields
#             if not phone_number or not delay_minutes:
#                 return {
#                     "result": "Missing required fields (phone_number or time)"
#                 }
           
#             # Schedule the callback
#             await schedule_delayed_call(phone_number, user_name, delay_minutes)
           
#             return {
#                 "result": f"Call scheduled for {user_name or phone_number} after {delay_minutes} minutes"
#             }
   
#     return {"result": "No call_schedule tool found"}
 
 
# async def schedule_delayed_call(phone: str, name: str, delay_minutes: int):
#     """
#     Schedules a delayed callback to the user.
   
#     Args:
#         phone: User's phone number
#         name: User's name (optional)
#         delay_minutes: Delay in minutes before making the call
#     """
#     # Get current time in IST
#     timezone = pytz.timezone("Asia/Kolkata")
#     now = datetime.now(timezone)
   
#     # Calculate callback time
#     call_time = now + timedelta(minutes=delay_minutes)
#     delay_seconds = (call_time - now).total_seconds()
   
#     # Don't schedule if time is in the past
#     if delay_seconds <= 0:
#         return
   
#     # Create async task for delayed callback
#     async def delayed_task():
#         await asyncio.sleep(delay_seconds)
#         await trigger_vapi_call(phone, name)
   
#     # Schedule the task
#     asyncio.create_task(delayed_task())
   
#     print(f"✅ Scheduled call for {name or phone} at {call_time.strftime('%Y-%m-%d %H:%M:%S IST')}")
 
 

 