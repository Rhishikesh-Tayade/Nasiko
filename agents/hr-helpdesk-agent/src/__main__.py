import logging
import os
import click
import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request

from a2a.server.apps import A2AStarletteApplication, CallContextBuilder
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.server.context import ServerCallContext
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)
from dotenv import load_dotenv
from agent import Agent

load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("hr-helpdesk")

class NasikoCallContextBuilder(CallContextBuilder):
    """Custom context builder that extracts the Nasiko session ID from the JSON-RPC request."""
    def build(self, request: Request) -> ServerCallContext:
        context = ServerCallContext()
        try:
            # Body is already parsed and cached by JSONRPCApplication
            body = getattr(request, "_json", {})
            session_id = body.get('id')
            if session_id:
                context.state['session_id'] = session_id
                logger.info(f"Captured Nasiko Session ID: {session_id}")
        except Exception as e:
            logger.warning(f"Failed to extract session_id from request: {e}")
        return context

@click.command()
@click.option("--host", default="0.0.0.0", help="Host to bind to")
@click.option("--port", default=5000, help="Port to listen on")
def main(host: str, port: int):
    # Verify API key
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEY environment variable not set")

    skill = AgentSkill(
        id="hr_helpdesk_skill",
        name="HR Help Desk",
        description="Answers questions about NovaTech Solutions company info and policies.",
        tags=["hr", "helpdesk", "company-info", "policies"],
        examples=[
            "What is NovaTech's remote work policy?",
            "Who do I contact for IT support?",
            "Tell me about the company's mission.",
        ],
    )

    agent_card = AgentCard(
        name="NovaTech HR Help Desk Agent",
        description="AI-powered help desk for NovaTech Solutions — answers queries about the company.",
        url=f"http://{host}:{port}/",
        version="1.0.0",
        default_input_modes=["text"],
        default_output_modes=["text"],
        capabilities=AgentCapabilities(streaming=True),
        skills=[skill],
    )

    # Initialize the agent executor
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

    logger.info(f"Starting {agent_card.name} on {host}:{port}")
    uvicorn.run(app, host=host, port=port)

if __name__ == "__main__":
    main()
