import json

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from agents.state import InvestigationState

from agents.prompts import RAG_QUERY_PROMPT

from rag_system.models import llm

from rag_system.retriever import hybrid_retriever


async def rag_node(state: InvestigationState):

    intrusion = state["intrusion_event"]

    evidence = {
        "device_name": intrusion["device_name"],
        "device_ip": intrusion["device_ip"],
        "probability": intrusion["probability"],
        "features": intrusion["features"]
    }

    messages = [
        SystemMessage(
            content=RAG_QUERY_PROMPT
        ),
        HumanMessage(
            content=json.dumps(evidence, indent=2)
        )
    ]

    response = await llm.ainvoke(messages)

    query = response.content

    if not isinstance(query, str) or not query.strip():

        query = (
            "IoT MQTT abnormal network traffic "
            "investigation and mitigation"
        )

    query = query.strip()

    documents = await hybrid_retriever.retrieve(
        query
    )

    return {
        "retrieval_query": query,
        "retrieved_documents": documents
    }