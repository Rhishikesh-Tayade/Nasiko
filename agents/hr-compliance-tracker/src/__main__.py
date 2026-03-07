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
from dotenv import load_dotenv
from starlette.applications import Starlette
from starlette.requests import Request
from a2a.server.context import ServerCallContext
from a2a.server.apps import CallContextBuilder
from agent import Agent

class NasikoCallContextBuilder(CallContextBuilder):
    """Custom context builder that extracts the Nasiko session ID from the JSON-RPC request."""
    def build(self, request: Request) -> ServerCallContext:
        context = ServerCallContext()
        try:
            # The body is already parsed and cached by JSONRPCApplication
            body = getattr(request, "_json", {})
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
        id='hr_compliance_tracker_skill',
        name='HR Compliance Tracking',
        description=(
            'Monitors employee mandatory training, sends automated reminders, '
            'and handles manager escalations for overdue items.'
        ),
        tags=['hr', 'compliance', 'training', 'reminders', 'audit'],
        examples=[
            "Who is currently non-compliant with their training?",
            "Send reminders to all employees who are overdue.",
            "Escalate severely overdue training to the appropriate managers.",
            "Show me the overall completion statistics for compliance training.",
        ],
    )

    # AgentCard for standard A2A agent
    agent_card = AgentCard(
        name='HR Compliance Tracker',
        description=(
            'Intelligent HR assistant that automates training compliance tracking. '
            'It monitors employee progress, sends personalized reminders, and '
            'escalates severely overdue tasks to managers to ensure 100% '
            'organizational compliance. Built with LangGraph.'
        ),
        url=f'http://{host}:{port}/',
        version='1.0.0',
        default_input_modes=['text'],
        default_output_modes=['text'],
        capabilities=AgentCapabilities(streaming=True),
        skills=[skill],
    )

    # Initialize the new LangGraph agent
    agent_executor = Agent(card=agent_card)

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

    logging.info(f"Starting {agent_card.name} on {host}:{port}")
    uvicorn.run(app, host=host, port=port)


if __name__ == '__main__':
    main()
