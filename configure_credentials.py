"""Save existing agent credentials without echoing their keys or rotating them."""
from getpass import getpass
from pathlib import Path
from uuid import UUID
import os
import tempfile
import yaml

ROOT = Path(__file__).resolve().parent


def main():
    path = ROOT / "agent_config.yaml"
    state = yaml.safe_load(path.read_text()) if path.exists() else {}
    for role in ("researcher", "communicator"):
        entry = state.get(role, {})
        current = entry.get("agent_id", "")
        agent_id = input(f"{role} Band agent ID [{current}]: ").strip() or current
        UUID(agent_id)
        key = getpass(f"{role} agent API key (hidden; Enter keeps saved key): ").strip() or entry.get("api_key", "")
        if not key or key.startswith("band_u_"):
            raise SystemExit("Provide the agent-scoped API key, not a Band user key.")
        state[role] = {"agent_id": agent_id, "api_key": key}
        # Retain each completed credential pair before requesting the next.
        with tempfile.NamedTemporaryFile(mode="w", dir=ROOT, encoding="utf-8", delete=False) as pending:
            yaml.safe_dump(state, pending)
        os.replace(pending.name, path)
    print("Agent credentials saved. Run uv run python runtime.py --check.")


if __name__ == "__main__":
    main()
