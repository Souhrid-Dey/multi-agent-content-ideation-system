# Test Cases Documentation

All 14 test cases for the Multi-Agent Content Ideation System.
Run with: `make test`

> [!NOTE]
> All tests use mocked API responses. No real API calls or costs during testing.

---

## Test Results Summary

All 14 test cases are implemented across `tests/` using mocked API responses (zero API cost). Run locally after `make setup` with `make test`.

| ID | Test Case | Type | File |
|---|---|---|---|
| TC-01 | Tavily returns results for AI query | Unit | `tests/test_research_agent.py::test_tavily_returns_results` |
| TC-02 | ArXiv returns recent papers | Unit | `tests/test_research_agent.py::test_arxiv_returns_recent_papers` |
| TC-03 | Funding announcements excluded | Unit | `tests/test_research_agent.py::test_funding_announcements_excluded` |
| TC-04 | Duplicate stories merged | Unit | `tests/test_deduplication.py::test_duplicate_stories_merged` |
| TC-05 | Scores are valid 0–100 range | Unit | `tests/test_scoring.py::test_scores_in_valid_range_and_sorted` |
| TC-06 | Brief JSON matches schema | Integration | `tests/test_research_agent.py::test_research_agent_produces_valid_brief` |
| TC-07 | LinkedIn post has required sections | Integration | `tests/test_content_creator.py::test_content_creator_linkedin_and_reel` |
| TC-08 | Reel script has 5–7 scenes | Integration | `tests/test_content_creator.py::test_content_creator_linkedin_and_reel` |
| TC-09 | TTS generates playable audio | Integration | `tests/test_video_generator.py::test_video_generation_pipeline` |
| TC-10 | Video is 1080×1920 MP4 | Integration | `tests/test_video_generator.py::test_video_generation_pipeline` |
| TC-11 | Tavily budget not exceeded | Unit | `tests/test_research_agent.py::test_tavily_budget_guard` |
| TC-12 | Full pipeline completes | E2E | `tests/test_orchestrator.py::test_full_pipeline_end_to_end` |
| TC-13 | Pipeline resumes after crash | E2E | `tests/test_orchestrator.py::test_pipeline_resumes_after_crash` |
| TC-14 | No secrets in committed files | Security | `tests/test_orchestrator.py::test_no_secrets_in_tracked_files` |

---

## Detailed Test Cases

### TC-01: Tavily Returns Results

**File:** `tests/test_research_agent.py`
**Input:** Query string "AI breakthroughs this week"
**Expected:** List of ≥1 `RawResult` objects with title, url, summary, date
**Validates:** Tavily tool wraps response correctly, budget tracker increments

---

### TC-02: ArXiv Returns Recent Papers

**File:** `tests/test_research_agent.py`
**Input:** ArXiv search for cs.AI + cs.LG, last 7 days
**Expected:** List of papers with title, abstract, url, published date within last 7 days
**Validates:** ArXiv package integration, date filtering

---

### TC-03: Funding Announcements Excluded

**File:** `tests/test_research_agent.py`
**Input:** Mix of real stories + stories with "raises $5B", "Series A", "acquires"
**Expected:** Funding stories removed; real stories kept
**Validates:** Exclusion filter logic in `sources.yaml`

---

### TC-04: Duplicate Stories Merged

**File:** `tests/test_deduplication.py`
**Input:** Two stories about same topic with cosine similarity 0.91
**Expected:** Merged into single entry; count reduces from 2 to 1
**Validates:** Semantic deduplication threshold

---

### TC-05: Scores in Valid Range

**File:** `tests/test_scoring.py`
**Input:** 10 mock filtered stories
**Expected:** All virality scores between 0–100; top 5 returned sorted descending
**Validates:** Scoring formula, normalization, top-N selection

---

### TC-06: Brief JSON Schema Validation

**File:** `tests/test_research_agent.py`
**Input:** Agent 1 full run with mocked search results
**Expected:** `WeeklyBrief` Pydantic model validates successfully; all 5 required ideas present
**Validates:** Data model correctness, JSON serialization

---

### TC-07: LinkedIn Post Structure

**File:** `tests/test_content_creator.py`
**Input:** Mock `ScoredIdea` passed to content creator
**Expected:** Post has hook, body, CTA, 5 hashtags, 1200–1500 chars
**Validates:** Content generation prompt quality

---

### TC-08: Reel Script Scene Count

**File:** `tests/test_content_creator.py`
**Input:** Same mock idea
**Expected:** `ReelScript` has 5–7 scenes; each has narration, visual, text overlay; total 45–60s
**Validates:** Reel script generation and schema

---

### TC-09: TTS Generates Audio

**File:** `tests/test_video_generator.py`
**Input:** Mock narration text "This is a test narration for the video."
**Expected:** MP3 file created, file size > 0, duration > 2 seconds
**Validates:** Edge-TTS integration

---

### TC-10: Video Format Correct

**File:** `tests/test_video_generator.py`
**Input:** Mock 3-scene reel script
**Expected:** MP4 file, 1080×1920 resolution, H.264 codec, has audio track
**Validates:** MoviePy pipeline output

---

### TC-11: Tavily Budget Tracking

**File:** `tests/test_research_agent.py`
**Input:** Simulate 480 previous calls in `tavily_usage.json`
**Expected:** Next call raises `TavilyBudgetExceededError` before making API call
**Validates:** Budget guard prevents overage

---

### TC-12: Full Pipeline End-to-End

**File:** `tests/test_orchestrator.py`
**Input:** Full pipeline trigger with all mocked APIs
**Expected:** All output files created: `brief.json`, `brief.md`, `chosen_idea.json`, `linkedin_draft.md`, `reel_script.md`, `video.mp4`, `captions.srt`, `hashtags.txt`
**Validates:** Agent chaining, state machine, file I/O

---

### TC-13: Pipeline Resume After Crash

**File:** `tests/test_orchestrator.py`
**Input:** Pipeline state stuck at `CREATING_CONTENT`; restart orchestrator
**Expected:** Orchestrator resumes from `CREATING_CONTENT`, skips Research, completes remaining steps
**Validates:** Idempotency, state persistence

---

### TC-14: No Secrets in Committed Files

**File:** `tests/test_security.py` (runs `detect-secrets`)
**Input:** Full repository scan
**Expected:** Zero detected secrets; `.env` not found in git-tracked files
**Validates:** Security posture for public repository

---

## Running Individual Tests

```bash
# Run specific test
pytest tests/test_research_agent.py::test_funding_exclusion -v

# Run by marker
pytest -m "unit" -v
pytest -m "integration" -v
pytest -m "e2e" -v
pytest -m "security" -v
```
