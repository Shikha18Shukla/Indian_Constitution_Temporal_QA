"""Lightweight hybrid index over already date-eligible Article versions.

The constructor accepts only records selected by ``TemporalCorpus.select``.
It performs no disk writes. It can use System B's existing CPU embedding model plus
BM25/RRF; tests and inspection can use its lexical-only mode without model weights.
Each passage carries its version interval and source provenance into citations.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date
import hashlib
import math
import re

import numpy as np


DEFAULT_CHUNK_SIZE = 1800
DEFAULT_CHUNK_OVERLAP = 200
# Mirrors systems.static_index.SQLiteVectorIndex (asserted equal in tests) so
# the deployed temporal ranking is the same fusion measured offline.
RRF_K = 60
LEXICAL_RRF_WEIGHT = 4
COMPREHENSIVE_QUERY = re.compile(r"\b(all|complete|full|every|each|list|freedoms|clauses)\b", re.I)


@dataclass(frozen=True)
class TemporalEvidence:
    metadata: dict
    score: float
    article_match: bool = False
    dense_score: float | None = None
    dense_rank: int | None = None
    lexical_rank: int | None = None
    hybrid_score: float | None = None


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.casefold())


def _split_text(text: str, chunk_size: int, overlap: int) -> list[tuple[int, int]]:
    if chunk_size < 1 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size >= 1 and 0 <= overlap < chunk_size")
    spans = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            floor = start + chunk_size // 2
            boundary = max(text.rfind(". ", floor, end), text.rfind("; ", floor, end), text.rfind(" ", floor, end))
            if boundary > start:
                end = boundary + (1 if text[boundary] in ".;" else 0)
        spans.append((start, end))
        if end == len(text):
            break
        next_start = max(start + 1, end - overlap)
        next_space = text.find(" ", next_start, min(next_start + 80, end))
        start = next_space + 1 if next_space >= 0 else next_start
    return spans


class TemporalArticleIndex:
    """In-memory BM25 index whose contents are already filtered by date/status."""

    def __init__(
        self,
        eligible_versions: list[dict],
        reference_date: str,
        embedder=None,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        overlap: int = DEFAULT_CHUNK_OVERLAP,
    ):
        try:
            reference_day = date.fromisoformat(reference_date)
        except (TypeError, ValueError) as exc:
            raise ValueError("reference_date must be a valid YYYY-MM-DD date") from exc
        if reference_day.isoformat() != reference_date:
            raise ValueError("reference_date must use YYYY-MM-DD format")
        seen_provisions = set()
        for record in eligible_versions:
            if not isinstance(record, dict):
                raise ValueError("Temporal index refuses a non-object version record")
            version_id = record.get("version_id", "<missing version_id>")
            if record.get("verification_status") != "verified":
                raise ValueError(f"Temporal index refuses non-verified version {version_id}")
            try:
                start = date.fromisoformat(record["effective_from"])
                end = date.fromisoformat(record["effective_to"]) if record["effective_to"] is not None else None
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"Temporal index refuses invalid legal interval: {version_id}") from exc
            if start.isoformat() != record["effective_from"] or (
                end is not None and end.isoformat() != record["effective_to"]
            ) or (end is not None and end <= start):
                raise ValueError(f"Temporal index refuses invalid legal interval: {version_id}")
            if not (start <= reference_day and (end is None or reference_day < end)):
                raise ValueError(f"Temporal index refuses version outside reference date: {version_id}")
            provision_id = record.get("provision_id") or (
                f"article:{record['article_number']}" if record.get("article_number") else None
            )
            if not isinstance(provision_id, str) or not provision_id.strip():
                raise ValueError(f"Temporal index refuses version without a provision identifier: {version_id}")
            if provision_id in seen_provisions:
                raise ValueError(
                    f"Temporal index refuses multiple eligible versions for provision {provision_id}"
                )
            seen_provisions.add(provision_id)
            operation = record.get("operation_type")
            provision_status = record.get("provision_status")
            text = record.get("text")
            if provision_status == "in_force":
                if operation in {"not_in_force", "omitted"} or not isinstance(text, str) or not text.strip():
                    raise ValueError(f"Temporal index refuses invalid in_force text state: {version_id}")
            elif provision_status == "not_in_force":
                if operation != "not_in_force" or text is not None:
                    raise ValueError(f"Temporal index refuses invalid not_in_force state: {version_id}")
            elif provision_status == "omitted":
                if operation != "omitted" or text is not None:
                    raise ValueError(f"Temporal index refuses invalid omitted state: {version_id}")
            else:
                raise ValueError(f"Temporal index refuses unknown provision status: {version_id}")
            source_reference = record.get("source_reference")
            if not isinstance(source_reference, dict) or any(
                not isinstance(source_reference.get(key), str) or not source_reference[key].strip()
                for key in ("source_document", "page_or_locator")
            ):
                raise ValueError(f"Temporal index refuses missing source provenance: {version_id}")
            coverage = record.get("evidence_coverage")
            if not isinstance(coverage, dict) or not isinstance(coverage.get("verified_through"), str):
                raise ValueError(f"Temporal index refuses version without evidence coverage: {version_id}")
            try:
                verified_through = date.fromisoformat(coverage["verified_through"])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Temporal index refuses invalid evidence coverage: {version_id}") from exc
            if verified_through.isoformat() != coverage["verified_through"]:
                raise ValueError(f"Temporal index refuses invalid evidence coverage: {version_id}")
            if verified_through < start or (end is not None and verified_through >= end):
                raise ValueError(f"Temporal index refuses inconsistent evidence coverage: {version_id}")
            references = coverage.get("source_references")
            if not isinstance(references, list) or not references or any(
                not isinstance(ref, dict)
                or any(not isinstance(ref.get(key), str) or not ref[key].strip()
                       for key in ("source_document", "page_or_locator", "claim"))
                for ref in references
            ):
                raise ValueError(f"Temporal index refuses evidence coverage without provenance: {version_id}")
            if reference_day > verified_through:
                raise ValueError(f"Temporal index refuses version beyond evidence coverage: {version_id}")
        self.reference_date = reference_date
        self.eligible_version_ids = tuple(record["version_id"] for record in eligible_versions)
        self.chunks = []
        for record in eligible_versions:
            text = record.get("text")
            if record.get("provision_status") != "in_force" or not isinstance(text, str) or not text.strip():
                continue
            for start, end in _split_text(text, chunk_size, overlap):
                chunk_text = text[start:end]
                identity = f"{record['version_id']}\0{start}\0{end}\0{chunk_text}"
                chunk_id = "temporal-" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24]
                self.chunks.append({
                    "chunk_id": chunk_id,
                    "article_number": record.get("article_number"),
                    "provision_id": record.get("provision_id") or f"article:{record['article_number']}",
                    "provision_type": record.get("provision_type") or ("article" if record.get("article_number") else "provision"),
                    "version_id": record["version_id"],
                    "effective_from": record["effective_from"],
                    "effective_to": record["effective_to"],
                    "verification_status": record["verification_status"],
                    "evidence_coverage": record["evidence_coverage"],
                    "provision_status": record["provision_status"],
                    "operation_type": record["operation_type"],
                    "source_amendment": record["source_amendment"],
                    "source_section": record["source_section"],
                    "source_document": record["source_reference"]["source_document"],
                    "source_locator": record["source_reference"]["page_or_locator"],
                    "source_reference": record["source_reference"],
                    "text_offsets": [start, end],
                    "chunk_text": chunk_text,
                })
        self._tokens = [_tokenize(chunk["chunk_text"]) for chunk in self.chunks]
        self._frequencies = [Counter(tokens) for tokens in self._tokens]
        lengths = [len(tokens) for tokens in self._tokens]
        self._average_length = sum(lengths) / len(lengths) if lengths else 0.0
        self._lengths = lengths
        self.embedder = embedder
        self._vectors = None
        if self.chunks and embedder is not None:
            vectors = embedder.embed_documents([chunk["chunk_text"] for chunk in self.chunks])
            if len(vectors) != len(self.chunks):
                raise ValueError("Embedder returned a different number of vectors than temporal chunks")
            normalized = []
            for vector in vectors:
                value = np.asarray(vector, dtype=np.float32).reshape(-1)
                norm = float(np.linalg.norm(value))
                if not value.size or not np.isfinite(value).all() or norm == 0.0:
                    raise ValueError("Temporal embedding must contain finite, non-zero values")
                normalized.append(value / norm)
            self._vectors = np.vstack(normalized)

    @staticmethod
    def _unit_vector(vector):
        value = np.asarray(vector, dtype=np.float32).reshape(-1)
        norm = float(np.linalg.norm(value))
        if not value.size or not np.isfinite(value).all() or norm == 0.0:
            raise ValueError("Temporal query embedding must contain finite, non-zero values")
        return value / norm

    def _bm25_scores(self, question: str) -> list[float]:
        terms = set(_tokenize(question))
        if not terms or not self.chunks:
            return [0.0] * len(self.chunks)
        document_frequency = {
            term: sum(frequency.get(term, 0) > 0 for frequency in self._frequencies)
            for term in terms
        }
        average = self._average_length or 1.0
        scores = []
        for length, frequency in zip(self._lengths, self._frequencies):
            score = 0.0
            for term in terms:
                tf = frequency.get(term, 0)
                if not tf:
                    continue
                df = document_frequency[term]
                idf = math.log(1 + (len(self.chunks) - df + 0.5) / (df + 0.5))
                score += idf * tf * 2.5 / (tf + 1.5 * (0.25 + 0.75 * length / average))
            scores.append(score)
        return scores

    def search(
        self,
        question: str,
        top_k: int = 5,
        article_numbers: list[str] | None = None,
        provision_ids: list[str] | None = None,
    ) -> list[TemporalEvidence]:
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Search question must not be empty")
        if top_k < 1:
            raise ValueError("top_k must be at least 1")
        if not self.chunks:
            return []

        targets = {number.upper() for number in article_numbers} if article_numbers else None
        provision_targets = None
        if provision_ids:
            provision_targets = set()
            for provision_id in provision_ids:
                provision_targets.add(provision_id)
                parts = provision_id.split("/")
                for end in range(1, len(parts)):
                    provision_targets.add("/".join(parts[:end]))
        # Ranking is always computed over the date-eligible chunks (the
        # temporal filter ran in corpus.select before this index was built).
        # Exact provision/article matches form a priority tier at the head
        # of the ranking — they are never bypassed, but they no longer
        # short-circuit ranking or top-K: within the tier, chunks are
        # ordered by the same BM25 / dense / RRF fusion measured offline
        # (RRF K=60, lexical weight 4, as in systems.static_index).
        scores = self._bm25_scores(question)
        lexical_order = sorted(
            (index for index, score in enumerate(scores) if score > 0),
            key=lambda index: (-scores[index], self.chunks[index]["chunk_id"]),
        )
        lexical_ranks = {index: rank for rank, index in enumerate(lexical_order, start=1)}
        if self._vectors is not None:
            query_vector = self._unit_vector(self.embedder.embed_query(question))
            if query_vector.size != self._vectors.shape[1]:
                raise ValueError("Temporal query embedding dimension does not match indexed vectors")
            dense_scores = self._vectors @ query_vector
            dense_order = sorted(
                range(len(self.chunks)),
                key=lambda index: (-float(dense_scores[index]), self.chunks[index]["chunk_id"]),
            )
            dense_ranks = {index: rank for rank, index in enumerate(dense_order, start=1)}
            hybrid_scores = {
                index: 1 / (RRF_K + dense_ranks[index])
                + (LEXICAL_RRF_WEIGHT / (RRF_K + lexical_ranks[index]) if index in lexical_ranks else 0)
                for index in range(len(self.chunks))
            }
            ranked = sorted(range(len(self.chunks)), key=lambda index: (-hybrid_scores[index], self.chunks[index]["chunk_id"]))
        else:
            dense_scores = None
            dense_ranks = {}
            hybrid_scores = {index: scores[index] for index in range(len(self.chunks))}
            tail = [
                index for index in range(len(self.chunks)) if index not in lexical_ranks
            ]
            tail.sort(key=lambda index: (
                self.chunks[index]["provision_id"], self.chunks[index]["effective_from"],
                self.chunks[index]["text_offsets"][0], self.chunks[index]["chunk_id"],
            ))
            ranked = [*lexical_order, *tail]

        def _is_tier(index: int) -> bool:
            chunk = self.chunks[index]
            if provision_targets and chunk["provision_id"] in provision_targets:
                return True
            return bool(targets and (chunk.get("article_number") or "").upper() in targets)

        tier = [index for index in ranked if _is_tier(index)]
        rest = [index for index in ranked if not _is_tier(index)]
        final_order = [*tier, *rest]
        selected = final_order[:top_k]
        if selected and COMPREHENSIVE_QUERY.search(question):
            # Completeness exception (documented): a comprehensive query
            # ("list all …") returns every chunk of each selected version,
            # in final ranked order. Non-comprehensive queries strictly
            # respect top-K.
            selected_versions = {self.chunks[index]["version_id"] for index in selected}
            selected = [
                index for index in final_order
                if self.chunks[index]["version_id"] in selected_versions
            ]
        tier_set = set(tier)
        return [
            TemporalEvidence(
                self.chunks[index], float(hybrid_scores[index]), index in tier_set,
                float(dense_scores[index]) if dense_scores is not None else None,
                dense_ranks.get(index), lexical_ranks.get(index), float(hybrid_scores[index]),
            )
            for index in selected
        ]
