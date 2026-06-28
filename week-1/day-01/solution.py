"""
Day 1 Solution - AI Engineering Foundation
Complete implementation following 2024 best practices
"""

import os
import json
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from dotenv import load_dotenv
import openai
import tiktoken

class AIFoundation:
    """
    Foundation class for AI development - Day 1 Solution
    
    This class demonstrates:
    - Modern OpenAI API integration (2024 best practices)
    - Comprehensive error handling
    - Logging and session management
    - Token counting and cost tracking
    - Reusable design patterns
    """
    def __init__(self, model: str = None, provider: str = None, debug: bool = False):
        """Initialize AI Foundation with secure configuration"""
        # Load environment variables
        load_dotenv()
        # Configuration
        self.debug = debug or os.getenv('DEBUG', 'False').lower() == 'true'

        self.provider = (provider or os.getenv('PROVIDER', 'openai')).lower()

        default_models = {
            'openai': 'gpt-4',
            'ollama': 'llama3',
            'google': 'gemini-pro' # Placeholder for future Google integration
        }
        self.model = model or os.getenv('MODEL', default_models.get(self.provider, 'gpt-4'))

        # Initialize OpenAI client with error handling
        try:
            if self.provider == 'openai':
                api_key = os.getenv('OPENAI_API_KEY')
                if not api_key:
                    raise ValueError("OPENAI_API_KEY not found in environment variables")
                self.client = openai.OpenAI(api_key=api_key)
            elif self.provider == 'ollama':
                self.client = openai.OpenAI(base_url='http://localhost:11434/v1', api_key='ollama') # dummy key
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")
        except Exception as e:
            self._log_error(f"Failed to initialize OpenAI client: {str(e)}")
            raise
        # Initialize token encoding for cost tracking
        try:
            self.encoding = tiktoken.encoding_for_model(self.model)
        except Exception as e:
            # Fallback to cl100k_base encoding
            self.encoding = tiktoken.get_encoding("cl100k_base")
            print(f"Warning: Could not get encoding for {self.model}, using fallback")
        # Session management
        self.conversation_log = []
        self.session_stats = {
            'total_requests': 0,
            'total_tokens': 0,
            'total_cost': 0.0,
            'errors': 0,
            'session_start': datetime.now().isoformat()
        }
        # Setup logging
        self._setup_logging()
        if hasattr(self, 'logger'): # Ensure logger is initialized before use
            self.logger.info(f"AIFoundation initialized with model: {self.model}")
    def _setup_logging(self):
        """Setup comprehensive logging system"""
        log_level = logging.DEBUG if self.debug else logging.INFO
        # Create logs directory
        os.makedirs('logs', exist_ok=True)
        # Setup logger
        self.logger = logging.getLogger('AIFoundation')
        self.logger.setLevel(log_level)
        # Clear existing handlers
        self.logger.handlers.clear()
        # File handler
        file_handler = logging.FileHandler(
            f'logs/ai_foundation_{datetime.now().strftime("%Y%m%d")}.log'
        )
        file_handler.setLevel(log_level)
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        # Add handlers
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    def test_connection(self) -> Dict[str, Any]:
        """
        Test API connection with comprehensive diagnostics
        
        Returns:
            Dict containing connection status, model info, and diagnostics
        """
        test_start = datetime.now()
        try:
            # Simple test request
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant."},
                    {"role": "user", "content": "Hello! Please confirm you can receive this message with a brief response."}
                ],
                max_tokens=50,
                temperature=0.3
            )
            test_duration = (datetime.now() - test_start).total_seconds()
            # Extract response details
            ai_response = response.choices[0].message.content
            tokens_used = response.usage.total_tokens
            # Update session stats
            self.session_stats['total_requests'] += 1
            self.session_stats['total_tokens'] += tokens_used
            self.session_stats['total_cost'] += self._calculate_cost(tokens_used)
            # Log successful connection
            if hasattr(self, 'logger'):
                self.logger.info(f"API connection successful - Duration: {test_duration:.2f}s, Tokens: {tokens_used}")
            
            # Log the interaction
            self._log_interaction(
                interaction_type="connection_test",
                user_input="Hello! Please confirm you can receive this message with a brief response.",
                ai_response=ai_response,
                tokens_used=tokens_used,
                duration=test_duration
            )
            
            return {
                "success": True,
                "message": "API connection successful!",
                "response": ai_response,
                "model": self.model,
                "tokens_used": tokens_used,
                "duration_seconds": test_duration,
                "estimated_cost": self._calculate_cost(tokens_used)
            }
            
        except openai.AuthenticationError as e:
            self._log_error("Authentication failed - check your API key")
            self.session_stats['errors'] += 1
            return {
                "success": False,
                "error": "Authentication failed",
                "message": "Please check your OPENAI_API_KEY in the .env file",
                "details": str(e)
            }
            
        except openai.RateLimitError as e:
            self._log_error("Rate limit exceeded")
            self.session_stats['errors'] += 1
            return {
                "success": False,
                "error": "Rate limit exceeded",
                "message": "Please try again later or check your API usage",
                "details": str(e)
            }
        except openai.APITimeoutError as e:
            self._log_error("API timeout")
            self.session_stats['errors'] += 1
            return {
                "success": False,
                "error": "Timeout",
                "message": "The API request timed out. Please try again.",
                "details": str(e)
            }
        except Exception as e:
            self._log_error(f"Unexpected error during connection test: {str(e)}")
            self.session_stats['errors'] += 1
            return {
                "success": False,
                "error": "Unexpected error",
                "message": "An unexpected error occurred",
                "details": str(e)
            }
    def basic_chat(self, user_message: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Basic chat functionality with comprehensive error handling and logging
        
        Args:
            user_message: The user's input message
            system_prompt: Optional system prompt to guide behavior
            
        Returns:
            Dict containing response data, success status, and metadata
        """
        request_start = datetime.now()
        
        try:
            # Prepare messages
            messages = []
            
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            else:
                messages.append({"role": "system", "content": "You are a helpful AI assistant."})
            
            messages.append({"role": "user", "content": user_message})
            
            # Count input tokens for cost estimation
            input_tokens = self._count_tokens_in_messages(messages)
            
            # Make API call
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            
            request_duration = (datetime.now() - request_start).total_seconds()
            
            # Extract response data
            ai_response = response.choices[0].message.content
            total_tokens = response.usage.total_tokens
            prompt_tokens = response.usage.prompt_tokens
            completion_tokens = response.usage.completion_tokens
            
            # Update session stats
            self.session_stats['total_requests'] += 1
            self.session_stats['total_tokens'] += total_tokens
            cost = self._calculate_cost(total_tokens)
            self.session_stats['total_cost'] += cost
            
            # Log interaction
            self._log_interaction(
                interaction_type="basic_chat",
                user_input=user_message,
                ai_response=ai_response,
                system_prompt=system_prompt,
                tokens_used=total_tokens,
                duration=request_duration
            )
            
            if hasattr(self, 'logger'):
                self.logger.info(f"Chat successful - Tokens: {total_tokens}, Duration: {request_duration:.2f}s")
            
            return {
                "success": True,
                "response": ai_response,
                "metadata": {
                    "model": self.model,
                    "total_tokens": total_tokens,
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "estimated_cost": cost,
                    "duration_seconds": request_duration,
                    "timestamp": request_start.isoformat()
                }
            }
            
        except Exception as e:
            request_duration = (datetime.now() - request_start).total_seconds()
            self._log_error(f"Chat request failed: {str(e)}")
            self.session_stats['errors'] += 1
            
            return {
                "success": False,
                "response": "I apologize, but I encountered an error processing your request. Please try again.",
                "error": str(e),
                "metadata": {
                    "duration_seconds": request_duration,
                    "timestamp": request_start.isoformat()
                }
            }
    
    def _count_tokens_in_messages(self, messages: List[Dict[str, str]]) -> int:
        """Count tokens in a list of messages"""
        total_tokens = 0
        for message in messages:
            # Add tokens for role and content
            total_tokens += len(self.encoding.encode(message.get("role", "")))
            total_tokens += len(self.encoding.encode(message.get("content", "")))
        return total_tokens
    
    def _calculate_cost(self, tokens: int) -> float:
        """
        Calculate estimated cost for API usage
        Note: Prices are approximate and may change. Check OpenAI pricing for current rates.
        """
        # GPT-4 pricing (approximate, as of January 2025)
        if "gpt-4" in self.model.lower():
            cost_per_1k_tokens = 0.03  # Input tokens
            return (tokens / 1000) * cost_per_1k_tokens
        else:
            # GPT-3.5-turbo pricing
            cost_per_1k_tokens = 0.002
            return (tokens / 1000) * cost_per_1k_tokens
    
    def _log_interaction(self, interaction_type: str, user_input: str, 
                        ai_response: str, system_prompt: Optional[str] = None,
                        tokens_used: int = 0, duration: float = 0):
        """Log interactions for learning and debugging purposes"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "interaction_type": interaction_type,
            "user_input": user_input,
            "ai_response": ai_response,
            "system_prompt": system_prompt,
            "model": self.model,
            "tokens_used": tokens_used,
            "duration_seconds": duration,
            "estimated_cost": self._calculate_cost(tokens_used)
        }
        
        self.conversation_log.append(log_entry)
    
    def _log_error(self, message: str):
        """Log error messages"""
        if hasattr(self, 'logger'):
            self.logger.error(message)
        else:
            print(f"ERROR: {message}")
    
    def _log_warning(self, message: str):
        """Log warning messages"""
        if hasattr(self, 'logger'):
            self.logger.warning(message)
        else:
            print(f"WARNING: {message}")
    
    def save_session_log(self, filename: Optional[str] = None) -> Optional[str]:
        """Save complete session log to file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_dir = "logs"
            filename = os.path.join(log_dir, f"session_log_{timestamp}.json")
        
        # Ensure logs directory exists
        os.makedirs('logs', exist_ok=True)
        # If a filename is provided without a path, prepend the logs directory
        if filename and not os.path.dirname(filename):
            filename = os.path.join('logs', filename)
        
        session_data = {
            "session_info": {
                "model": self.model,
                "session_start": self.session_stats['session_start'],
                "session_end": datetime.now().isoformat()
            },
            "session_stats": self.session_stats,
            "conversation_log": self.conversation_log
        }
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, indent=2, ensure_ascii=False)
            
            if hasattr(self, 'logger'):
                self.logger.info(f"Session log saved to: {filename}")
            print(f"📝 Session log saved to: {filename}")
            return filename
            
        except Exception as e:
            self._log_error(f"Error saving session log: {e}")
            print(f"❌ Error saving log: {e}")
            return None
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Get comprehensive session statistics"""
        current_time = datetime.now()
        session_start = datetime.fromisoformat(self.session_stats['session_start'])
        session_duration = (current_time - session_start).total_seconds()
        
        stats = self.session_stats.copy()
        stats.update({
            "session_duration_seconds": session_duration,
            "session_duration_minutes": session_duration / 60,
            "interactions_logged": len(self.conversation_log),
            "average_tokens_per_request": (
                self.session_stats['total_tokens'] / max(self.session_stats['total_requests'], 1)
            ),
            "error_rate": (
                self.session_stats['errors'] / max(self.session_stats['total_requests'], 1) * 100
            ) if self.session_stats['total_requests'] > 0 else 0
        })
        
        return stats

