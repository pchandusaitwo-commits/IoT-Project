from langgraph.graph import StateGraph, START, END

from agents.state import InvestigationState

from agents.device_agent import device_information_node

from agents.rag_agent import rag_node

from agents.investigation_agent import investigation_node


builder = StateGraph(InvestigationState)


builder.add_node(
    "device_information",
    device_information_node
)

builder.add_node(
    "rag_agent",
    rag_node
)

builder.add_node(
    "investigation",
    investigation_node
)


builder.add_edge(START, "device_information")

builder.add_edge(START, "rag_agent")


builder.add_edge(
    ["device_information", "rag_agent"],
    "investigation"
)


builder.add_edge("investigation", END)


investigation_graph = builder.compile()