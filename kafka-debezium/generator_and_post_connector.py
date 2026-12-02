import os
from pathlib import Path
import requests
from dotenv import load_dotenv

# -----------------------------
# Load environment variables
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

database = os.getenv("MYSQL_DB")
if not database:
    raise RuntimeError("MYSQL_DB must be set in kafka-debezium/.env")

topic_prefix = os.getenv("KAFKA_TOPIC_PREFIX", "banking_project")

# -----------------------------
# Build connector JSON in memory
# -----------------------------
# connector_config = {
#     "name": "postgres-connector",
#     "config": {
#         "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
#         "database.hostname": os.getenv("POSTGRES_HOST"),
#         "database.port": os.getenv("POSTGRES_PORT"),
#         "database.user": os.getenv("POSTGRES_USER"),
#         "database.password": os.getenv("POSTGRES_PASSWORD"),
#         "database.dbname": os.getenv("POSTGRES_DB"),
#         "topic.prefix": "banking_server",
#         "table.include.list": "public.customers,public.accounts,public.transactions",
#         "plugin.name": "pgoutput",
#         "slot.name": "banking_slot",
#         "publication.autocreate.mode": "filtered",
#         "tombstones.on.delete": "false",
#         "decimal.handling.mode": "double",
#     },
# }

connector_config = {
    "name": "mysql-connector",
    "config": {
        "connector.class": "io.debezium.connector.mysql.MySqlConnector",

        # Database connection details
        "database.hostname": os.getenv("MYSQL_HOST"),
        "database.port": os.getenv("MYSQL_PORT", "3306"),
        "database.user": os.getenv("MYSQL_USER"),
        "database.password": os.getenv("MYSQL_PASSWORD"),
        "database.include.list": database,

        # Kafka topic configuration
        "topic.prefix": topic_prefix,

        # Table filtering
        "table.include.list": ",".join(
            f"{database}.{table}"
            for table in ("customers", "accounts", "transactions")
        ),

        # MySQL CDC configuration
        "snapshot.mode": "initial",
        "schema.history.internal.kafka.bootstrap.servers": "kafka:9092",
        "schema.history.internal.kafka.topic": f"schema-changes.{topic_prefix}.{database}",

        # Data handling
        "tombstones.on.delete": "false",
        "decimal.handling.mode": "double",
        "database.server.id": "184054",
    },
}

# -----------------------------
# Send request to Debezium Connect
# -----------------------------
url = "http://localhost:8083/connectors"
headers = {"Content-Type": "application/json"}

response = requests.post(url, headers=headers, json=connector_config)
if response.status_code == 409:
    response = requests.put(
        f"{url}/{connector_config['name']}/config",
        headers=headers,
        json=connector_config["config"],
    )

# -----------------------------
# Debug/Output
# -----------------------------
if response.status_code == 201:
    print("Connector created successfully.")
elif response.status_code == 200:
    print("Connector configuration updated successfully.")
elif response.status_code == 409:
    print("⚠️ Connector already exists.")
else:
    print(f"❌ Failed to create connector ({response.status_code}): {response.text}")