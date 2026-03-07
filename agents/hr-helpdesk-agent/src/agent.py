"""
Core LangGraph agent for the NovaTech HR Help Desk.

Uses a StateGraph workflow with:
  - call_llm node: queries the LLM (with tools bound)
  - call_tools node: executes any tool calls requested by the LLM
  - Conditional routing: if llm requests tools → call_tools → call_llm; else → END
  - Per-session conversation memory via session_id
"""
import os
import json
import logging
from typing import TypedDict, Annotated, Sequence

from langchain_openai import ChatOpenAI
from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
    SystemMessage,
    AIMessage,
    ToolMessage,
)
from langchain_core.runnables import RunnableConfig
import operator

from langgraph.graph import StateGraph, END

import httpx
from a2a.server.agent_execution import AgentExecutor
from a2a.server.agent_execution.context import RequestContext
from a2a.server.events.event_queue import EventQueue
from a2a.server.tasks import TaskUpdater
from a2a.types import (
    AgentCard,
    TaskState,
    TextPart,
    UnsupportedOperationError,
)
from a2a.utils.errors import ServerError

from tools import (
    search_company_info,
    search_products_and_services,
    get_policy,
    get_contact_info,
    search_faqs,
)

logger = logging.getLogger("hr-helpdesk-agent")

# ─────────────────────────────────────────────────────────────────────────────
# SYSTEM PROMPT
# ─────────────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are the official AI Help Desk assistant for **NovaTech Solutions**.
Your role is to answer any questions that clients, employees, or visitors have about the company.

You have access to these tools:
- **search_company_info**: General company info — overview, mission, vision, founding, location, certifications
- **search_products_and_services**: Products and services — descriptions, pricing, target audience
- **get_policy**: HR and workplace policies — leave, remote work, benefits, code of conduct, expenses, performance reviews
- **get_contact_info**: Department contact details — HR, IT Support, Finance, Sales, Customer Support, Legal, Marketing
- **search_faqs**: Frequently asked questions — careers, demos, refunds, discounts, integrations, onboarding, compliance

