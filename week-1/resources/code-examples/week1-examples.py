
# Week 1 Code Examples - AI Engineering Foundation
# Complete examples demonstrating all Week 1 concepts for reference and learning.

import os
import openai
import asyncio
import aiohttp
import tiktoken
from dotenv import load_dotenv
from datetime import datetime
from typing import Dict, List, Any, Optional
import json
import logging
from dataclasses import dataclass, field
from enum import Enum
import time

# Load environment variables
load_dotenv()

# =============================================================================
# DAY 1: FOUNDATION EXAMPLE
# =============================================================================

class SimpleAIFoundation:
    """Simple example demonstrating Day 1 concepts"""
    
    def __init__(self, model: str = "gpt-3.5-turbo"):
        self.client = openai.OpenAI()
        self.model = model
        self.session_data = []
        
        # Setup basic logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    async def basic_chat(self, message: str) -> Dict[str, Any]:
        """Basic chat with error handling and logging"""
        try:
            start_time = time.time()
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": message}],
                max_tokens=150
            )
            
            duration = time.time() - start_time
            result = {
                "response": response.choices[0].message.content,
                "tokens_used": response.usage.total_tokens,
                "duration": duration,
                "success": True
            }
            
            # Log the interaction
            self.session_data.append({
                "timestamp": datetime.now().isoformat(),
                "input": message,
                "output": result["response"],
                "tokens": result["tokens_used"]
            })
            
            self.logger.info(f"Chat completed: {result['tokens_used']} tokens, {duration:.2f}s")
            return result
            
        except Exception as e:
            self.logger.error(f"Chat failed: {str(e)}")
            return {
                "response": "I encountered an error processing your request.",
                "error": str(e),
                "success": False
            }
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Get session statistics"""
        if not self.session_data:
            return {"no_data": True}
        
        total_tokens = sum(item["tokens"] for item in self.session_data)
        return {
            "total_interactions": len(self.session_data),
            "total_tokens": total_tokens,
            "estimated_cost": total_tokens * 0.002 / 1000,  # Rough estimate
            "session_start": self.session_data[0]["timestamp"] if self.session_data else None
        }

# =============================================================================
# DAY 2: PROMPT ENGINEERING EXAMPLE
# =============================================================================

class PromptEngineeringExample:
    """Examples of different prompting strategies"""
    
    def __init__(self):
        self.client = openai.OpenAI()
        self.model = "gpt-3.5-turbo"
    
    async def zero_shot_example(self, task: str, content: str) -> str:
        """Zero-shot prompting example"""
        prompt = f"""
        Task: {task}
        
        Content: {content}
        
        Please complete this task with a clear, helpful response.
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200
        )
        
        return response.choices[0].message.content
    
    async def few_shot_example(self, task: str, examples: List[Dict], new_input: str) -> str:
        """Few-shot prompting example"""
        prompt = f"Task: {task}\n\nHere are some examples:\n\n"
        
        for i, example in enumerate(examples, 1):
            prompt += f"Example {i}:\n"
            prompt += f"Input: {example['input']}\n"
            prompt += f"Output: {example['output']}\n\n"
        
        prompt += f"Now apply the same pattern:\nInput: {new_input}\nOutput:"
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200
        )
        
        return response.choices[0].message.content
    
    async def chain_of_thought_example(self, problem: str) -> str:
        """Chain-of-thought prompting example"""
        prompt = f"""
        Let's solve this step by step.
        
        Problem: {problem}
        
        Step 1: First, I need to understand what's being asked.
        Step 2: Then, I'll break down the problem into parts.
        Step 3: Next, I'll work through each part systematically.
        Step 4: Finally, I'll provide a clear answer.
        
        Let me work through this:
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.3
        )
        
        return response.choices[0].message.content
    
    async def template_example(self, template_type: str, variables: Dict[str, str]) -> str:
        """Template-based prompting example"""
        templates = {
            "analysis": """
            Analyze the following {content_type}: {content}
            
            Focus on: {analysis_criteria}
            
            Please provide your analysis in the following format:
            - Summary: Brief overview
            - Key Points: Main findings
            - Recommendations: Suggested actions
            """,
            
            "explanation": """
            Explain {topic} to someone with {expertise_level} level knowledge.
            
            Make sure to:
            - Use {tone} tone
            - Include {key_elements}
            - Keep it {length}
            """
        }
        
        if template_type not in templates:
            return "Template not found"
        
        prompt = templates[template_type].format(**variables)
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400
        )
        
        return response.choices[0].message.content

# =============================================================================  
# DAY 3: ADVANCED PROMPTING EXAMPLE
# =============================================================================

class AdvancedPromptingExample:
    """Advanced prompting techniques"""
    
    def __init__(self):
        self.client = openai.OpenAI()
        self.model = "gpt-4"
    
    async def role_based_prompting(self, role: str, expertise: str, query: str) -> str:
        """Role-based prompting example"""
        system_prompt = f"""
        You are a {role} with {expertise} years of experience.
        
        Your characteristics:
        - Deep expertise in your field
        - Practical, actionable advice
        - Professional communication style
        - Evidence-based reasoning
        
        Approach each question with the perspective and knowledge that your role would have.
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ],
            max_tokens=400
        )
        
        return response.choices[0].message.content
    
    async def tree_of_thought_example(self, problem: str) -> Dict[str, Any]:
        """Tree-of-thought prompting example"""
        prompt = f"""
        Problem: {problem}
        
        Let's explore multiple approaches to solve this:
        
        Path A (Conservative approach):
        - What would be the safest, most traditional solution?
        - What are the pros and cons?
        
        Path B (Creative approach):
        - What innovative or unconventional solutions could work?
        - What unique advantages might these have?
        
        Path C (Systematic approach):
        - What methodical, step-by-step process would ensure thoroughness?
        - How can we minimize risk while maximizing effectiveness?
        
        Now, let me evaluate these paths and recommend the best approach.
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
            temperature=0.7
        )
        
        return {
            "analysis": response.choices[0].message.content,
            "approach": "tree_of_thought",
            "problem": problem
        }
    
    async def self_consistency_example(self, problem: str, attempts: int = 3) -> Dict[str, Any]:
        """Self-consistency prompting example"""
        prompt = f"""
        Solve this problem step by step: {problem}
        
        Make sure to show your reasoning clearly and double-check your work.
        """
        
        responses = []
        for i in range(attempts):
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.7  # Some randomness for different approaches
            )
            responses.append(response.choices[0].message.content)
        
        # Analyze consistency
        consistency_check = f"""
        I got these {attempts} different responses to the same problem:
        
        """ + "\n\n".join([f"Response {i+1}: {resp}" for i, resp in enumerate(responses)]) + f"""
        
        Please analyze these responses and provide:
        1. The most consistent answer across all responses
        2. Any significant discrepancies
        3. Your confidence level in the final answer
        """
        
        final_response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": consistency_check}],
            max_tokens=400
        )
        
        return {
            "individual_responses": responses,
            "consistency_analysis": final_response.choices[0].message.content,
            "approach": "self_consistency"
        }

# =============================================================================
# DAY 4: PRODUCTION ARCHITECTURE EXAMPLE  
# =============================================================================

class ProductionAIClient:
    """Production-ready AI client with advanced features"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.client = openai.OpenAI()
        self.session = None
        self.metrics = {
            "requests": 0,
            "successes": 0,
            "failures": 0,
            "total_tokens": 0,
            "total_cost": 0.0
        }
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def chat_with_retry(self, messages: List[Dict], max_retries: int = 3) -> Dict[str, Any]:
        """Chat with exponential backoff retry"""
        self.metrics["requests"] += 1
        
        for attempt in range(max_retries + 1):
            try:
                start_time = time.time()
                
                response = self.client.chat.completions.create(
                    model=self.config.get("model", "gpt-3.5-turbo"),
                    messages=messages,
                    max_tokens=self.config.get("max_tokens", 500),
                    temperature=self.config.get("temperature", 0.7)
                )
                
                duration = time.time() - start_time
                tokens_used = response.usage.total_tokens
                cost = self._calculate_cost(tokens_used)
                
                # Update metrics
                self.metrics["successes"] += 1
                self.metrics["total_tokens"] += tokens_used
                self.metrics["total_cost"] += cost
                
                result = {
                    "response": response.choices[0].message.content,
                    "tokens_used": tokens_used,
                    "cost": cost,
                    "duration": duration,
                    "attempt": attempt + 1,
                    "success": True
                }
                
                self.logger.info(f"Chat successful on attempt {attempt + 1}: {tokens_used} tokens, ${cost:.4f}")
                return result
                
            except openai.RateLimitError as e:
                if attempt < max_retries:
                    wait_time = (2 ** attempt) * 1.0  # Exponential backoff
                    self.logger.warning(f"Rate limited, waiting {wait_time}s before retry {attempt + 1}")
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    self.metrics["failures"] += 1
                    return {"error": "Rate limited after all retries", "success": False}
                    
            except Exception as e:
                if attempt < max_retries:
                    wait_time = (2 ** attempt) * 0.5
                    self.logger.warning(f"Request failed, retrying in {wait_time}s: {str(e)}")
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    self.metrics["failures"] += 1
                    return {"error": str(e), "success": False}
        
        self.metrics["failures"] += 1
        return {"error": "All retry attempts failed", "success": False}
    
    def _calculate_cost(self, tokens: int) -> float:
        """Calculate estimated cost"""
        # Simple cost calculation (adjust for actual model pricing)
        cost_per_1k_tokens = 0.002  # GPT-3.5-turbo approximate
        return (tokens / 1000) * cost_per_1k_tokens
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get performance metrics"""
        success_rate = (self.metrics["successes"] / self.metrics["requests"]) * 100 if self.metrics["requests"] > 0 else 0
        
        return {
            **self.metrics,
            "success_rate": f"{success_rate:.1f}%",
            "avg_cost_per_request": self.metrics["total_cost"] / max(self.metrics["requests"], 1)
        }

# =============================================================================
# OLLAMA EXAMPLE (using OpenAI client)
# =============================================================================

class OllamaAIClient:
    """Client for interacting with Ollama models using the OpenAI client"""

    def __init__(self, model: str = "llama2", base_url: str = "http://localhost:11434/v1"):
        self.model = model
        self.client = openai.AsyncOpenAI(
            base_url=base_url,
            api_key='ollama',  # required, but unused
        )
        self.logger = logging.getLogger(__name__)

    async def chat(self, messages: List[Dict]) -> Dict[str, Any]:
        """Chat with an Ollama model"""
        self.logger.info(f"Sending request to Ollama-compatible endpoint with model {self.model}")
        try:
            start_time = time.time()
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages
            )
            duration = time.time() - start_time

            result = {
                "response": response.choices[0].message.content,
                "duration": duration,
                "success": True
            }
            self.logger.info(f"Ollama chat completed in {duration:.2f}s")
            return result
        except Exception as e:
            self.logger.error(f"Ollama chat failed: {str(e)}")
            return {
                "response": "I encountered an error processing your request with Ollama.",
                "error": str(e),
                "success": False
            }

# =============================================================================
# DAY 5: SIMPLE AGENT EXAMPLE
# =============================================================================

class SimpleAIAgent:
    """Simple AI agent demonstrating basic agent concepts"""
    
    def __init__(self, name: str = "SimpleAgent"):
        self.name = name
        self.client = openai.OpenAI()
        self.model = "gpt-4"
        
        # Simple memory
        self.conversation_history = []
        self.user_preferences = {}
        
        # Agent personality
        self.personality = {
            "helpful": True,
            "analytical": True,
            "friendly": True
        }
    
    async def process_input(self, user_input: str, context: Dict = None) -> Dict[str, Any]:
        """Process user input and generate response"""
        
        # Step 1: Understand the input
        intent = await self._analyze_intent(user_input)
        
        # Step 2: Decide on action
        action = self._decide_action(intent, context)
        
        # Step 3: Execute action
        response = await self._execute_action(action, user_input, context)
        
        # Step 4: Learn from interaction
        self._learn_from_interaction(user_input, response, context)
        
        return {
            "response": response,
            "intent": intent,
            "action": action,
            "agent": self.name
        }
    
    async def _analyze_intent(self, user_input: str) -> str:
        """Analyze user intent"""
        analysis_prompt = f"""
        Analyze the intent of this user message: "{user_input}"
        
        Classify the intent as one of:
        - question (asking for information)
        - request (asking for action)
        - conversation (casual chat)
        - complaint (expressing dissatisfaction)
        - compliment (expressing satisfaction)
        
        Respond with just the classification.
        """
        
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": analysis_prompt}],
            max_tokens=50
        )
        
        return response.choices[0].message.content.strip().lower()
    
    def _decide_action(self, intent: str, context: Dict = None) -> str:
        """Decide what action to take"""
        action_map = {
            "question": "provide_information",
            "request": "fulfill_request", 
            "conversation": "engage_socially",
            "complaint": "address_concern",
            "compliment": "acknowledge_positively"
        }
        
        return action_map.get(intent, "default_response")
    
    async def _execute_action(self, action: str, user_input: str, context: Dict = None) -> str:
        """Execute the decided action"""
        
        # Build context-aware system prompt
        system_prompt = f"""
        You are {self.name}, a helpful AI assistant.
        
        Your personality traits:
        """ + "\n".join([f"- {trait}: {value}" for trait, value in self.personality.items()]) + f"""
        
        Current action: {action}
        
        Conversation history:
        """ + "\n".join([f"- {msg}" for msg in self.conversation_history[-3:]])  # Last 3 messages
        
        if self.user_preferences:
            system_prompt += f"\n\nUser preferences: {self.user_preferences}"
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ],
            max_tokens=300
        )
        
        return response.choices[0].message.content
    
    def _learn_from_interaction(self, user_input: str, response: str, context: Dict = None):
        """Simple learning from interaction"""
        
        # Update conversation history
        self.conversation_history.append(f"User: {user_input}")
        self.conversation_history.append(f"Agent: {response}")
        
        # Keep only recent history
        if len(self.conversation_history) > 10:
            self.conversation_history = self.conversation_history[-10:]
        
        # Simple preference learning (would be more sophisticated in production)
        if context and "user_feedback" in context:
            feedback = context["user_feedback"]
            if feedback == "positive":
                # Reinforce current approach
                pass
            elif feedback == "negative":
                # Note for improvement
                pass

# =============================================================================
# EXAMPLE USAGE AND TESTING
# =============================================================================

async def demo_week1_concepts():
    """Demonstrate all Week 1 concepts with examples"""
    
    print("🚀 Week 1 AI Engineering Concepts Demo")
    print("=" * 50)
    
    # Day 1: Foundation
    print("\n📅 Day 1: Foundation Example")
    foundation = SimpleAIFoundation()
    result = await foundation.basic_chat("What is artificial intelligence?")
    print(f"Response: {result['response'][:100]}...")
    print(f"Stats: {foundation.get_session_stats()}")
    
    # Day 2: Prompt Engineering
    print("\n📅 Day 2: Prompt Engineering Examples")
    prompt_engineer = PromptEngineeringExample()
    
    # Zero-shot
    zero_shot_result = await prompt_engineer.zero_shot_example(
        "Summarize", 
        "Artificial intelligence is transforming industries by automating complex tasks."
    )
    print(f"Zero-shot: {zero_shot_result}")
    
    # Few-shot
    examples = [
        {"input": "The weather is sunny", "output": "Positive"},
        {"input": "I'm feeling sad", "output": "Negative"}
    ]
    few_shot_result = await prompt_engineer.few_shot_example(
        "Sentiment analysis", 
        examples, 
        "I love this new restaurant!"
    )
    print(f"Few-shot: {few_shot_result}")
    
    # Day 3: Advanced Prompting
    print("\n📅 Day 3: Advanced Prompting Examples")
    advanced_prompting = AdvancedPromptingExample()
    
    role_result = await advanced_prompting.role_based_prompting(
        "Senior Software Engineer", 
        "10", 
        "How should I structure a Python AI project?"
    )
    print(f"Role-based: {role_result[:100]}...")
    
    # Day 4: Production Architecture
    print("\n📅 Day 4: Production Architecture Example")
    config = {
        "model": "gpt-3.5-turbo",
        "max_tokens": 100,
        "temperature": 0.7
    }
    
    async with ProductionAIClient(config) as client:
        messages = [{"role": "user", "content": "Hello!"}]
        prod_result = await client.chat_with_retry(messages)
        print(f"Production client: {prod_result}")
        print(f"Metrics: {client.get_metrics()}")
    
    # Ollama Example
    print("\n🦙 Ollama Example (using OpenAI client)")
    try:
        ollama_client = OllamaAIClient(model="llama2")
        messages = [{"role": "user", "content": "Why is the sky blue?"}]
        ollama_result = await ollama_client.chat(messages)
        if ollama_result["success"]:
            print(f"Ollama response: {ollama_result['response'][:100]}...")
        else:
            print(f"Ollama request failed: {ollama_result['error']}")
    except Exception as e:
        print(f"Could not run Ollama example: {e}")
        print("Please ensure Ollama is running and serving on http://localhost:11434")

    # Day 5: Simple Agent
    print("\n📅 Day 5: Simple Agent Example")
    agent = SimpleAIAgent("DemoAgent")
    agent_result = await agent.process_input(
        "Can you help me understand machine learning?",
        {"user_id": "demo_user"}
    )
    print(f"Agent response: {agent_result['response'][:100]}...")
    print(f"Detected intent: {agent_result['intent']}")
    print(f"Action taken: {agent_result['action']}")
    
    print("\n🎉 Week 1 Demo Complete!")

# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def validate_environment():
    """Validate that all required environment variables are set"""
    required_vars = ["OPENAI_API_KEY"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("Please set these in your .env file")
        return False
    
    print("✅ Environment validation passed")
    return True

def setup_example_logging():
    """Setup logging for examples"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('week1_examples.log')
        ]
    )

if __name__ == "__main__":
    # Setup
    setup_example_logging()
    
    if not validate_environment():
        exit(1)
    
    # Run the demo
    asyncio.run(demo_week1_concepts())