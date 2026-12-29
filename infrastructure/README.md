# Infrastructure

This directory contains local infrastructure configuration and infrastructure-as-code.

- `postgres/`: implemented Docker Compose service and initialization scripts for the three local operational source databases.
- Airflow Compose and other supporting infrastructure remain planned. Airbyte local deployment is expected to use `abctl`; it is not simply another service in the same Compose stack.
