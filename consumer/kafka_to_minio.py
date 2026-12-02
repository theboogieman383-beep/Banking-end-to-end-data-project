import boto3
from kafka import KafkaConsumer
import json
import pandas as pd
from datetime import datetime
import os
from pathlib import Path
import time
from dotenv import load_dotenv

# -----------------------------
# Load secrets from .env
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR.parent / "kafka-debezium" / ".env", override=False)

# Kafka consumer settings
database = os.getenv("MYSQL_DB", "banking_project")
topic_prefix = os.getenv("KAFKA_TOPIC_PREFIX", "banking_project")
topics = [
    f"{topic_prefix}.{database}.{table}"
    for table in ("customers", "accounts", "transactions")
]
consumer = KafkaConsumer(
    *topics,
    bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP", "localhost:29092").split(","),
    auto_offset_reset='earliest',
    enable_auto_commit=False,
    group_id=os.getenv("KAFKA_GROUP"),
)

print("Subscribed topics:", consumer.subscription())
print("Available topics:", consumer.topics())
# MinIO client
s3 = boto3.client(
    's3',
    endpoint_url=os.getenv("MINIO_ENDPOINT"),
    aws_access_key_id=os.getenv("MINIO_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("MINIO_SECRET_KEY")
)

bucket = os.getenv("MINIO_BUCKET")

# Create bucket if not exists
if bucket not in [b['Name'] for b in s3.list_buckets()['Buckets']]:
    s3.create_bucket(Bucket=bucket)

# Consume and write function
def write_to_minio(table_name, records):
    if not records:
        return
    df = pd.DataFrame(records)
    date_str = datetime.now().strftime('%Y-%m-%d')
    file_path = f'{table_name}_{date_str}.parquet'
    df.to_parquet(file_path, engine='fastparquet', index=False)
    s3_key = f'{table_name}/date={date_str}/{table_name}_{datetime.now().strftime("%H%M%S%f")}.parquet'
    s3.upload_file(file_path, bucket, s3_key)
    os.remove(file_path)
    print(f'Uploaded {len(records)} records to s3://{bucket}/{s3_key}')

# Batch consume
batch_size = 50
buffer = {
    topic: [] for topic in topics
}
flush_interval_seconds = 5
last_flush = time.monotonic()

print("Connected to Kafka. Listening for messages...")

while True:
    messages = consumer.poll(timeout_ms=1000)
    for topic_partition, topic_messages in messages.items():
        for message in topic_messages:
            if message.value is None:
                continue

            event = json.loads(message.value.decode("utf-8"))
            payload = event.get("payload", event)
            if payload is None:
                continue
            if not isinstance(payload, dict):
                raise ValueError(f"Unexpected Debezium event in topic {message.topic}")
            record = payload.get("after")

            print(
                f"RECEIVED: topic={message.topic}, "
                f"partition={message.partition}, offset={message.offset}"
            )
            if record:
                buffer[message.topic].append(record)

            if len(buffer[message.topic]) >= batch_size:
                write_to_minio(message.topic.split('.')[-1], buffer[message.topic])
                buffer[message.topic] = []

    if time.monotonic() - last_flush >= flush_interval_seconds:
        for topic, records in buffer.items():
            if records:
                write_to_minio(topic.split('.')[-1], records)
                buffer[topic] = []
        consumer.commit()
        last_flush = time.monotonic()
