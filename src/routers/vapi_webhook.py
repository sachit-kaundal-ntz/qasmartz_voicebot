# from fastapi import APIRouter, Request
# from datetime import datetime, timedelta
# import pytz
# from src.utils.scheduler import scheduler
# from src.routers.vapi_call import trigger_vapi_call

# router = APIRouter()


# import json

# @router.post("/vapi-webhook")
# async def vapi_webhook(request: Request):
#     payload = await request.json()
#     # print("VAPI PAYLOAD:", payload)

#     message = payload.get("message", {})
#     tool_calls = message.get("toolCalls", [])

#     results = []

#     for tool_call in tool_calls:
#         tool_call_id = tool_call["id"]
#         function = tool_call["function"]
#         name = function["name"]

#         if name != "call_back":
#             continue

  
#         raw_args = function.get("arguments", "{}")
#         args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
#         delay = int(args.get("delayMinutes", 0))

        
#         customer = (
#             payload.get("call", {}).get("customer") or
#             payload.get("message", {}).get("call", {}).get("customer") or
#             payload.get("customer", {})
#         )

#         phone = customer.get("number")
#         name = customer.get("name", "Customer")

#         print("Parsed phone:", phone)
#         print("Parsed delay:", delay)


#         if phone and delay > 0:
#             # run_time = datetime.now() + timedelta(minutes=delay)
#             IST = pytz.timezone("Asia/Kolkata")
#             run_time = datetime.now(IST) + timedelta(minutes=delay)

#             print(
#                 f"📞 VAPI callback scheduled\n"
#                 f"   👉 Phone     : {phone}\n"
#                 f"   👉 Name      : {name}\n"
#                 f"   👉 Call Time : {run_time.strftime('%d-%m-%Y %I:%M:%S %p %Z')}\n"
#             )


#             print(f"Callback for {name} ({phone}) scheduled at {run_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
#             # scheduler.add_job(
#             #     func=trigger_vapi_call,
#             #     trigger="date",
#             #     run_date=run_time,
#             #     args=[phone,name],
#             #     id=f"callback_{phone}_{delay}",
#             #     replace_existing=True
#             # )
#             scheduler.add_job(
#                     func=trigger_vapi_call,
#                     trigger="date",
#                     run_date=run_time,
#                     args=[phone, name],
#                     id=f"callback_{phone}_{int(run_time.timestamp())}",
#                     replace_existing=True,
#                     misfire_grace_time=300
#                 )
            
#             print("Current jobs:", scheduler.get_jobs())


#         results.append({
#             "toolCallId": tool_call_id,
#             "result": {
#                 "status": "success",
#                 "message": f"Callback scheduled in {delay} minutes"
#             }
#         })

#     response = {"toolResults": results}
#     # print("RESPONSE TO VAPI:", response)
#     return response


from fastapi import APIRouter, Request, HTTPException
from datetime import datetime, timedelta
import pytz
import json

from src.utils.scheduler import scheduler
from src.routers.vapi_call import trigger_vapi_call

router = APIRouter()


@router.post("/vapi-webhook")
async def vapi_webhook(request: Request):
    """
    Handles VAPI tool calls for scheduling callbacks
    Supports:
      - call me after X minutes / hours
      - call me at a specific date & time (ex: tomorrow at 4 PM)
    """

    payload = await request.json()

    message = payload.get("message", {})
    tool_calls = message.get("toolCalls", [])
    print(tool_calls)
    results = []
    print("HI")
    for tool_call in tool_calls:
        tool_call_id = tool_call.get("id")
        function = tool_call.get("function", {})
        function_name = function.get("name")

        if function_name != "call_back":
            continue

        # -------------------------
        # Parse tool arguments
        # -------------------------
        raw_args = function.get("arguments", "{}")
        args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args

        timezone = args.get("timezone", "Asia/Kolkata")
        IST = pytz.timezone(timezone)
        now = datetime.now(IST)

        run_time = None

        # -------------------------
        # CASE 1: Relative scheduling (after X minutes)
        # -------------------------
        if "delayMinutes" in args:
            delay_minutes = int(args["delayMinutes"])
            run_time = now + timedelta(minutes=delay_minutes)

        # -------------------------
        # CASE 2: Absolute scheduling (date + time)
        # -------------------------
        elif "callDate" in args and "callTime" in args:
            try:
                run_time = IST.localize(
                    datetime.strptime(
                        f"{args['callDate']} {args['callTime']}",
                        "%Y-%m-%d %H:%M"
                    )
                )
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid date/time format. Use YYYY-MM-DD and HH:mm"
                )

        else:
            raise HTTPException(
                status_code=400,
                detail="Invalid scheduling parameters"
            )

        # -------------------------
        # Validate future time
        # -------------------------
        if run_time <= now:
            raise HTTPException(
                status_code=400,
                detail="Scheduled time must be in the future"
            )
        
        print(run_time)

        # -------------------------
        # Extract customer info
        # -------------------------
        customer = (
            payload.get("call", {}).get("customer")
            or message.get("call", {}).get("customer")
            or payload.get("customer", {})
            or {}
        )

        phone = customer.get("number")
        name = customer.get("name", "Customer")

        print(
            f"\n📞 CALLBACK SCHEDULED"
            f"\n   👉 Name      : {name}"
            f"\n   👉 Phone     : {phone}"
            f"\n   👉 Call Time : {run_time.strftime('%d-%m-%Y %I:%M:%S %p %Z')}\n"
        )

        if not phone:
            raise HTTPException(status_code=400, detail="Customer phone number missing")

        # -------------------------
        # Schedule callback
        # -------------------------
        scheduler.add_job(
            func=trigger_vapi_call,
            trigger="date",
            run_date=run_time,
            args=[phone, name],
            id=f"callback_{phone}_{int(run_time.timestamp())}",
            replace_existing=True,
            misfire_grace_time=300
        )

        # -------------------------
        # VAPI response
        # -------------------------
        results.append({
            "toolCallId": tool_call_id,
            "result": {
                "status": "success",
                "message": f"Callback scheduled at {run_time.strftime('%d-%m-%Y %I:%M %p %Z')}"
            }
        })
        print(results)

    return {"toolResults": results}
