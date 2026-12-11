import json
import os
import boto3
from botocore.exceptions import BotoCoreError, ClientError

AWS_ENDPOINT_URL = os.getenv("AWS_ENDPOINT_URL", "http://localhost:4566")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
SQS_QUEUE_NAME = "library-overdue-alerts"

def _get_client(service_name: str):
    return boto3.client(
        service_name,
        endpoint_url=AWS_ENDPOINT_URL,
        region_name=AWS_REGION,
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "test"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "test"),
    )

def queue_overdue_alert(loan_id: int, member_id: int, book_id: int) -> dict:
    message = {"loan_id": loan_id, "member_id": member_id, "book_id": book_id}
    try:
        sqs = _get_client("sqs")
        queue_url = sqs.create_queue(QueueName=SQS_QUEUE_NAME)["QueueUrl"]
        res = sqs.send_message(QueueUrl=queue_url, MessageBody=json.dumps(message))
        return {"service": "aws-sqs", "status": "queued", "message_id": res.get("MessageId")}
    except (BotoCoreError, ClientError, Exception) as exc:
        return {"service": "aws-sqs-fallback", "status": "simulated", "detail": str(exc), "payload": message}
