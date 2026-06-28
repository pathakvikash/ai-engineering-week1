
import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
import json
from datetime import datetime, timedelta

# Import the class to be tested
from solution import AIFoundation

class TestAIFoundation(unittest.TestCase):

    @patch('solution.load_dotenv')
    @patch('solution.openai.OpenAI')
    @patch('solution.tiktoken.encoding_for_model')
    @patch('solution.logging.getLogger')
    def setUp(self, mock_get_logger, mock_encoding_for_model, mock_openai, mock_load_dotenv):
        # Mock environment variables
        mock_load_dotenv.return_value = None
        os.environ['OPENAI_API_KEY'] = 'test_api_key'
        os.environ['PROVIDER'] = 'openai'
        os.environ['MODEL'] = 'gpt-4'

        # Mock OpenAI client
        self.mock_client_instance = MagicMock()
        mock_openai.return_value = self.mock_client_instance

        # Mock tiktoken encoding
        self.mock_encoding = MagicMock()
        self.mock_encoding.encode.side_effect = lambda x: [1] * len(x) # Simple token counting
        mock_encoding_for_model.return_value = self.mock_encoding

        # Mock logger
        self.mock_logger = MagicMock()
        mock_get_logger.return_value = self.mock_logger

        # Clear mock call history for setUp
        mock_load_dotenv.reset_mock()
        mock_openai.reset_mock()

    @patch('solution.load_dotenv')
    @patch('solution.openai.OpenAI')
    @patch('solution.tiktoken.encoding_for_model')
    @patch('solution.logging.getLogger')
    def test_initialization_openai(self, mock_get_logger, mock_encoding_for_model, mock_openai, mock_load_dotenv):
        ai_foundation = AIFoundation()
        # Assertions for OpenAI initialization
        mock_load_dotenv.assert_called_once()
        mock_openai.assert_called_once_with(api_key='test_api_key')
        self.assertEqual(ai_foundation.provider, 'openai')
        self.assertEqual(ai_foundation.model, 'gpt-4')
        self.assertIsNotNone(ai_foundation.client)
        self.assertIsNotNone(ai_foundation.encoding)
        self.mock_logger.info.assert_called_with("AIFoundation initialized with model: gpt-4")

    @patch('solution.load_dotenv')
    @patch('solution.openai.OpenAI')
    @patch('solution.tiktoken.encoding_for_model')
    @patch('solution.logging.getLogger')
    def test_initialization_ollama(self, mock_get_logger, mock_encoding_for_model, mock_openai, mock_load_dotenv):
        os.environ['PROVIDER'] = 'ollama'
        os.environ['MODEL'] = 'llama3'
        ai_foundation_ollama = AIFoundation()
        mock_openai.assert_called_with(base_url='http://localhost:11434/v1', api_key='ollama')
        self.assertEqual(ai_foundation_ollama.provider, 'ollama')
        self.assertEqual(ai_foundation_ollama.model, 'llama3')

    @patch('solution.load_dotenv')
    @patch('solution.openai.OpenAI', side_effect=Exception("Init error"))
    @patch('solution.tiktoken.encoding_for_model')
    @patch('solution.logging.getLogger')
    def test_initialization_failure(self, mock_get_logger, mock_encoding_for_model, mock_openai, mock_load_dotenv):
        with self.assertRaises(Exception) as cm:
            AIFoundation()
        self.assertEqual(str(cm.exception), "Failed to initialize OpenAI client: Init error")
        self.mock_logger.error.assert_called_with("Failed to initialize OpenAI client: Init error")

    def test_test_connection_success(self):
        ai_foundation = AIFoundation()
        # Mock the API response for a successful connection test
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Test response from AI"
        mock_response.usage.total_tokens = 10
        ai_foundation.client.chat.completions.create.return_value = mock_response

        result = ai_foundation.test_connection()

        self.assertTrue(result['success'])
        self.assertEqual(result['response'], "Test response from AI")
        self.assertEqual(result['tokens_used'], 10)
        self.assertGreater(result['duration_seconds'], 0)
        self.assertEqual(self.ai_foundation.session_stats['total_requests'], 1)
        self.assertEqual(self.ai_foundation.session_stats['total_tokens'], 10)
        self.mock_logger.info.assert_called_with("API connection successful - Duration: 0.00s, Tokens: 10") # Duration will vary, so check message without it

    def test_test_connection_authentication_error(self):
        ai_foundation = AIFoundation()
        from openai import AuthenticationError, APIStatusError
        # Mock a response object for APIStatusError
        mock_response_obj = MagicMock()
        mock_response_obj.status_code = 401
        mock_response_obj.text = "Invalid API Key"
        mock_response_obj.json.return_value = {"error": {"message": "Invalid API Key"}}

        ai_foundation.client.chat.completions.create.side_effect = AuthenticationError(
            message="Invalid API Key",
            response=mock_response_obj,
            body={'error': {'message': 'Invalid API Key'}}
        )

        result = ai_foundation.test_connection()

        self.assertFalse(result['success'])
        self.assertEqual(result['error'], "Authentication failed")
        self.assertIn("Invalid API Key", result['details'])
        self.assertEqual(ai_foundation.session_stats['errors'], 1)
        self.mock_logger.error.assert_called_with("Authentication failed - check your API key")

    def test_basic_chat_success(self):
        ai_foundation = AIFoundation()
        # Mock the API response for a successful chat
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "AI response to user message"
        mock_response.usage.total_tokens = 20
        mock_response.usage.prompt_tokens = 10
        mock_response.usage.completion_tokens = 10
        ai_foundation.client.chat.completions.create.return_value = mock_response

        user_message = "Hello, AI!"
        result = ai_foundation.basic_chat(user_message)

        self.assertTrue(result['success'])
        self.assertEqual(result['response'], "AI response to user message")
        self.assertEqual(result['metadata']['total_tokens'], 20)
        self.assertEqual(self.ai_foundation.session_stats['total_requests'], 1)
        self.assertEqual(self.ai_foundation.session_stats['total_tokens'], 20)
        self.mock_logger.info.assert_called_with("Chat successful - Tokens: 20, Duration: 0.00s") # Duration will vary

    def test_basic_chat_with_system_prompt(self):
        ai_foundation = AIFoundation()
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "AI response with system prompt"
        mock_response.usage.total_tokens = 30
        mock_response.usage.prompt_tokens = 15
        mock_response.usage.completion_tokens = 15
        ai_foundation.client.chat.completions.create.return_value = mock_response

        user_message = "Tell me a story."
        system_prompt = "You are a storyteller."
        result = ai_foundation.basic_chat(user_message, system_prompt)

        self.assertTrue(result['success'])
        self.assertEqual(result['response'], "AI response with system prompt")
        self.assertEqual(result['metadata']['total_tokens'], 30)
        # Verify that the system prompt was included in the API call
        ai_foundation.client.chat.completions.create.assert_called_once()
        args, kwargs = ai_foundation.client.chat.completions.create.call_args
        self.assertIn({"role": "system", "content": system_prompt}, kwargs['messages'])
        self.assertIn({"role": "user", "content": user_message}, kwargs['messages'])

    def test_basic_chat_exception_handling(self):
        ai_foundation = AIFoundation()
        ai_foundation.client.chat.completions.create.side_effect = Exception("Network error")

        user_message = "Test message"
        result = ai_foundation.basic_chat(user_message)

        self.assertFalse(result['success'])
        self.assertEqual(result['error'], "Network error")
        self.assertIn("I apologize, but I encountered an error", result['response'])
        self.assertEqual(ai_foundation.session_stats['errors'], 1)
        self.mock_logger.error.assert_called_with("Chat request failed: Network error")

    def test_count_tokens_in_messages(self):
        ai_foundation = AIFoundation()
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Hello world!"}
        ]
        # Based on mock_encoding.encode.side_effect = lambda x: [1] * len(x)
        # "system" (6) + "You are a helpful assistant." (28) = 34
        # "user" (4) + "Hello world!" (12) = 16
        # Total = 50
        expected_tokens = len("system") + len("You are a helpful assistant.") + len("user") + len("Hello world!")
        self.assertEqual(ai_foundation._count_tokens_in_messages(messages), expected_tokens)

    def test_calculate_cost_gpt4(self):
        ai_foundation = AIFoundation()
        ai_foundation.model = "gpt-4-turbo"
        cost = ai_foundation._calculate_cost(1000)
        self.assertAlmostEqual(cost, 0.03) # 0.03 per 1k tokens

    def test_calculate_cost_gpt35(self):
        ai_foundation = AIFoundation()
        ai_foundation.model = "gpt-3.5-turbo"
        cost = ai_foundation._calculate_cost(1000)
        self.assertAlmostEqual(cost, 0.002) # 0.002 per 1k tokens

    @patch('solution.os.makedirs')
    @patch('solution.open', new_callable=mock_open)
    def test_save_session_log_success(self, mock_file_open, mock_makedirs):
        ai_foundation = AIFoundation()
        ai_foundation.conversation_log = [{"test": "log_entry"}]
        ai_foundation.session_stats['total_requests'] = 1
        ai_foundation.session_stats['total_tokens'] = 10
        ai_foundation.session_stats['total_cost'] = 0.0001

        filename = ai_foundation.save_session_log("test_log.json")

        mock_makedirs.assert_called_once_with('logs', exist_ok=True)
        mock_file_open.assert_called_once_with(os.path.join('logs', 'test_log.json'), 'w', encoding='utf-8')
        handle = mock_file_open()
        handle.write.assert_called_once()
        written_content = json.loads(handle.write.call_args[0][0])
        self.assertIn("session_info", written_content)
        self.assertIn("session_stats", written_content)
        self.assertIn("conversation_log", written_content)
        self.assertEqual(written_content["conversation_log"][0]["test"], "log_entry")
        self.assertIsNotNone(filename)
        self.mock_logger.info.assert_called_with(f"Session log saved to: {filename}")

    def test_get_session_stats(self):
        ai_foundation = AIFoundation()
        # Simulate some activity
        ai_foundation.session_stats['total_requests'] = 5
        ai_foundation.session_stats['total_tokens'] = 500
        ai_foundation.session_stats['total_cost'] = 0.015
        ai_foundation.session_stats['errors'] = 1
        ai_foundation.conversation_log = [{"id": 1}, {"id": 2}]

        # Ensure session_start is a datetime object for calculation
        ai_foundation.session_stats['session_start'] = (datetime.now() - timedelta(minutes=10)).isoformat()

        stats = ai_foundation.get_session_stats()

        self.assertEqual(stats['total_requests'], 5)
        self.assertEqual(stats['total_tokens'], 500)
        self.assertEqual(stats['errors'], 1)
        self.assertEqual(stats['interactions_logged'], 2)
        self.assertAlmostEqual(stats['average_tokens_per_request'], 100.0)
        self.assertAlmostEqual(stats['error_rate'], 20.0)
        self.assertGreater(stats['session_duration_seconds'], 0)
        self.assertGreater(stats['session_duration_minutes'], 0)

if __name__ == '__main__':
    unittest.main()
