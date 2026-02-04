# import aiohttp
# import os
# from src.database.database import SessionLocal
# from src.models.models import ScheduledCall
 
 
# async def trigger_vapi_call(phone_number: str, name: str = ""):
#     """
#     Triggers a VAPI call directly with phone number and name.
#     Used for immediate callback scheduling without database storage.
   
#     Args:
#         phone_number: Customer's phone number
#         name: Customer's name (optional)
   
#     Returns:
#         bool: True if call was triggered successfully, False otherwise
#     """
#     try:
#         async with aiohttp.ClientSession() as session:
#             payload = {
#                 "assistantId": "6641a718-2ea4-48eb-85b2-601aedf53ecf",
#                 "phoneNumberId": "9fc8a43a-c3e1-406e-8600-5ce37927846f",
#                 "customer": {
#                     "number": phone_number,
#                     "name": name or "Customer"
#                 }
#             }
 
#             response = await session.post(
#                 "https://api.vapi.ai/call",
#                 headers={
#                     "Authorization": "Bearer 30bad772-b517-440b-b174-683c4bf87d6e",
#                     "Content-Type": "application/json"
#                 },
#                 json=payload
#             )
           
#             if response.status == 200 or response.status == 201:
#                 print(f"✅ VAPI call triggered successfully for {name or phone_number}")
#                 return True
#             else:
#                 print(f"❌ VAPI call failed with status {response.status}")
#                 return False
 
#     except Exception as e:
#         print(f"❌ Error triggering VAPI call: {str(e)}")
#         return False
 
 
# async def trigger_vapi_call_from_db(call_id: int):
#     """
#     Triggers a VAPI call from a scheduled call in the database.
#     Used for database-managed scheduled calls.
   
#     Args:
#         call_id: ID of the ScheduledCall record in the database
#     """
#     db = SessionLocal()
#     call = db.query(ScheduledCall).filter(ScheduledCall.id == call_id).first()
 
#     if not call or call.status != "PENDING":
#         db.close()
#         return
 
#     try:
#         async with aiohttp.ClientSession() as session:
#             payload = {
#                 "assistantId": "6641a718-2ea4-48eb-85b2-601aedf53ecf",
#                 "phoneNumberId": "9fc8a43a-c3e1-406e-8600-5ce37927846f",
#                 "customer": {
#                     "number": call.phone_number,
#                     "name": call.name or "Customer"
#                 }
#             }
 
#             response = await session.post(
#                 "https://api.vapi.ai/call",
#                 headers={
#                     "Authorization": "Bearer 30bad772-b517-440b-b174-683c4bf87d6e",
#                     "Content-Type": "application/json"
#                 },
#                 json=payload
#             )
           
#             if response.status == 200 or response.status == 201:
#                 call.status = "CALLED"
#                 print(f"✅ VAPI call triggered for scheduled call ID {call_id}")
#             else:
#                 call.status = "FAILED"
#                 print(f"❌ VAPI call failed for scheduled call ID {call_id}")
           
#             db.commit()
 
#     except Exception as e:
#         call.status = "FAILED"
#         db.commit()
#         print(f"❌ Error triggering scheduled call: {str(e)}")
 
#     finally:
#         db.close()
 

 