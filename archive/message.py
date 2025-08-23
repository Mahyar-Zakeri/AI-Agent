import json
import requests
import logging

logger = logging.getLogger(__name__)
account_id = 2
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0IiwibmFtZSI6Ik5vdmluIEh1YiIsInR5cGUiOiJidXNpbmVzcyIsImlhdCI6MTc1NTg2NDY5NiwiZXhwIjoxNzg3NDAwNjk2fQ.Ya6VSw5mUnhk_a5aa4SJcM0o4NrEb52byBMaJ1ztFsk"


response = requests.post(
    "http://37.152.188.151/api/send-message/",
    data=json.dumps(
        {
            "account_id": account_id,
            "question": "<YOUR_QUESTION>",
            "sender": "<YOUR_NAME_USING_FOR_HISTORY>"
        }
    ),
    headers={
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": "Bearer " + token
    }
)

logger.warning(response.status_code)
logger.warning(response.json()['reply'])