def main():
    """
    Main function demonstrating Day 1 learning objectives
    This shows practical usage of the AIFoundation class
    """
    print("🚀 Day 1: AI Engineering Foundation - Solution")
    print("=" * 50)
    
    # Initialize AI Foundation
    try:
        ai = AIFoundation(model='llama3.2:1b', provider='ollama', debug=True) # Example for Ollama
        print("✅ AI Foundation initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize AI Foundation: {e}")
        print("\nPlease check:")
        print("1. Your .env file contains a valid OPENAI_API_KEY")
        print("2. You have internet connectivity")
        print("3. Your OpenAI account has available credits")
        return
    
    # Test 1: Connection Test
    print("\n1. Testing API Connection...")
    connection_result = ai.test_connection()
    
    if connection_result["success"]:
        print(f"✅ Connection successful!")
        print(f"   Model: {connection_result['model']}")
        print(f"   Response: {connection_result['response']}")
        print(f"   Tokens used: {connection_result['tokens_used']}")
        print(f"   Estimated cost: ${connection_result['estimated_cost']:.6f}")
    else:
        print(f"❌ Connection failed: {connection_result['message']}")
        print("Please check your configuration and try again.")
        return
    
    # Test 2: Basic Chat Functionality
    print("\n2. Testing Basic Chat Functionality...")
    
    test_messages = [
        "What is artificial intelligence?",
        "Explain what an AI Engineer does in 2025.",
        "What are the key skills needed for AI development?"
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n   Test {i}/3:")
        print(f"   👤 User: {message}")
        
        result = ai.basic_chat(message)
        
        if result["success"]:
            print(f"   🤖 AI: {result['response']}")
            print(f"   📊 Tokens: {result['metadata']['total_tokens']}, "
                  f"Cost: ${result['metadata']['estimated_cost']:.6f}")
        else:
            print(f"   ❌ Error: {result['error']}")
    
    # Test 3: System Prompt Usage
    print("\n3. Testing Custom System Prompts...")
    system_prompt = """You are an expert AI engineering instructor with 10 years of experience. 
    Provide concise, practical advice focused on real-world applications. 
    Always include actionable next steps."""
    
    result = ai.basic_chat(
        "What should I focus on learning first in AI engineering?", 
        system_prompt
    )
    
    if result["success"]:
        print(f"🎓 Expert AI Instructor: {result['response']}")
        print(f"📊 Tokens: {result['metadata']['total_tokens']}")
    
    # Test 4: Session Management and Analytics
    print("\n4. Session Analytics...")
    stats = ai.get_session_stats()
    
    print(f"📈 Session Statistics:")
    print(f"   • Total requests: {stats['total_requests']}")
    print(f"   • Total tokens used: {stats['total_tokens']}")
    print(f"   • Total estimated cost: ${stats['total_cost']:.6f}")
    print(f"   • Session duration: {stats['session_duration_minutes']:.1f} minutes")
    print(f"   • Average tokens per request: {stats['average_tokens_per_request']:.1f}")
    print(f"   • Error rate: {stats['error_rate']:.1f}%")
    
    # Save session log
    print("\n5. Saving Session Data...")
    log_file = ai.save_session_log()
    
    if log_file:
        print(f"📁 Session data saved successfully")
    
    # Success summary
    print("\n" + "=" * 50)
    print("🎉 Day 1 Complete! You have successfully:")
    print("✅ Set up your AI development environment")
    print("✅ Made your first API calls with error handling")
    print("✅ Implemented comprehensive logging and analytics")
    print("✅ Created a foundation for future development")
    print("✅ Learned modern AI engineering best practices")
    
    print(f"\n📚 Ready for Day 2: Prompt Engineering Fundamentals")
    print("💡 Your foundation class will be extended with advanced prompting techniques!")

if __name__ == "__main__":
    main()

