from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from gearbox_cad_agent.domain.models import Evidence

_TOKEN = re.compile(r"[A-Za-z0-9_.+-]+|[\u3400-\u9fff]+|[\u3040-\u30ff]+")


def _tokens(text: str) -> list[str]:
    return [token.lower() for token in _TOKEN.findall(text)]


@dataclass(frozen=True, slots=True)
class _Document:
    document_id: str
    title: str
    path: Path
    text: str
    terms: Counter[str]


class LocalKnowledgeIndex:
    """Small, auditable lexical index for public project notes and rule summaries.

    It is intentionally dependency-free. Production deployments can replace it with
    Qdrant/BM25/reranking while keeping the Evidence contract unchanged.
    """

    def __init__(self, documents: tuple[_Document, ...]):
        self._documents = documents
        self._doc_frequency = Counter(
            term for document in documents for term in set(document.terms)
        )

    @classmethod
    def from_directory(cls, directory: Path) -> LocalKnowledgeIndex:
        documents: list[_Document] = []
        for path in sorted(directory.rglob("*.md")):
            text = path.read_text(encoding="utf-8")
            first_heading = next(
                (line.removeprefix("# ").strip() for line in text.splitlines() if line.startswith("# ")),
                path.stem,
            )
            documents.append(
                _Document(
                    document_id=path.relative_to(directory).as_posix(),
                    title=first_heading,
                    path=path,
                    text=text,
                    terms=Counter(_tokens(text)),
                )
            )
        return cls(tuple(documents))

    def search(self, query: str, top_k: int = 4) -> tuple[Evidence, ...]:
        query_terms = Counter(_tokens(query))
        n_docs = max(1, len(self._documents))
        scored: list[tuple[float, _Document]] = []
        for document in self._documents:
            length = max(1, sum(document.terms.values()))
            score = 0.0
            for term, query_count in query_terms.items():
                tf = document.terms.get(term, 0) / length
                idf = math.log((n_docs + 1) / (self._doc_frequency.get(term, 0) + 1)) + 1.0
                score += query_count * tf * idf
            if score > 0:
                scored.append((score, document))
        scored.sort(key=lambda item: item[0], reverse=True)
        return tuple(
            Evidence(
                evidence_id=f"local:{document.document_id}",
                source_type="project-knowledge",
                title=document.title,
                locator=document.path.as_posix(),
                version="repository-snapshot",
                excerpt=_best_excerpt(document.text, query_terms),
                license_note="Repository-authored summary; verify against authoritative standards.",
                score=score,
            )
            for score, document in scored[:top_k]
        )


def _best_excerpt(text: str, query_terms: Counter[str], limit: int = 280) -> str:
    paragraphs = [paragraph.strip() for paragraph in text.split("\n\n") if paragraph.strip()]
    if not paragraphs:
        return ""
    best = max(
        paragraphs,
        key=lambda paragraph: sum(_tokens(paragraph).count(term) for term in query_terms),
    )
    return best[:limit].replace("\n", " ")
