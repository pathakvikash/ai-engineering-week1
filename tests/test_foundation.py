import unittest
from unittest.mock import patch, MagicMock
import os

os.environ["OPENAI_API_KEY"] = "test_api_key"
os.environ["PROVIDER"] = "openai"
os.environ["MODEL"] = "gpt-4"

from src.core.foundation import AIFoundation


class TestAIFoundation(unittest.TestCase):

    def setUp(self):
        patcher1 = patch("src.core.foundation.load_dotenv")
        patcher2 = patch("src.core.foundation.openai.OpenAI")
        patcher3 = patch("src.core.foundation.tiktoken.encoding_for_model")
        patcher4 = patch("src.core.foundation.logging.getLogger")

        self.mock_load_dotenv = patcher1.start()
        self.mock_openai = patcher2.start()
        self.mock_tiktoken = patcher3.start()
        self.mock_logger = patcher4.start()

        self.addCleanup(patcher1.stop)
        self.addCleanup(patcher2.stop)
        self.addCleanup(patcher3.stop)
        self.addCleanup(patcher4.stop)

        mock_encoding = MagicMock()
        mock_encoding.encode.side_effect = lambda x: [1] * len(x)
        self.mock_tiktoken.return_value = mock_encoding

        self.ai = AIFoundation()

    def test_initialization_openai(self):
        self.assertEqual(self.ai.provider, "openai")
        self.assertEqual(self.ai.model, "gpt-4")
        self.assertIsNotNone(self.ai.client)
        self.assertIsNotNone(self.ai.encoding)

    def test_count_tokens_in_messages(self):
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Hello world!"},
        ]
        expected = len("system") + len("You are a helpful assistant.") + len("user") + len("Hello world!")
        self.assertEqual(self.ai._count_tokens_in_messages(messages), expected)

    def test_calculate_cost_gpt4(self):
        self.ai.model = "gpt-4-turbo"
        self.assertAlmostEqual(self.ai._calculate_cost(1000), 0.03)

    def test_calculate_cost_gpt35(self):
        self.ai.model = "gpt-3.5-turbo"
        self.assertAlmostEqual(self.ai._calculate_cost(1000), 0.002)


if __name__ == "__main__":
    unittest.main()
