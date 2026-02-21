
import json, os
import requests
from common.config import settings

def slack(text: str):
    if not settings.SLACK_WEBHOOK_URL:
        return False
    try:
        r = requests.post(settings.SLACK_WEBHOOK_URL, data=json.dumps({"text": text}), headers={"Content-Type":"application/json"}, timeout=10)
        return r.ok
    except Exception:
        return False
