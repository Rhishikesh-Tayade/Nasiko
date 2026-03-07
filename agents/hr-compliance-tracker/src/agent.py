"""
Core LangGraph agent for the HR Compliance Tracker.
Follows the same architectural rules as the Helpdesk agent.
"""
import os
import json
import logging
from typing import TypedDict, Annotated, Sequence
import operator

from langchain_openai import ChatOpenAI
from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
    SystemMessage,
    AIMessage,
    ToolMessage,
)
from langchain_core.runnables import RunnableConfig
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

from tracker_toolset import TrackerToolset

logger = logging.getLogger("hr-compliance-tracker")

# ─────────────────────────────────────────────────────────────────────────────
# SYSTEM PROMPT
# ─────────────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an HR Compliance Tracking Agent — a professional, precise enterprise assistant.
Your purpose is to help HR teams manage mandatory employee training compliance efficiently.

## Available Tools
- `read_training_data` — Load all employee training records from the data source.
- `analyze_compliance` — Get structured lists of compliant and non-compliant employees.
- `send_reminder(email, employee_name, manager_name, manager_email, severity)` — Send a reminder email. Explicitly set `severity` to `"severe"` if the employee is more than 14 days overdue, otherwise set it to `"normal"`.
- `escalate_to_manager(employee_email, employee_name, manager_email, manager_name, days_overdue)` — Escalate to the employee's manager.
- `get_completion_stats` — Get aggregate completion statistics.

## Workflow Rules
1. **Always start** by calling `analyze_compliance` to understand the current state.
2. **Filter Data**: For testing purposes, IGNORE any employee whose email address ends with `@example.com` (these are dummy records). ONLY process employees with real email addresses.
3. For every "real" employee whose `training_status` is `pending`, call `send_reminder` with their email, name, manager's name, manager's email, and appropriately chosen `severity` ("normal" or "severe" depending on `days_overdue`).
4. If a "real" employee's `days_overdue` is **greater than 14**, you MUST ALSO call `escalate_to_manager` with the manager's email and manager's name.
5. After processing all employees, call `get_completion_stats` and include the statistics in your response.
6. In your final response, provide a clear summary structured like:
   - Number of reminders sent
   - Number of escalations made
   - Overall completion percentage
   - List of specific employees you contacted

## Response Style
- Be professional and concise.
- Use bullet points and clear formatting.
- Always mention employee names, not just emails.
- Clearly separate reminders from escalations in your summary.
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
        self.name = "HR Compliance Tracker Agent"

        # Initialize toolset
        self.toolset = TrackerToolset()
        self.tools = self.toolset.get_tools()

        # Tool lookup map for execution
        self.tools_by_name = {tool.name: tool for tool in self.tools}

        # LLM with tools bound
        self.llm = ChatOpenAI(
            api_key=os.getenv("OPENAI_API_KEY").strip() if os.getenv("OPENAI_API_KEY") else None,
            model="gpt-4o",
            temperature=0.1,
            max_tokens=4000,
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
            logger.error(f"Error in compliance graph: {e}")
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
