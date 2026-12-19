"""Offline checks: no Band messages, external calls, or client contact."""
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import yaml
import runtime
import research_tools

FIXTURE = {
    'researcher': {'agent_id': '00000000-0000-4000-8000-000000000001', 'api_key': 'test-researcher'},
    'communicator': {'agent_id': '00000000-0000-4000-8000-000000000002', 'api_key': 'test-communicator'},
}


class ConfigurationTests(unittest.TestCase):
    def test_roles_and_partner_identities_are_loaded(self):
        for role in FIXTURE:
            prompt = runtime.build_prompt(role, FIXTURE)
            self.assertIn('Never delegate ESG work to Tom or Jerry', prompt)
            self.assertIn(FIXTURE['communicator']['agent_id'], prompt)
            self.assertIn('handoff ID', prompt)
            self.assertIn('No email sending, audio calling', prompt)
        self.assertIn('applicable laws', runtime.build_prompt('researcher', FIXTURE))
        self.assertIn('audio interview agenda', runtime.build_prompt('communicator', FIXTURE))

    def test_missing_keys_and_duplicate_registrations_block_startup(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(runtime, 'ROOT', Path(folder)), patch.dict(os.environ, {'ANTHROPIC_API_KEY': 'test-provider'}):
            config = Path(folder) / 'agent_config.yaml'
            state = yaml.safe_load(yaml.safe_dump(FIXTURE))
            state['researcher']['api_key'] = ''
            config.write_text(yaml.safe_dump(state))
            with self.assertRaisesRegex(ValueError, 'Missing researcher api_key'):
                runtime.load_settings()
            state['researcher']['api_key'] = 'test-researcher'
            state['communicator']['agent_id'] = state['researcher']['agent_id']
            config.write_text(yaml.safe_dump(state))
            with self.assertRaisesRegex(ValueError, 'own Band agent'):
                runtime.load_settings()

    def test_only_researcher_receives_public_search_tool(self):
        with patch.dict(os.environ, {'ANTHROPIC_API_KEY': 'test-provider'}), patch.object(runtime, 'AnthropicAdapter') as adapter:
            runtime.build_adapter('researcher', FIXTURE)
            self.assertEqual(len(adapter.call_args.kwargs['additional_tools']), 1)
            runtime.build_adapter('communicator', FIXTURE)
            self.assertEqual(adapter.call_args.kwargs['additional_tools'], [])


class ResearchTests(unittest.IsolatedAsyncioTestCase):
    async def test_citations_survive_and_incomplete_search_is_flagged(self):
        citation = SimpleNamespace(model_dump=lambda **kwargs: {'url': 'https://example.org/report'})
        response = SimpleNamespace(content=[
            SimpleNamespace(type='server_tool_use', name='web_search'),
            SimpleNamespace(type='text', text='Cited finding', citations=[citation]),
        ], stop_reason='pause_turn')
        client = AsyncMock()
        client.messages.create.return_value = response
        manager = AsyncMock()
        manager.__aenter__.return_value = client
        with patch.object(research_tools, 'AsyncAnthropic', return_value=manager):
            result = await research_tools.research_public_sources(research_tools.PublicResearchInput(query='Public ESG disclosures', allowed_domains=['example.org']))
        self.assertTrue(result['searched'])
        self.assertTrue(result['incomplete'])
        self.assertEqual(result['citations'][0]['url'], 'https://example.org/report')
        self.assertEqual(client.messages.create.call_args.kwargs['tools'][0]['allowed_domains'], ['example.org'])

    async def test_search_errors_are_not_reported_as_verified_sources(self):
        error = SimpleNamespace(model_dump=lambda **kwargs: {'error_code': 'max_uses_exceeded'})
        response = SimpleNamespace(content=[SimpleNamespace(type='web_search_tool_result', content=error)], stop_reason='end_turn')
        client = AsyncMock()
        client.messages.create.return_value = response
        manager = AsyncMock()
        manager.__aenter__.return_value = client
        with patch.object(research_tools, 'AsyncAnthropic', return_value=manager):
            result = await research_tools.research_public_sources(research_tools.PublicResearchInput(query='Public company'))
        self.assertFalse(result['searched'])
        self.assertEqual(result['citations'], [])
        self.assertEqual(result['errors'][0]['error_code'], 'max_uses_exceeded')


if __name__ == '__main__':
    unittest.main()
