from typing import TypedDict

from langchain_core.documents import Document


class InvestigationState(TypedDict, total=False):

    event_id: int

    intrusion_event: dict

    device_information: dict

    retrieval_query: str

    retrieved_documents: list[Document]

    investigation_report: dict