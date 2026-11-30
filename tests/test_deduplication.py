"""TC-04: Tests for semantic deduplication."""

import numpy as np
import pytest

from src.models.idea import RawResult
from src.tools.deduplication import SemanticDeduplicator


@pytest.mark.unit
def test_duplicate_stories_merged():
    """TC-04: Two stories with cosine similarity >= 0.85 merge into one."""
    dedup = SemanticDeduplicator(api_key="test_key")
    r1 = RawResult(
        title="Gemini 2.0 Ultra Released",
        summary="Short summary.",
        source_name="Tavily",
        url="https://example.com/1",
    )
    r2 = RawResult(
        title="Google Unveils Gemini 2.0 Ultra Reasoning Model",
        summary="Much longer detailed summary explaining all benchmarks and features.",
        source_name="Reddit",
        url="https://reddit.com/r/MachineLearning/123",
    )
    r3 = RawResult(
        title="Completely Unrelated Computer Vision Paper",
        summary="New segmentation method for medical imaging.",
        source_name="ArXiv",
        url="https://arxiv.org/abs/2611.00001",
    )

    embeddings = np.array(
        [
            [1.0, 0.0],
            [0.99, 0.1],
            [0.0, 1.0],
        ],
        dtype=np.float32,
    )

    merged = dedup.deduplicate([r1, r2, r3], embeddings=embeddings)

    assert len(merged) == 2
    assert merged[0].primary.url == r2.url
    assert r1.url in merged[0].additional_urls
    assert "Reddit" in merged[0].platforms_found_on
