# HR Recruiter Agent – TalentFlow AI

An A2A-compatible HR recruiter agent built on the Nasiko platform. Guides recruiters through the **complete hiring pipeline** using AI.

## Pipeline

1. **JD Drafting** – Describe the role and the agent generates a professional Job Description.
2. **Approval** – Review and approve (or request edits to) the JD.
3. **Posting** – Approved JD is posted to the application form.
4. **Resume Analysis** – Paste candidate resumes; the agent extracts data and scores each candidate (0-100) against the JD.
5. **Shortlisting** – All candidates are ranked and the top 5 are selected.
6. **Interview Scheduling** – Interviews are scheduled for the shortlisted candidates with proposed time slots.

## Quick Start

```bash
# Build
docker build -t hr-recruiter-agent .

# Run
docker run -p 5000:5000 -e OPENAI_API_KEY=your_key hr-recruiter-agent
```

## Test

```bash
curl -X POST http://localhost:5000/ \
-H "Content-Type: application/json" \
-d '{
  "jsonrpc": "2.0",
  "id": "test-1",
  "method": "message/send",
  "params": {
    "message": {
      "role": "user",
      "parts": [{"kind": "text", "text": "I need to hire a Senior Backend Developer with 5+ years of Python experience."}]
    }
  }
}'
```

## Structure

- `src/tools.py` – Six HR pipeline tools (generate_jd, post_jd_to_form, parse_resume, score_candidate, rank_and_shortlist, schedule_interview)
- `src/agent.py` – Agent class with TalentFlow AI system prompt
- `src/__main__.py` – A2A JSON-RPC FastAPI server
- `src/models.py` – Pydantic data models
- `AgentCard.json` – Agent metadata
- `Dockerfile` / `docker-compose.yml` – Container config
