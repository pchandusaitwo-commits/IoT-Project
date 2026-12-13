import json

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from agents.state import InvestigationState

from agents.schemas import InvestigationReport

from agents.prompts import INVESTIGATION_PROMPT

from rag_system.models import llm


investigation_llm = llm.with_structured_output(
    InvestigationReport
)


async def investigation_node(
    state: InvestigationState
):

    intrusion = state["intrusion_event"]

    device = state["device_information"]

    documents = state["retrieved_documents"]

    knowledge_context = [
        {
            "source": doc.metadata["source"],
            "chunk_id": doc.metadata["chunk_id"],
            "content": doc.page_content
        }
        for doc in documents
    ]

    investigation_input = {
        "intrusion_event": intrusion,
        "device_information": device,
        "cybersecurity_knowledge": knowledge_context
    }

    messages = [
        SystemMessage(
            content=INVESTIGATION_PROMPT
        ),
        HumanMessage(
            content=json.dumps(
                investigation_input,
                indent=2
            )
        )
    ]

    response = await investigation_llm.ainvoke(
        messages
    )

    report = response.model_dump(mode="json")

    valid_citations = {
        (
            doc.metadata["source"],
            doc.metadata["chunk_id"]
        )
        for doc in documents
    }

    report["citations"] = [
        citation
        for citation in report["citations"]
        if (
            citation["source"],
            citation["chunk_id"]
        ) in valid_citations
    ]

    return {
        "investigation_report": report
    }