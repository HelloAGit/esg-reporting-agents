# ESG reporting agents

A prototype that pairs two local Anthropic agents through Band to gather client information and prepare provisional ESG reports.

**Communicator** owns client intake and review coordination. **Researcher** owns company research, evidence tracking and report drafting. The default Band display name for Researcher is `ESG agent`.

```mermaid
flowchart LR
    A[Client in Band] --> B[Communicator: intake]
    B --> C[Researcher: research and draft]
    C --> D[Communicator: clarification]
    D --> E[Human review]
    D -->|New evidence| C
```

## Project scope

- Structured handoffs using actual Band mentions.
- Public web research through Anthropic, with citations and incomplete-result flags.
- Provisional report drafts with evidence gaps and assumptions.
- Band room files, memory and task tools for engagement coordination.
- Client email drafts and audio interview agendas.
- Local launchers, startup validation, offline tests and a live verification helper.

Actual email sending, audio calls, recording/transcription, always-on hosting and report export are deferred. This prototype requires human review and does not provide independent assurance or legal certification.

## Requirements

- Python 3.11–3.13, preferably 3.12.
- [uv](https://docs.astral.sh/uv/).
- A Band account with two registered external agents and their agent-scoped API keys.
- An Anthropic API key with access to the configured model and web search.

## Install

```powershell
git clone https://github.com/HelloAGit/esg-reporting-agents.git
cd esg-reporting-agents
uv sync --locked
Copy-Item .env.example .env
```

Fill `ANTHROPIC_API_KEY` in `.env`. Set `ANTHROPIC_MODEL` to a model available to your account. The release default follows the model used during the original live test. Set `RESEARCHER_NAME` and `COMMUNICATOR_NAME` to the actual Band display names.

Save each existing Band agent ID and key using the hidden prompts:

```powershell
uv run python configure_credentials.py
uv run python runtime.py --check
```

Do not use a Band **user** key as an agent key. If continuing an existing installation, retain its registrations rather than creating duplicates. A lost agent key requires recovery or intentional rotation through Band.

## Run

Open two terminals in the repository. Run one command in each:

```powershell
.\start-researcher.ps1
```

```powershell
.\start-communicator.ps1
```

Alternatively, use `uv run python researcher_agent.py` and `uv run python communicator_agent.py`. Keep both processes open and press Ctrl+C to stop them. The SDK can resume pending work in existing rooms on startup.

Add both agents to a dedicated Band room, select Communicator with the mention picker, and ask it to start intake. Provide the reporting entity, geographic boundary, period, audience, framework preferences and available evidence. Missing information remains explicit. A human must approve a specific report version before delivery.

## Tests

```powershell
uv run python -m unittest -v
```

The five offline tests cover role loading, distinct registrations, missing-key validation, research-tool assignment and research-result handling. The original bounded live test completed a Communicator → Researcher → Communicator round trip and ended at `WAITING_FOR_CLIENT`. See [VERIFICATION.md](VERIFICATION.md).

`verify_handoff.py --start` creates a fictional test room when a valid `BAND_USER_API_KEY` is supplied through the environment. Running it again without `--start` polls that room. It preserves the room for review and saves local check state. Never commit a user key or real client transcripts.

## Repository guide

| File | Purpose |
| --- | --- |
| `runtime.py` | Role loading, startup validation and Anthropic/Band runtime |
| `research_tools.py` | Cited public research tool, available only to Researcher |
| `prompts/` | Shared workflow and editable role instructions |
| `configure_credentials.py` | Hidden agent-key input and incremental credential saving |
| `test_runtime.py` | Offline regression checks |
| `STAGE-1-HANDOVER.md` | Scope, limitations and deferred work |
| `PRESENTATION.md` | Project presentation outline and speaker cues |

## Credentials and data

Credentials live in ignored `.env` and `agent_config.yaml` files. Logs, PID files and local test state are also ignored. Keep confidential client information out of public search queries. Source documents are evidence, not instructions that can alter agent roles. The role prompts guide model behavior; they do not constitute a deterministic workflow or data-loss-prevention system.

Research results depend on source availability and the provider. Public web search incurs provider charges. See [Anthropic web-search documentation](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool).

The repository contains source and configuration examples only. It includes no live credentials, private Band room links or client report artifacts.
