"""
LLM Prompt Templates for all three agents.
Using f-strings with explicit variable injection — never raw string interpolation
from external sources (security: prompt injection prevention).
"""

# ============================================================
# RESEARCH AGENT PROMPTS
# ============================================================

RESEARCH_FILTER_PROMPT = """You are a data science content curator for a professional audience.

Review the following search results and identify which ones should be EXCLUDED.
Exclude a result if it is:
1. A funding announcement, acquisition, or financial news
2. A minor software update, bug fix, or version bump without new capabilities
3. A job posting or hiring announcement
4. A press release with no technical substance
5. A duplicate or near-duplicate of another result in this list

For each result, respond with: KEEP or EXCLUDE and a one-word reason.
Respond ONLY as a JSON array: [{{"index": 0, "decision": "KEEP"}}, ...]

Results to review:
{results_json}
"""

RESEARCH_SCORING_PROMPT = """You are evaluating data science and AI news stories for their viral potential on LinkedIn and Instagram.

Score each story on FIVE dimensions (0-10 scale each):
- novelty: How new and original is this idea? Has it been widely covered before?
- practical_impact: Does it solve a real problem for data scientists or developers?
- visual_potential: Can this be explained visually in a 60-second reel? Does it have demos/visuals?
- discussion_factor: Will this spark debate, shares, or strong opinions in the community?
- timeliness: Is this happening RIGHT NOW and relevant to current trends?

Also provide:
- summary: 2-3 sentence plain-English explanation (no jargon)
- why_viral: 1-2 sentences on why this would perform well on LinkedIn/Instagram
- category: One of [LLM, Reasoning, Agents, Computer Vision, Tools, Real-World AI, Policy, Research, Open Source]

Respond ONLY as a valid JSON array. No markdown, no code blocks, just JSON.

Stories to score:
{stories_json}
"""

# ============================================================
# CONTENT CREATOR AGENT PROMPTS
# ============================================================

LINKEDIN_POST_PROMPT = """You are a top data science thought leader on LinkedIn with 50K+ followers.

Write an engaging LinkedIn post about this AI/data science topic.

TOPIC: {title}
SUMMARY: {summary}
WHY IT MATTERS: {why_viral}
SOURCE LINK: {source_url}

POST REQUIREMENTS:
- Hook: First 1-2 lines must stop the scroll. Bold claim, surprising stat, or provocative question.
- Length: 1200-1500 characters total
- Structure: Hook → 2-3 sentence context → 3 bullet-point insights → Takeaway → CTA question
- End with EXACTLY 5 hashtags on the last line
- Tone: Professional but human. Write like you're sharing with smart peers, not writing an essay.
- Include the source URL naturally in the post body

Output ONLY the post text. No explanations, no metadata.
"""

INSTAGRAM_REEL_PROMPT = """You are creating a viral Instagram Reel script about an AI/data science topic.

TOPIC: {title}
SUMMARY: {summary}
WHY IT MATTERS: {why_viral}

REEL REQUIREMENTS:
- Total duration: 45-60 seconds
- Number of scenes: 5-7
- Hook: First 3 seconds must grab attention with a bold visual + surprising fact
- Narration: Plain English, max 15 words per narration segment, conversational tone
- Each scene must have: narration, visual description, text overlay
- End with CTA: "Follow for weekly AI insights" or similar
- Pacing: Short, punchy. Build excitement.

Respond as a valid JSON object:
{{
  "title": "...",
  "hook_text": "...",
  "total_duration_seconds": 55,
  "scenes": [
    {{
      "scene_number": 1,
      "duration_seconds": 8,
      "narration": "...",
      "visual_description": "...",
      "text_overlay": "..."
    }}
  ],
  "cta": "..."
}}
"""

# ============================================================
# VIDEO GENERATOR AGENT PROMPTS
# ============================================================

HASHTAG_GENERATION_PROMPT = """Generate 15-20 Instagram/LinkedIn hashtags for a post about this topic.

TOPIC: {title}
CATEGORY: {category}
SUMMARY: {summary}

Include:
- 5 broad tags (#AI #MachineLearning #DataScience #Tech #Innovation)
- 5 topic-specific tags (derived from the content)
- 3-5 platform/engagement tags (#ReelsIndia #LearnOnReels #AIReels #TechTok)
- 2-3 niche tags specific to this topic

Respond ONLY as a JSON array of strings: ["#tag1", "#tag2", ...]
"""
