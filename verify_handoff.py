"""Start/poll an isolated fictional handoff check. User key stays in environment."""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import runtime
from band.client.rest import RestClient, ChatMessageRequest, ChatMessageRequestMentionsItem
from band_rest import ParticipantRequest
from band_rest.human_api_chats import CreateMyChatRoomRequestChat
from band_rest.core.api_error import ApiError
import httpx

ROOT = Path(__file__).resolve().parent
STATE = ROOT / '.handoff-check.json'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', action='store_true')
    args = parser.parse_args()
    settings = runtime.load_settings()
    key = os.environ.get('BAND_USER_API_KEY')
    if not key:
        raise SystemExit('BAND_USER_API_KEY must be supplied through the environment.')
    client = RestClient(api_key=key, base_url=os.environ.get('BAND_REST_URL', 'https://app.band.ai'))
    no_retry = {'max_retries': 0}
    if args.start:
        if STATE.exists():
            raise SystemExit('A check room already exists; poll it instead of creating a duplicate.')
        token = 'ESG-TEST-' + uuid4().hex[:10]
        room = client.human_api_chats.create_my_chat_room(
            chat=CreateMyChatRoomRequestChat(title=f'Fictional ESG handoff check {token}'),
            request_options=no_retry,
        )
        state = {'room_id': room.data.id, 'token': token, 'started': datetime.now(timezone.utc).isoformat()}
        STATE.write_text(json.dumps(state, indent=2), encoding='utf-8')
        for role in ('researcher', 'communicator'):
            client.human_api_participants.add_my_chat_participant(
                room.data.id, participant=ParticipantRequest(participant_id=settings[role]['agent_id']),
                request_options=no_retry,
            )
        content = (
            f'@Communicator Run this bounded fictional workflow test, engagement {token}. '
            'The company is fictional Example Widgets Ltd. Reporting period 2025; single UK manufacturing site; '
            'private company; 120 employees; voluntary internal ESG baseline. Client contact, financial thresholds, '
            'metrics and evidence documents are intentionally missing. Deadline is not set. '
            'Do not browse the web for this fictional company, send email, make audio calls, or contact anyone outside this room. '
            'Communicator: prepare a short structured intake and use an actual Band mention to hand it to ESG agent '
            'with a request for a provisional report outline and three priority evidence questions. '
            'ESG agent (Researcher): produce the outline and questions with explicit evidence gaps; do not invent company '
            'facts or assert verified legal obligations; use an actual mention to hand the result back to Communicator. '
            'Communicator: summarize the resulting client information request in this room, include '
            f'WAITING_FOR_CLIENT {token}, and stop without mentioning Researcher again. '
            f'Both agents: include {token} in each substantive test handoff/response; follow the configured handoff fields. '
            'This is a test only, not a request to deliver or approve an ESG report.'
        )
        client.human_api_messages.send_my_chat_message(
            room.data.id, message=ChatMessageRequest(content=content, mentions=[
                ChatMessageRequestMentionsItem(id=settings['communicator']['agent_id'], name='Communicator')
            ]), request_options=no_retry,
        )
        print('Started isolated fictional workflow test; room:', room.data.id)
        return
    if not STATE.exists():
        raise SystemExit('Start the check first with --start.')
    state = json.loads(STATE.read_text())
    messages = list(reversed(client.human_api_messages.list_my_chat_messages(state['room_id'], limit=100).data))
    role_ids = {value['agent_id']: role for role, value in settings.items()}
    transcript = []
    for message in messages:
        if message.sender_id in role_ids and message.message_type in ('text', 'error'):
            role = role_ids[message.sender_id]
            if message.message_type == 'error':
                print(f'{role} reported an error; inspect local logs before diagnosing.')
                continue
            transcript.append({'role': role, 'content': message.content, 'id': message.id})
    (ROOT / 'handoff-test-transcript.json').write_text(json.dumps(transcript, indent=2, ensure_ascii=False), encoding='utf-8')
    tagged = [m for m in transcript if state['token'] in m['content']]
    expected = ['communicator', 'researcher', 'communicator']
    progress = 0
    for message in tagged:
        if progress < 3 and message['role'] == expected[progress]:
            if progress == 2 and 'WAITING_FOR_CLIENT' not in message['content']:
                continue
            progress += 1
    print('Room:', state['room_id'])
    print('Agent text messages:', len(transcript), '| Ordered handoff stages:', progress, '/ 3')
    print('Transcript saved to handoff-test-transcript.json (fictional test data only).')
    if progress == 3:
        print('PASS: Communicator → Researcher → Communicator, with final WAITING_FOR_CLIENT response.')
    else:
        print('PENDING: live round trip not yet established.')


if __name__ == '__main__':
    try:
        main()
    except ApiError as error:
        raise SystemExit(f'Band verification request failed (HTTP {error.status_code}). Check user-key permissions and the confirmed Band destination; no automatic retry was made.') from None
    except httpx.HTTPError:
        raise SystemExit('Band verification network request failed; inspect the connection before retrying.') from None
