"""
Manual trigger for the weekly pipeline.
Use this for testing or ad-hoc runs outside the Saturday schedule.

Usage:
    python scripts/run_weekly.py
    python scripts/run_weekly.py --agent research
    python scripts/run_weekly.py --agent content --idea 1
    python scripts/run_weekly.py --agent video
"""

import sys
import asyncio
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.orchestrator import Orchestrator
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def main():
    import argparse
    parser = argparse.ArgumentParser(description="Manual pipeline trigger")
    parser.add_argument("--agent", choices=["research", "content", "video", "all"],
                        default="all", help="Which agent to run")
    parser.add_argument("--idea", type=int, choices=[1, 2, 3, 4, 5],
                        help="Idea number to use (for content/video agents)")
    args = parser.parse_args()

    orchestrator = Orchestrator()

    if args.agent == "research" or args.agent == "all":
        logger.info("Running Research Agent (Agent 1)...")
        await orchestrator.run_research_agent()

    if args.agent == "content":
        if not args.idea:
            print("Error: --idea required when running content agent. Use --idea 1-5")
            sys.exit(1)
        logger.info(f"Running Content Creator Agent (Agent 2) with idea #{args.idea}...")
        await orchestrator.run_content_agent(idea_number=args.idea)

    if args.agent == "video":
        logger.info("Running Video Generator Agent (Agent 3)...")
        await orchestrator.run_video_agent()

    if args.agent == "all":
        logger.info("Running full pipeline...")
        await orchestrator.run_full_pipeline()


if __name__ == "__main__":
    asyncio.run(main())
