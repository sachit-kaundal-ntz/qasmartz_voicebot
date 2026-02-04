import requests

def trigger_vapi_call(phone: str, name: str):
    """
    Trigger VAPI outbound call using phone and name directly.
    """
    try:
        payload = {
            "assistantId": "6641a718-2ea4-48eb-85b2-601aedf53ecf",
            "phoneNumberId": "9fc8a43a-c3e1-406e-8600-5ce37927846f",
            "customer": {
                "number": phone,
                "name": name
            }
        }

        response = requests.post(
            "https://api.vapi.ai/call/phone",
            headers={
                "Authorization": "Bearer 30bad772-b517-440b-b174-683c4bf87d6e",
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=30
        )

        if response.status_code in [200, 201]:
            print(f"Call triggered successfully for {phone}")
        else:
            print(f"VAPI API error: {response.status_code}, {response.text}")

    except Exception as e:
        print(f"Error triggering call for {phone}: {e}")
