# ESG reporting agents

## Offline checks

The five offline tests passed at Stage 1 finalization. Saved configurations also passed startup validation. The repository's tests make no external calls and use synthetic credentials and IDs.

## Bounded live test

On 18 December 2026, the original installation ran a fictional manufacturing-company engagement in a separate Band room:

| GMT | Observation |
| --- | --- |
| 01:18:31 | Human request addressed only to Communicator |
| 01:18:39 | Communicator sent structured intake to Researcher with an actual mention |
| 01:18:52 | Researcher returned a provisional outline and three prioritized evidence questions with a Communicator mention |
| 01:18:58 | Communicator summarized the request and returned WAITING_FOR_CLIENT |

Local turn logs confirmed both agents ended their turns. The check used fictional inputs and did not authorize web research, email, audio or external contact. It established a live round trip, not report quality or legal accuracy. Private room URLs, account identifiers, credentials and logs are omitted.

The automated user-API test initially encountered an authentication rejection. The authenticated browser session completed this original live test instead. The supplied agent-scoped keys authenticated the local agents successfully. Future API verification requires a valid user key and destination.

To repeat the live test, run both agents and use verify_handoff.py with a valid user key supplied through the environment, or send a bounded fictional engagement in the Band UI. Review actual mentions, the draft limitations and the final waiting response.
