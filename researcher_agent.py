"""Run Researcher using the existing ESG agent registration on Band."""
import asyncio
from runtime import run_agent

if __name__ == "__main__":
    asyncio.run(run_agent("researcher"))
