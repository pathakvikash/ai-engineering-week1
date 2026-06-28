"""
Day 1 Exercise Template - AI Engineering Foundation
Complete this template step by step following the README instructions.
"""

import os
from typing import Dict, Any, Optional, List
import logging
import json
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI
import tiktoken

# TODO: Step 1 - Complete the AIFoundation class initialization
class AIFoundation:
    """
    Foundation class for AI development - Day 1 Exercise
    
    Students: Complete the missing methods and add proper error handling
    """
    
    def __init__(self, model: str = None, provider: str = None, debug: bool = False):
        """
        TODO: Initialize the AI Foundation class
        
        Requirements:
        1. Load environment variables using load_dotenv()
        2. Set up model configuration (default to gpt-4)
        3. Initialize OpenAI client with error handling
        4. Set up token encoding using tiktoken
        5. Initialize session tracking variables
        6. Set up logging system
        """
        # Your code here
       # Step 1: Load environment
        load_dotenv()
        self.debug = debug or os.getenv('DEBUG', 'false').lower() == 'true'

        # Step 2: Choose provider
        self.provider = (provider or os.getenv('PROVIDER', 'openai')).lower()

        # Step 3: Select default model per provider
        default_models = {
            'openai': 'gpt-4',
            'google': 'gemini-pro',
            'ollama': 'llama3'
        }
        self.model = model or os.getenv('MODEL', default_models[self.provider])

        # Step 4: Initialize appropriate client
        self.client = self._init_client()
        try:
            self.encoding = tiktoken.encoding_for_model(self.model)
        except KeyError:
            logging.warning(f"tiktoken: model '{self.model}' not found, using cl100k_base as fallback")
            self.encoding = tiktoken.get_encoding("cl100k_base")
        # Step 5: Setup logging
        logging.basicConfig(level=logging.DEBUG if self.debug else logging.INFO)
        logging.info(f"Initialized AI client with provider={self.provider}, model={self.model}")

    def _init_client(self):
        if self.provider == 'openai':
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                raise ValueError("Missing OPENAI_API_KEY")
            return OpenAI(api_key=api_key) # type: ignore

        elif self.provider == 'ollama':
            return OpenAI(
                base_url='http://localhost:11434/v1',
                api_key='ollama'  # dummy key required by client
            ) # type: ignore

        elif self.provider == 'google':
            # from openai import OpenAI  # will swap later with real Google client
            api_key = os.getenv('GOOGLE_API_KEY')
            if not api_key:
                raise ValueError("Missing GOOGLE_API_KEY")
            # Placeholder: we’ll replace this with Google's actual client later
            return OpenAI(api_key=api_key, base_url='https://generativelanguage.googleapis.com')

        else:
            raise ValueError(f"Unsupported provider: {self.provider}")        
    def count_tokens(self, messages: list) -> int:
        """
        Count the number of tokens in a list of chat messages (OpenAI format).
        Only works for OpenAI-compatible models.
        """
        if self.provider not in ['openai', 'ollama']:
            raise NotImplementedError("Token counting only supported for OpenAI-compatible models.")
    
        tokens_per_message = 3  # approx for gpt-3.5/gpt-4
        tokens_per_name = 1     # if 'name' is in message
        total_tokens = 0
    
        for message in messages:
            total_tokens += tokens_per_message
            for key, value in message.items():
                total_tokens += len(self.encoding.encode(value))
                if key == "name":
                    total_tokens += tokens_per_name
    
        total_tokens += 3  # for reply priming
        return total_tokens


    def _setup_logging(self):
        """
        TODO: Set up comprehensive logging system
        
        Requirements:
        1. Create logs directory if it doesn't exist
        2. Set up file and console handlers
        3. Use appropriate log levels (DEBUG if debug=True)
        4. Format log messages with timestamp and level
        """
        # Your code here
        pass
    def test_connection(self) -> Dict[str, Any]:
        """
        TODO: Test API connection with comprehensive error handling
        
        Requirements:
        1. Make a simple chat completion request
        2. Handle all possible OpenAI exceptions
        3. Track timing and token usage
        4. Return structured response with success/failure info
        5. Log the interaction
        """
        # Your code here
        pass  
    def basic_chat(self, user_message: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        TODO: Implement basic chat functionality
        
        Requirements:
        1. Prepare messages with system and user prompts
        2. Make API call with proper parameters
        3. Handle errors gracefully
        4. Track tokens and cost
        5. Log the interaction
        6. Return structured response
        """
        # Your code here
        pass
    def _count_tokens_in_messages(self, messages: List[Dict[str, str]]) -> int:
        """
        TODO: Count tokens in message list
        Hint: Use self.encoding.encode() for each message part
        """
        # Your code here
        pass
    def _calculate_cost(self, tokens: int) -> float:
        """
        TODO: Calculate estimated cost based on model and tokens
        
        Approximate pricing (check OpenAI for current rates):
        - GPT-4: $0.03 per 1K tokens
        - GPT-3.5-turbo: $0.002 per 1K tokens
        """
        # Your code here
        pass
    def save_session_log(self, filename: Optional[str] = None) -> Optional[str]:
        """
        TODO: Save session data to JSON file
        
        Requirements:
        1. Create filename if not provided
        2. Ensure directory exists
        3. Save session stats and conversation log
        4. Handle file write errors
        """
        # Your code here
        pass
    def get_session_stats(self) -> Dict[str, Any]:
        """
        TODO: Calculate and return session statistics
        
        Should include:
        - Total requests, tokens, cost
        - Session duration
        - Error rate
        - Average tokens per request
        """
        # Your code here
        pass

# TODO: Step 2 - Complete the main function to test your implementation
def main():
    """
    Test your AIFoundation implementation
    
    TODO: Complete this function to:
    1. Initialize AIFoundation
    2. Test connection
    3. Run several chat examples
    4. Display session statistics
    5. Save session log
    """
    print("🚀 Day 1: AI Engineering Foundation - Exercise")
    print("=" * 50)
    
    # Initialize AI Foundation
    ai = AIFoundation(model='llama3.2:1b', provider='ollama', debug=True)
    print("✅ AI Foundation initialized successfully", ai.model)
    
    # Your test code here
    pass

if __name__ == "__main__":
    main()

# EXERCISE CHECKLIST:
# □ Environment variables loaded correctly
# □ OpenAI client initialized with error handling
# □ Token counting works properly
# □ Connection test passes
# □ Basic chat functionality works
# □ Error handling covers all OpenAI exceptions
# □ Logging system creates files and console output
# □ Session statistics calculated correctly
# □ Session log saved to JSON file
# □ Cost estimation implemented
# □ All tests in main() function pass

"""
SUBMISSION REQUIREMENTS:
1. Complete all TODO sections
2. Run the code successfully
3. Generate a session log file
4. Test with at least 3 different prompts
5. Handle at least one error scenario (invalid API key, etc.)
6. Document any issues or questions in comments

EVALUATION CRITERIA:
- Code completeness (40%)
- Error handling quality (25%)
- Code organization and comments (20%)
- Successful execution (15%)
"""