import logging
import os

import click
import uvicorn

from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)
from starlette.applications import Starlette
from starlette.requests import Request
from a2a.server.context import ServerCallContext
from a2a.server.apps import CallContextBuilder

from dotenv import load_dotenv
from openai_agent import create_agent  # type: ignore[import-not-found]
from openai_agent_executor import (
    OpenAIAgentExecutor,  # type: ignore[import-untyped]
)

class NasikoCallContextBuilder(CallContextBuilder):
    """Custom context builder that extracts the Nasiko session ID from the JSON-RPC request."""
    def build(self, request: Request) -> ServerCallContext:
        context = ServerCallContext()
        try:
            # The body is already parsed and cached by JSONRPCApplication._handle_requests
            # so we can access it synchronously via the internal _json attribute.
            body = getattr(request, "_json", {})
            # In Nasiko, the JSON-RPC 'id' field carries the frontend session_id
            session_id = body.get('id')
            if session_id:
                context.state['session_id'] = session_id
                logging.info(f"Captured Nasiko Session ID: {session_id}")
        except Exception as e:
            logging.warning(f"Failed to extract session_id from request: {e}")
        return context


load_dotenv()

logging.basicConfig(level=logging.INFO)


@click.command()
@click.option('--host', 'host', default='localhost')
@click.option('--port', 'port', default=5000)
def main(host: str, port: int):
    # Verify an API key is set.
    if not os.getenv('OPENAI_API_KEY'):
        raise ValueError('OPENAI_API_KEY environment variable not set')

    skill = AgentSkill(
        id='hr_recruiter_agent',
        name='HR Recruiter Agent',
        description=(
            'An intelligent HR recruiting assistant that guides recruiters through '
            'the complete hiring pipeline: JD drafting, approval, posting to job boards, '
            'resume analysis & scoring, shortlisting the top 5 candidates, and scheduling interviews.'
        ),
        tags=['hr', 'recruiting', 'hiring', 'job-description', 'resume', 'interview'],
        examples=[
            'I need to hire a Senior Backend Developer with 5+ years of Python experience.',
            'Here is a resume for the open role, please analyze it.',
            'Show me the top 5 candidates and schedule interviews.',
            'Draft a job description for a Product Manager role.',
        ],
    )

    # AgentCard for OpenAI-based agent
    agent_card = AgentCard(
        name='HR Recruiter Agent – TalentFlow AI',
        description=(
            'An intelligent HR recruiting assistant that guides recruiters through '
            'the complete hiring pipeline: JD drafting, approval, posting to job boards, '
            'resume analysis & scoring, shortlisting the top 5 candidates, and scheduling '
            'interviews – all powered by AI.'
        ),
        url=f'http://{host}:{port}/',
        version='1.0.0',
        default_input_modes=['text'],
        default_output_modes=['text'],
        capabilities=AgentCapabilities(streaming=True),
        skills=[skill],
    )

    # Create OpenAI agent
    agent_data = create_agent()

    agent_executor = OpenAIAgentExecutor(
        card=agent_card,
        tools=agent_data['tools'],
        api_key=os.getenv('OPENAI_API_KEY'),
        system_prompt=agent_data['system_prompt'],
    )

    request_handler = DefaultRequestHandler(
        agent_executor=agent_executor, task_store=InMemoryTaskStore()
    )

    a2a_app = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler,
        context_builder=NasikoCallContextBuilder()
    )
    routes = a2a_app.routes()

    app = Starlette(routes=routes)

    uvicorn.run(app, host=host, port=port)


if __name__ == '__main__':
    main()
