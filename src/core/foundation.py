import os
import json
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from dotenv import load_dotenv
import openai
import tiktoken


class AIFoundation:
    def __init__(self, model: str = None, provider: str = None, debug: bool = False):
        load_dotenv()
        self.debug = debug or os.getenv("DEBUG", "False").lower() == "true"
        self.provider = (provider or os.getenv("PROVIDER", "openai")).lower()

        default_models = {
            "openai": "gpt-4",
            "ollama": "llama3",
            "google": "gemini-pro",
        }
        self.model = model or os.getenv("MODEL", default_models.get(self.provider, "gpt-4"))

        self.client = self._init_client()

        try:
            self.encoding = tiktoken.encoding_for_model(self.model)
        except Exception:
            self.encoding = tiktoken.get_encoding("cl100k_base")

        self.conversation_log: List[Dict[str, Any]] = []
        self.session_stats = {
            "total_requests": 0,
            "total_tokens": 0,
            "total_cost": 0.0,
            "errors": 0,
            "session_start": datetime.now().isoformat(),
        }

        self._setup_logging()
        if hasattr(self, "logger"):
            self.logger.info(f"AIFoundation initialized with model: {self.model}")

    def _init_client(self):
        if self.provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in environment variables")
            return openai.OpenAI(api_key=api_key)
        elif self.provider == "ollama":
            return openai.OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    def _setup_logging(self):
        log_level = logging.DEBUG if self.debug else logging.INFO
        os.makedirs("logs", exist_ok=True)
        self.logger = logging.getLogger("AIFoundation")
        self.logger.setLevel(log_level)
        self.logger.handlers.clear()

        file_handler = logging.FileHandler(
            f'logs/ai_foundation_{datetime.now().strftime("%Y%m%d")}.log'
        )
        file_handler.setLevel(log_level)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)

    def test_connection(self) -> Dict[str, Any]:
        test_start = datetime.now()
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant."},
                    {
                        "role": "user",
                        "content": "Hello! Please confirm you can receive this message with a brief response.",
                    },
                ],
                max_tokens=50,
                temperature=0.3,
            )
            test_duration = (datetime.now() - test_start).total_seconds()
            ai_response = response.choices[0].message.content
            tokens_used = response.usage.total_tokens

            self.session_stats["total_requests"] += 1
            self.session_stats["total_tokens"] += tokens_used
            self.session_stats["total_cost"] += self._calculate_cost(tokens_used)

            self.logger.info(
                f"API connection successful - Duration: {test_duration:.2f}s, Tokens: {tokens_used}"
            )

            self._log_interaction(
                interaction_type="connection_test",
                user_input="Hello! Please confirm you can receive this message with a brief response.",
                ai_response=ai_response,
                tokens_used=tokens_used,
                duration=test_duration,
            )

            return {
                "success": True,
                "message": "API connection successful!",
                "response": ai_response,
                "model": self.model,
                "tokens_used": tokens_used,
                "duration_seconds": test_duration,
                "estimated_cost": self._calculate_cost(tokens_used),
            }

        except openai.AuthenticationError as e:
            return self._error_response("Authentication failed", "Please check your OPENAI_API_KEY in the .env file", e)
        except openai.RateLimitError as e:
            return self._error_response("Rate limit exceeded", "Please try again later or check your API usage", e)
        except openai.APITimeoutError as e:
            return self._error_response("Timeout", "The API request timed out. Please try again.", e)
        except Exception as e:
            return self._error_response("Unexpected error", "An unexpected error occurred", e)

    def basic_chat(
        self, user_message: str, system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        request_start = datetime.now()
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            else:
                messages.append(
                    {"role": "system", "content": "You are a helpful AI assistant."}
                )
            messages.append({"role": "user", "content": user_message})

            response = self.client.chat.completions.create(
                model=self.model, messages=messages, max_tokens=500, temperature=0.7
            )

            request_duration = (datetime.now() - request_start).total_seconds()
            ai_response = response.choices[0].message.content
            total_tokens = response.usage.total_tokens
            prompt_tokens = response.usage.prompt_tokens
            completion_tokens = response.usage.completion_tokens

            self.session_stats["total_requests"] += 1
            self.session_stats["total_tokens"] += total_tokens
            cost = self._calculate_cost(total_tokens)
            self.session_stats["total_cost"] += cost

            self._log_interaction(
                interaction_type="basic_chat",
                user_input=user_message,
                ai_response=ai_response,
                system_prompt=system_prompt,
                tokens_used=total_tokens,
                duration=request_duration,
            )

            self.logger.info(
                f"Chat successful - Tokens: {total_tokens}, Duration: {request_duration:.2f}s"
            )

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
                    "timestamp": request_start.isoformat(),
                },
            }

        except Exception as e:
            request_duration = (datetime.now() - request_start).total_seconds()
            self.logger.error(f"Chat request failed: {str(e)}")
            self.session_stats["errors"] += 1
            return {
                "success": False,
                "response": "I apologize, but I encountered an error processing your request. Please try again.",
                "error": str(e),
                "metadata": {
                    "duration_seconds": request_duration,
                    "timestamp": request_start.isoformat(),
                },
            }

    def _error_response(self, error_type: str, message: str, exception: Exception) -> Dict[str, Any]:
        self.logger.error(f"{error_type} - {message}")
        self.session_stats["errors"] += 1
        return {
            "success": False,
            "error": error_type,
            "message": message,
            "details": str(exception),
        }

    def _count_tokens_in_messages(self, messages: List[Dict[str, str]]) -> int:
        total = 0
        for msg in messages:
            total += len(self.encoding.encode(msg.get("role", "")))
            total += len(self.encoding.encode(msg.get("content", "")))
        return total

    def _calculate_cost(self, tokens: int) -> float:
        if "gpt-4" in self.model.lower():
            rate = 0.03
        else:
            rate = 0.002
        return (tokens / 1000) * rate

    def _log_interaction(
        self,
        interaction_type: str,
        user_input: str,
        ai_response: str,
        system_prompt: Optional[str] = None,
        tokens_used: int = 0,
        duration: float = 0,
    ):
        self.conversation_log.append({
            "timestamp": datetime.now().isoformat(),
            "interaction_type": interaction_type,
            "user_input": user_input,
            "ai_response": ai_response,
            "system_prompt": system_prompt,
            "model": self.model,
            "tokens_used": tokens_used,
            "duration_seconds": duration,
            "estimated_cost": self._calculate_cost(tokens_used),
        })

    def save_session_log(self, filename: Optional[str] = None) -> Optional[str]:
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join("logs", f"session_log_{timestamp}.json")

        os.makedirs("logs", exist_ok=True)
        if filename and not os.path.dirname(filename):
            filename = os.path.join("logs", filename)

        session_data = {
            "session_info": {
                "model": self.model,
                "session_start": self.session_stats["session_start"],
                "session_end": datetime.now().isoformat(),
            },
            "session_stats": self.session_stats,
            "conversation_log": self.conversation_log,
        }

        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(session_data, f, indent=2, ensure_ascii=False)
            self.logger.info(f"Session log saved to: {filename}")
            return filename
        except Exception as e:
            self.logger.error(f"Error saving session log: {e}")
            return None

    def get_session_stats(self) -> Dict[str, Any]:
        current_time = datetime.now()
        session_start = datetime.fromisoformat(self.session_stats["session_start"])
        session_duration = (current_time - session_start).total_seconds()
        stats = self.session_stats.copy()
        stats.update({
            "session_duration_seconds": session_duration,
            "session_duration_minutes": session_duration / 60,
            "interactions_logged": len(self.conversation_log),
            "average_tokens_per_request": self.session_stats["total_tokens"]
            / max(self.session_stats["total_requests"], 1),
            "error_rate": (
                self.session_stats["errors"]
                / max(self.session_stats["total_requests"], 1)
                * 100
            )
            if self.session_stats["total_requests"] > 0
            else 0,
        })
        return stats
