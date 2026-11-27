from langchain_core.messages import SystemMessage

from agentic.llm import get_llm
from agentic.prompts import SYSTEM_PROMPT
from agentic.state import AgentState
from agentic.tools import TOOLS


def agent_node(state: AgentState) -> dict:
    llm = get_llm().bind_tools(TOOLS)
    response = llm.invoke([SystemMessage(SYSTEM_PROMPT), *state["messages"]])
    return {"messages": [response]}
