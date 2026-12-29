#!/usr/bin/env bash
# Runs once when the PostgreSQL data volume is empty.
# Creates one write role for the generator and a separate read-only role for Airbyte.
set -Eeuo pipefail

: "${GENERATOR_PASSWORD:?GENERATOR_PASSWORD is required}"
: "${AIRBYTE_READER_PASSWORD:?AIRBYTE_READER_PASSWORD is required}"

psql -v ON_ERROR_STOP=1 \
  --username "$POSTGRES_USER" \
  --dbname postgres \
  -v generator_password="$GENERATOR_PASSWORD" \
  -v reader_password="$AIRBYTE_READER_PASSWORD" <<'EOSQL'
-- psql's :'variable' form quotes password values as SQL literals.
CREATE ROLE commerce_generator WITH LOGIN PASSWORD :'generator_password';
CREATE ROLE commerce_reader WITH LOGIN PASSWORD :'reader_password';

-- Separate databases preserve source ownership and independent connector configs.
CREATE DATABASE ecommerce OWNER commerce_generator;
CREATE DATABASE crm OWNER commerce_generator;
CREATE DATABASE erp OWNER commerce_generator;
EOSQL
