import json
import logging
import os
from datetime import datetime, timezone
from kafka import KafkaProducer
from kafka.errors import KafkaError

logger = logging.getLogger(__name__)
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
LOAN_EVENTS_TOPIC = "library.loan.events"

def publish_loan_event(event_type: str, payload: dict) -> dict:
    event = {
        "event_type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": payload,
    }
    try:
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            request_timeout_ms=1000,
        )
        producer.send(LOAN_EVENTS_TOPIC, value=event)
        producer.flush(timeout=1)
        producer.close()
        return {"broker": "apache-kafka", "status": "published", "event": event}
    except (KafkaError, Exception) as exc:
        logger.warning("Kafka unavailable (%s); logged locally: %s", exc, event)
        return {"broker": "local-fallback", "status": "logged", "event": event}
