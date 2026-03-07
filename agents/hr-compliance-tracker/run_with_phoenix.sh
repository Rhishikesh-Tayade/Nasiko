#!/bin/bash
# Note: Phoenix tracing will automatically pick up A2A OpenAIAgentExecutor
export PHOENIX_CLIENT_HEADERS="api_key=not-needed"
export PHOENIX_COLLECTOR_ENDPOINT="http://localhost:6006"

# Load the root env file for the OPENAI_API_KEY
set -a
source ../../.nasiko-local.env
set +a

# Run the agent locally without docker for quick iteration
python -m uvicorn src.__main__:app --host 0.0.0.0 --port 5000 --reload
