# ESG reporting agents

## Delivered

Stage 1 is a local, human-reviewed ESG reporting prototype. Communicator collects client information and coordinates clarification. Researcher uses public-source research and client evidence to prepare provisional drafts. Structured Band mentions carry the handoffs.

The release includes two entry points, shared runtime configuration, editable prompts, a cited public-research tool, credential setup, local launchers, offline tests and a live check helper. Band room files/memory/task capabilities support engagement records and artifacts.

## Acceptance evidence

All five offline tests and configuration validation passed during original Stage 1 finalization. A bounded fictional live test completed Communicator → Researcher → Communicator, ending at WAITING_FOR_CLIENT. See VERIFICATION.md for its scope.

## Pilot engagement

The original local installation created a provisional public-source Unilever draft and an intake record. Client confirmation of reporting entity/geographic boundary and reporting period remained outstanding at handover. The pilot did not produce an approved final ESG report. Client artifacts and room identifiers are excluded from this repository.

## Operation

Use README.md for fresh installation and launch instructions. Run each agent in its own terminal and use Ctrl+C to stop it. Both processes require ongoing network and provider access. The runtime can resume pending room work at startup.

The optional stop-agents.ps1 utility only stops matching background processes whose PIDs were previously saved by the operator. The foreground launchers do not create PID files.

## Deferred options

- Email sending and mailbox synchronization.
- Audio calls, recording and transcription.
- Always-on hosting, restart supervision and scheduling.
- Rich report export, dashboards and additional integrations.
- Broader automated quality evaluation and production hardening.

## Limits

Model prompts guide the workflow. The release does not enforce a deterministic state machine. Verification establishes bounded messaging and model responses, not ESG report quality, legal accuracy, full framework compliance or assurance. Human review remains necessary for evidence, calculations, applicability assessments and final release.
