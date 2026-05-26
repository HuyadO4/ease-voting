import requests
import json

def send_email_via_mailtrap(api_key, sender_email, recipient_email, subject, body):
    url = "https://api.mailtrap.io/v1/inboxes/YOUR_INBOX_ID/messages"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "from": sender_email,
        "to": recipient_email,
        "subject": subject,
        "text": body,
    }
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload))
        response.raise_for_status()
        return response.json()  # Return the API response for further debugging
    except requests.exceptions.RequestException as e:
        print(f"An error occurred: {e}")
        return None