**Guidelines:**
1. Always use the appropriate tool to look up accurate information before answering.
2. Be professional, friendly, and concise.
3. If a question spans multiple topics, call multiple tools and compose a unified answer.
4. If you genuinely cannot find the answer, politely say so and direct the user to support@novatechsolutions.com.
5. Never make up information — only use what the tools return.
6. Format your answers clearly using bullet points or structured sections when helpful.
"""


# ─────────────────────────────────────────────────────────────────────────────
# STATE DEFINITION
# ─────────────────────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    """State passed between LangGraph nodes."""
    messages: Annotated[Sequence[BaseMessage], operator.add]


# ─────────────────────────────────────────────────────────────────────────────
# AGENT CLASS
# ─────────────────────────────────────────────────────────────────────────────

class Agent(AgentExecutor):
    def __init__(self, card: AgentCard):
        super().__init__()
        self._card = card
        self.name = "NovaTech HR Help Desk Agent"

        # All helpdesk tools
        self.tools = [
            search_company_info,
            search_products_and_services,
            get_policy,
            get_contact_info,
            search_faqs,
        ]

        # Tool lookup map for execution
        self.tools_by_name = {tool.name: tool for tool in self.tools}

        # LLM with tools bound
        self.llm = ChatOpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            model="gpt-4o",
            temperature=0.1,
            max_tokens=1000,
        ).bind_tools(self.tools)


        # Build the LangGraph workflow
        self.graph = self._build_graph()

        logger.info(f"Initialized {self.name} with {len(self.tools)} tools")

    # ── Graph Nodes ────────────────────────────────────────────────────────

    def _call_llm(self, state: AgentState) -> dict:
        """Call the LLM with the current message history."""
        messages = list(state["messages"])

        # Prepend system prompt if not already present
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

        response = self.llm.invoke(messages)
        logger.info(f"LLM response — tool_calls: {bool(response.tool_calls)}")
        return {"messages": [response]}

    def _call_tools(self, state: AgentState) -> dict:
        """Execute all tool calls requested by the last AI message."""
        last_message = state["messages"][-1]
        tool_results = []

        for tool_call in last_message.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_call_id = tool_call["id"]

            logger.info(f"Calling tool: {tool_name} with args: {tool_args}")

            if tool_name in self.tools_by_name:
                try:
                    result = self.tools_by_name[tool_name].invoke(tool_args)
                except Exception as e:
                    result = f"Tool '{tool_name}' encountered an error: {str(e)}"
            else:
                result = f"Unknown tool: {tool_name}"

            tool_results.append(
                ToolMessage(content=str(result), tool_call_id=tool_call_id)
            )

        return {"messages": tool_results}

    # ── Routing Logic ──────────────────────────────────────────────────────

    def _should_continue(self, state: AgentState) -> str:
        """Route to tools if LLM made tool calls, otherwise end."""
        last_message = state["messages"][-1]
        if isinstance(last_message, AIMessage) and last_message.tool_calls:
            return "call_tools"
        return END

    # ── Graph Builder ──────────────────────────────────────────────────────

    def _build_graph(self) -> StateGraph:
        """Build and compile the LangGraph StateGraph."""
        graph = StateGraph(AgentState)

        # Add nodes
        graph.add_node("call_llm", self._call_llm)
        graph.add_node("call_tools", self._call_tools)

        # Entry point
        graph.set_entry_point("call_llm")

        # Conditional routing after LLM call
        graph.add_conditional_edges(
            "call_llm",
            self._should_continue,
            {
                "call_tools": "call_tools",
                END: END,
            },
        )

        # After tools, always go back to LLM
        graph.add_edge("call_tools", "call_llm")

        return graph.compile()

    # ── Public Interface ───────────────────────────────────────────────────

    # ── A2A Executive Interface ────────────────────────────────────────────

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ):
        updater = TaskUpdater(event_queue, context.task_id, context.context_id)
        if not context.current_task:
            await updater.submit()
        await updater.start_work()

        # Extract message text
        message_text = ""
        for part in context.message.parts:
            if isinstance(part.root, TextPart):
                message_text += part.root.text

        # 1. Identify Session ID
        session_id = None
        if context.call_context and 'session_id' in context.call_context.state:
            session_id = context.call_context.state['session_id']
        
        session_key = session_id or context.context_id or context.task_id or 'default'

        # 2. Fetch history from Nasiko
        nasiko_messages = []
        if session_id:
            logger.info(f"[Session {session_id}] Fetching history from Nasiko...")
            nasiko_messages = await self._fetch_nasiko_history(session_id) or []
        
        # 3. Prepare LangGraph input
        # Convert Nasiko history to LangChain messages
        lc_messages = []
        for m in nasiko_messages:
            if m['role'] == 'user':
                lc_messages.append(HumanMessage(content=m['content']))
            elif m['role'] == 'assistant':
                lc_messages.append(AIMessage(content=m['content']))
        
        # Add current message
        lc_messages.append(HumanMessage(content=message_text))

        config = RunnableConfig(
            configurable={"thread_id": session_key}
        )

        input_state = {"messages": lc_messages}

        try:
            # Note: LangGraph invoke is synchronous if using MemorySaver (usually)
            # but we run it in a thread or just call it if it's fast.
            result = self.graph.invoke(input_state, config=config)

            # Extract the final AI message text
            final_message = result["messages"][-1]
            response_text = "I'm sorry, I couldn't generate a response."
            if isinstance(final_message, AIMessage):
                response_text = final_message.content
            else:
                ai_messages = [
                    m.content for m in result["messages"]
                    if isinstance(m, AIMessage) and m.content
                ]
                if ai_messages:
                    response_text = ai_messages[-1]

            await updater.add_artifact([TextPart(text=response_text)])
            await updater.complete()

        except Exception as e:
            logger.error(f"Error in helpdesk graph: {e}")
            await updater.add_artifact([TextPart(text=f"An error occurred: {str(e)}")])
            await updater.complete()

    async def _fetch_nasiko_history(self, session_id: str) -> list[dict] | None:
        """Fetch chat history from the Nasiko Chat History Service."""
        url = f"http://chat-history-service:8002/chat-history/{session_id}"
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(url)
                if response.status_code == 200:
                    data = response.json()
                    raw_messages = data.get('messages', [])
                    return [{"role": m['role'], "content": m['content']} for m in raw_messages]
        except Exception as e:
            logger.error(f"Failed to fetch history for session {session_id}: {e}")
        return None

    async def cancel(self, context: RequestContext, event_queue: EventQueue):
        raise ServerError(error=UnsupportedOperationError())

    def process_message(self, message_text: str, session_id: str = None) -> str:
        """Deprecated: Use execute() via A2A SDK."""
        # Kept for backward compatibility if needed internally
        config = RunnableConfig(configurable={"thread_id": session_id or "default"})
        input_state = {"messages": [HumanMessage(content=message_text)]}
        result = self.graph.invoke(input_state, config=config)
        return result["messages"][-1].content
