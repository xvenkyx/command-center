#!/bin/bash
# Runs once, on first start with an empty data volume.
# Enables pgvector in the app database and creates a separate database for n8n.
set -euo pipefail

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
  CREATE EXTENSION IF NOT EXISTS vector;
  SELECT 'CREATE DATABASE ${N8N_DB:-n8n}'
  WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${N8N_DB:-n8n}')\gexec
EOSQL
