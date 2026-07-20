from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class KnowledgeDocument:
    document_id: str
    title: str
    source_org: str
    document_type: str
    version: str
    effective_date: str | None
    superseded_by: str | None
    copyright_status: str
    storage_uri: str | None


@dataclass(frozen=True, slots=True)
class KnowledgeChunk:
    chunk_id: str
    document_id: str
    text: str
    heading_path: tuple[str, ...]
    page_start: int | None
    page_end: int | None
    rule_tags: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class RetrievalHit:
    chunk_id: str
    score: float
    retrieval_method: str
    citation_label: str
    text: str
