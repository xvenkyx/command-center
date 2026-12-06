#!/bin/sh
# Creates the LiteLLM database if it does not exist yet. Safe to run repeatedly.
set -eu

if psql -tAc "SELECT 1 FROM pg_database WHERE datname = '${LITELLM_DB}'" | grep -q 1; then
  echo "database ${LITELLM_DB} already exists"
else
  psql -v ON_ERROR_STOP=1 -c "CREATE DATABASE \"${LITELLM_DB}\""
  echo "created database ${LITELLM_DB}"
fi
