# Banking End-to-End CDC and Snowflake Analytics Pipeline

A hands-on data engineering project that simulates banking customers, accounts, and transactions, captures database changes with Debezium, streams events through Apache Kafka, stores Parquet batches in MinIO, orchestrates warehouse loading with Apache Airflow, and transforms the data in Snowflake using dbt.

## Architecture

```mermaid
flowchart LR
    A[Python + Faker] --> B[(MySQL)]
    B --> C[Debezium / Kafka Connect]
    C --> D[Apache Kafka]
    D --> E[Python consumer]
    E --> F[Parquet in MinIO]
    F --> G[Apache Airflow]
    G --> H[(Snowflake RAW)]
    H --> I[dbt staging, snapshots and marts]
```

## Technology stack

Python, Faker, MySQL, Debezium, Kafka Connect, Apache Kafka, ZooKeeper, kafka-python, Pandas, Fastparquet, Parquet, MinIO, Boto3, Apache Airflow, Docker Compose, Snowflake Connector for Python, dbt Core, dbt-snowflake, SQL and Jinja. PostgreSQL 15 is also present in the supplied Compose file for local service state.

## Main components

- `data-generator/`: creates synthetic customers, accounts and transactions.
- `kafka-debezium/`: registers the MySQL CDC connector with Kafka Connect.
- `consumer/`: consumes Debezium events, writes Parquet batches and uploads them to MinIO.
- `docker/dags/`: Airflow DAG that downloads MinIO objects and loads Snowflake tables.
- `banking_dbt/`: active dbt project with staging models, snapshots, dimensions and an incremental transaction fact.
- `banking_e2e_dbt/`: secondary starter dbt scaffold retained from the supplied project.

## Run overview

1. Configure each local `.env` from its corresponding `.env.example`.
2. Configure a local dbt profile named `banking_e2e_dbt` outside version control.
3. Start available services with `docker compose up -d --build`.
4. Register the connector, run the generator and start the Python Kafka consumer.
5. Enable the `minio_to_snowflake_banking` Airflow DAG, then run `dbt debug`, `dbt run` and `dbt test` from `banking_dbt/`.

## Known setup caveat

The generator, source schema and Debezium connector are MySQL-specific, but the supplied Docker Compose file starts PostgreSQL and does not define a MySQL service. The Compose dependency list also ties Kafka Connect to PostgreSQL. Provision MySQL or consistently adapt the source, connector and Compose configuration before expecting the full pipeline to run. The local execution sequence has not been validated against your databases or Snowflake account.

## Security

Real credentials, populated `.env` files, private dbt profiles, virtual environments, local database/object-store state, logs and generated dbt output are excluded. Use blank example templates and keep actual secrets in ignored local files. Rotate any credential that may have been committed in an earlier history. See [SECURITY.md](SECURITY.md).
