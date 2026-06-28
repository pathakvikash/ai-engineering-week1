# Day 1: AI Engineering Foundation & Environment Setup

## 🎯 Learning Objective
Build a complete AI development environment and create your first OpenAI API integration with proper error handling and logging.

## 📖 Context & Background (15 min)

### What is AI Engineering?
AI Engineering focuses on building production-ready applications using AI APIs and models, rather than training models from scratch. In 2025, most AI applications are built by integrating with services like OpenAI, Anthropic, or Google AI.

### Why Environment Setup Matters
Professional AI development requires:
- Secure API key management
- Proper dependency isolation
- Comprehensive error handling
- Cost and usage tracking
- Production-ready logging

## 📚 Required Study Resources (20 min)

**Before starting exercises, study these resources:**

1. **[OpenAI API Quickstart](https://platform.openai.com/docs/quickstart)** (10 min)
   - Focus on: Authentication, basic API calls, error types

2. **[Python Virtual Environments](https://docs.python.org/3/tutorial/venv.html)** (5 min)
   - Focus on: Creating and activating environments

3. **[Environment Variables Best Practices](https://12factor.net/config)** (5 min)
   - Focus on: Why environment variables matter for security

---

## 🛠 Exercise 1: Environment Setup

### Context
Professional Python development requires isolated environments to avoid dependency conflicts and secure configuration management.

### Your Task
Set up a complete AI development environment with proper project structure.

### Resources for Implementation
- **Python venv documentation**: https://docs.python.org/3/tutorial/venv.html
- **dotenv package usage**: https://pypi.org/project/python-dotenv/
- **gitignore templates**: https://gitignore.io

### Guided Implementation (Pseudo-code)
```
1. CREATE project directory structure:
   - week-1/day-01/
   - logs/
   - .env (for secrets)
   - .gitignore
   - requirements.txt

2. SETUP virtual environment:
   - python -m venv [environment_name]
   - activate environment
   - install required packages

3. CONFIGURE environment variables:
   - OPENAI_API_KEY=your_key_here
   - OPENAI_MODEL=gpt-4
   - DEBUG=True

4. CREATE requirements.txt with:
   - openai>=1.0.0
   - python-dotenv>=1.0.0
   - tiktoken>=0.5.0
```

### AI Assistant Prompt for Help
```
I'm setting up a Python AI development environment. Help me with:

1. Creating the proper directory structure for an AI project
2. Setting up a virtual environment with the right dependencies
3. Configuring environment variables securely
4. Creating a .gitignore file for AI projects

My goal is to follow 2025 best practices for professional AI development. Provide specific commands and explain why each step matters.
```

### Validation Questions
- Can you activate your virtual environment?
- Are your API keys secure and not in source code?
- Does your .gitignore protect sensitive files?

---

## 🛠 Exercise 2: Basic API Integration

### Context
Modern AI applications require robust API clients that handle errors gracefully and track usage for cost management.

### Your Task
Build a Python class that can make OpenAI API calls with comprehensive error handling.

### Resources for Implementation
- **OpenAI Python SDK**: https://github.com/openai/openai-python
- **Exception handling**: https://platform.openai.com/docs/guides/error-codes
- **Token counting**: https://github.com/openai/tiktoken

### Guided Implementation (Pseudo-code)
```python
class AIFoundation:
    def __init__(self):
        # LOAD environment variables
        # INITIALIZE OpenAI client with error handling
        # SETUP token encoder for cost tracking
        # INITIALIZE session tracking variables
        pass
    
    def test_connection(self) -> dict:
        # TRY making a simple API call
        # HANDLE specific OpenAI exceptions:
        #   - AuthenticationError
        #   - RateLimitError  
        #   - APITimeoutError
        # RETURN structured response with success/failure info
        pass
    
    def basic_chat(self, message: str, system_prompt: str = None) -> dict:
        # PREPARE messages array
        # COUNT input tokens for cost estimation
        # MAKE API call with error handling
        # TRACK tokens used and estimated cost
        # LOG interaction for debugging
        # RETURN structured response
        pass
    
    def _calculate_cost(self, tokens: int) -> float:
        # CALCULATE cost based on model pricing
        # GPT-4: ~$0.03 per 1K tokens
        # GPT-3.5: ~$0.002 per 1K tokens
        pass
```

### AI Assistant Prompt for Help
```
I need to build a robust OpenAI API integration class in Python. Guide me through:

1. Proper initialization with environment variables and error handling
2. Making API calls with comprehensive exception handling
3. Token counting and cost calculation methods
4. Session tracking and logging functionality

Focus on production-ready patterns and 2025 best practices. Explain error handling strategies and why each exception type needs different treatment.
```

### Validation Questions
- Does your code handle authentication failures gracefully?
- Can you track how many tokens each request uses?
- Do you have proper logging for debugging issues?

---

## 🛠 Exercise 3: Session Management & Analytics

### Context
Production AI applications need to track usage, costs, and performance for optimization and debugging.

### Your Task  
Add session management, logging, and analytics to your AI foundation class.

### Resources for Implementation
- **Python logging**: https://docs.python.org/3/howto/logging.html
- **JSON handling**: https://docs.python.org/3/library/json.html
- **DateTime operations**: https://docs.python.org/3/library/datetime.html

### Guided Implementation (Pseudo-code)
```python
def _setup_logging(self):
    # CREATE logs directory if needed
    # CONFIGURE file and console handlers
    # SET appropriate log levels (DEBUG/INFO)
    # FORMAT log messages with timestamps
    pass

def _log_interaction(self, type, user_input, ai_response, tokens, duration):
    # STORE interaction details
    # INCLUDE timestamp, token count, cost
    # ADD to conversation history
    pass

def save_session_log(self, filename=None):
    # CREATE filename with timestamp
    # STRUCTURE session data with:
    #   - session_info (start/end times, model)
    #   - session_stats (requests, tokens, costs)  
    #   - conversation_log (all interactions)
    # WRITE to JSON file with error handling
    pass

def get_session_stats(self):
    # CALCULATE session duration
    # COMPUTE average tokens per request
    # DETERMINE error rate percentage
    # RETURN comprehensive statistics
    pass
```

### AI Assistant Prompt for Help
```
Help me add professional session management to my AI application:

1. Setting up Python logging for both file and console output
2. Tracking all API interactions with metadata (tokens, costs, timing)
3. Saving session data to JSON files for analysis
4. Calculating meaningful statistics like error rates and average costs

Explain how to structure the data for easy analysis and what metrics are most important for AI application monitoring.
```

### Validation Questions
- Are your logs helpful for debugging API issues?
- Can you analyze your session data to understand costs?
- Does your code save conversation history properly?

---

## 🛠 Exercise 4: Testing & Validation

### Context
Your AI foundation needs thorough testing to ensure it works reliably in different scenarios.

### Your Task
Create a comprehensive test suite that validates all your functionality.

### Resources for Implementation
- **Python testing patterns**: https://docs.python.org/3/library/unittest.html
- **API testing strategies**: Research "testing API-dependent code"
- **Error simulation**: Research "mocking API errors in Python"

### Guided Implementation (Pseudo-code)
```python
def main():
    # TEST 1: Initialize foundation class
    #   - verify environment variables loaded
    #   - confirm OpenAI client created
    
    # TEST 2: Connection test
    #   - make simple API call
    #   - verify response structure
    #   - check token counting
    
    # TEST 3: Basic chat functionality  
    #   - test with different message types
    #   - verify system prompt handling
    #   - confirm cost calculation
    
    # TEST 4: Session management
    #   - verify logging works
    #   - test session stats calculation
    #   - confirm file saving works
    
    # TEST 5: Error handling
    #   - simulate various error conditions
    #   - verify graceful failure handling
    pass
```

### AI Assistant Prompt for Help
```
Guide me in creating comprehensive tests for my AI foundation class:

1. How to test API-dependent code safely without wasting credits
2. What scenarios should I test for robust error handling
3. How to validate that logging and session management work correctly
4. What metrics indicate my AI integration is working properly

Include strategies for testing both success and failure cases, and explain how to structure tests for maintainability.
```

### Validation Questions
- Do all your tests pass consistently?
- Have you tested error scenarios like invalid API keys?
- Can you demonstrate the full workflow working end-to-end?

---

## 📊 Daily Assessment Quiz

### Knowledge Check (Research-Based)
Use your AI assistant to research and answer these questions:

1. **Research Prompt**: "Explain the differences between development and production API key management. What security risks exist and how are they mitigated?"

2. **Research Prompt**: "Compare different error handling strategies for API-dependent applications. What are the trade-offs of each approach?"

3. **Research Prompt**: "Analyze the cost implications of different OpenAI models. How would you choose the right model for different use cases?"

4. **Research Prompt**: "Investigate logging best practices for AI applications. What should be logged and what privacy concerns exist?"

5. **Research Prompt**: "Research virtual environment benefits specific to AI development. Why are they more critical for AI projects than traditional web development?"

### Practical Assessment
- [ ] Environment setup completed successfully
- [ ] API integration working with error handling
- [ ] Session logging and analytics functional
- [ ] All tests passing
- [ ] Ready to extend foundation for Day 2

---

## 🔮 Tomorrow Preview: Prompt Engineering

**Preparation Research Task:**
Use this prompt with your AI assistant tonight:

```
I want to prepare for learning advanced prompt engineering techniques. Research and explain:

1. What are the key prompt engineering patterns used in production AI applications?
2. How do few-shot and chain-of-thought prompting work?
3. What tools and techniques exist for optimizing prompt performance?
4. How do you measure and improve prompt effectiveness?

Prepare me with background knowledge I'll need to build a sophisticated prompt engineering system tomorrow.
```

Your Day 1 foundation class will be extended tomorrow with advanced prompting capabilities, building on everything you've learned today.