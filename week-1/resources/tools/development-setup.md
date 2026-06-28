# Week 1 Development Tools & Setup

## Essential Development Environment

### Python Environment Setup
```bash
# Python version management
pyenv install 3.11.0
pyenv local 3.11.0

# Virtual environment creation
python -m venv ai_course_env
source ai_course_env/bin/activate  # On Windows: ai_course_env\Scripts\activate

# Package installation
pip install --upgrade pip
pip install -r requirements.txt
```

### Required Python Packages
```txt
# requirements.txt for Week 1
openai>=1.0.0
python-dotenv>=1.0.0
tiktoken>=0.5.0
aiohttp>=3.8.0
asyncio-throttle>=1.0.0
tenacity>=8.0.0
pydantic>=2.0.0
rich>=13.0.0
pytest>=7.0.0
pytest-asyncio>=0.21.0
black>=23.0.0
flake8>=6.0.0
mypy>=1.0.0
```

### IDE Configuration

#### VS Code Extensions
```json
{
  "recommendations": [
    "ms-python.python",
    "ms-python.black-formatter",
    "ms-python.flake8",
    "ms-python.mypy-type-checker",
    "ms-toolsai.jupyter",
    "ms-vscode.vscode-json",
    "redhat.vscode-yaml",
    "formulahendry.auto-rename-tag",
    "ms-vscode.vscode-markdown"
  ]
}
```

#### VS Code Settings
```json
{
  "python.defaultInterpreterPath": "./ai_course_env/bin/python",
  "python.formatting.provider": "black",
  "python.linting.enabled": true,
  "python.linting.flake8Enabled": true,
  "python.linting.mypyEnabled": true,
  "python.testing.pytestEnabled": true,
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  }
}
```

## Development Tools

### Code Quality Tools

#### Black (Code Formatter)
```bash
# Install
pip install black

# Format single file
black your_file.py

# Format entire project
black .

# Configuration in pyproject.toml
[tool.black]
line-length = 88
target-version = ['py311']
include = '\.pyi?$'
extend-exclude = '''
/(
  # directories
  \.eggs
  | \.git
  | \.mypy_cache
  | \.venv
  | build
  | dist
)/
'''
```

#### Flake8 (Linting)
```bash
# Install
pip install flake8

# Run linter
flake8 your_file.py

# Configuration in .flake8
[flake8]
max-line-length = 88
extend-ignore = E203, W503
exclude = 
    .git,
    __pycache__,
    .venv,
    build,
    dist
```

#### MyPy (Type Checking)
```bash
# Install
pip install mypy

# Run type checker
mypy your_file.py

# Configuration in mypy.ini
[mypy]
python_version = 3.11
warn_return_any = True
warn_unused_configs = True
disallow_untyped_defs = True
```

### Testing Framework

#### Pytest Setup
```bash
# Install
pip install pytest pytest-asyncio pytest-mock

# Run tests
pytest
pytest -v  # verbose output
pytest tests/test_specific.py  # specific file
pytest -k "test_name"  # specific test
```

#### Test Configuration (pytest.ini)
```ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    -v
    --tb=short
    --strict-markers
    --asyncio-mode=auto
markers =
    unit: Unit tests
    integration: Integration tests
    slow: Slow tests
```

### API Testing Tools

#### HTTPie for API Testing
```bash
# Install
pip install httpie

# Test OpenAI API
http POST https://api.openai.com/v1/chat/completions \
  Authorization:"Bearer $OPENAI_API_KEY" \
  Content-Type:application/json \
  model=gpt-3.5-turbo \
  messages:='[{"role": "user", "content": "Hello!"}]'
```

#### Postman Collection for Week 1
```json
{
  "info": {
    "name": "AI Course Week 1 APIs",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "OpenAI Chat Completion",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{OPENAI_API_KEY}}"
          },
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"model\": \"gpt-3.5-turbo\",\n  \"messages\": [\n    {\"role\": \"user\", \"content\": \"Hello!\"}\n  ],\n  \"max_tokens\": 100\n}"
        },
        "url": {
          "raw": "https://api.openai.com/v1/chat/completions",
          "protocol": "https",
          "host": ["api", "openai", "com"],
          "path": ["v1", "chat", "completions"]
        }
      }
    }
  ]
}
```

## Monitoring & Debugging Tools

### Logging Configuration
```python
# logging_config.py
import logging
import sys
from pathlib import Path

def setup_logging(log_level: str = "INFO", log_file: str = None):
    """Setup comprehensive logging for AI applications"""
    
    # Create logs directory
    Path("logs").mkdir(exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(log_file or "logs/ai_app.log")
        ]
    )
    
    # Set specific logger levels
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("aiohttp").setLevel(logging.WARNING)
    
    return logging.getLogger(__name__)
```

### Performance Monitoring
```python
# performance_monitor.py
import time
import psutil
import asyncio
from contextlib import contextmanager
from typing import Dict, Any

class PerformanceMonitor:
    def __init__(self):
        self.metrics = {}
    
    @contextmanager
    def track_operation(self, operation_name: str):
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss
        
        try:
            yield
        finally:
            end_time = time.time()
            end_memory = psutil.Process().memory_info().rss
            
            self.metrics[operation_name] = {
                "duration": end_time - start_time,
                "memory_delta": end_memory - start_memory,
                "timestamp": start_time
            }
    
    def get_metrics(self) -> Dict[str, Any]:
        return self.metrics.copy()
```

## Development Workflow

### Git Configuration
```bash
# Git hooks for code quality
# .git/hooks/pre-commit
#!/bin/bash
black --check .
flake8 .
mypy .
pytest tests/unit/
```

### Makefile for Common Tasks
```makefile
# Makefile
.PHONY: install test lint format type-check clean

install:
	pip install -r requirements.txt

test:
	pytest -v

lint:
	flake8 .

format:
	black .

type-check:
	mypy .

quality: format lint type-check test

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/

dev-setup: install
	pre-commit install
	echo "Development environment ready!"
```

### Docker Development Environment
```dockerfile
# Dockerfile.dev
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-update && apt-get install -y \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Expose port for development server
EXPOSE 8000

# Default command
CMD ["python", "-m", "pytest", "-v"]
```

```yaml
# docker-compose.dev.yml
version: '3.8'
services:
  ai-course-dev:
    build:
      context: .
      dockerfile: Dockerfile.dev
    volumes:
      - .:/app
      - /app/.venv
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - DEBUG=True
    ports:
      - "8000:8000"
    stdin_open: true
    tty: true
```

## Useful Scripts

### Project Setup Script
```bash
#!/bin/bash
# setup_project.sh

echo "Setting up AI Course Week 1 development environment..."

# Create directory structure
mkdir -p {week-1/{day-01,day-02,day-03,day-04,day-05},tests/{unit,integration},logs}

# Create virtual environment
python -m venv ai_course_env
source ai_course_env/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create .env template
cat > .env.template << 'EOF'
# AI API Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Application Configuration
DEBUG=True
LOG_LEVEL=INFO
MAX_RETRIES=3
TIMEOUT=30

# Development Configuration
PYTEST_ARGS=-v --tb=short
EOF

# Create .gitignore
cat > .gitignore << 'EOF'
# Environment
.env
ai_course_env/
venv/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Testing
.pytest_cache/
.coverage
htmlcov/

# IDEs
.vscode/settings.json
.idea/
*.swp
*.swo

# Logs
logs/
*.log

# OS
.DS_Store
Thumbs.db
EOF

echo "Development environment setup complete!"
echo "Next steps:"
echo "1. Copy .env.template to .env and add your API keys"
echo "2. Run 'source ai_course_env/bin/activate' to activate the environment"
echo "3. Run 'make test' to verify everything is working"
```

### API Key Validation Script
```python
#!/usr/bin/env python3
# validate_api_keys.py

import os
import asyncio
from dotenv import load_dotenv
import openai

async def validate_openai_key():
    """Validate OpenAI API key"""
    try:
        client = openai.OpenAI()
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hi"}],
            max_tokens=5
        )
        print("✅ OpenAI API key is valid")
        return True
    except Exception as e:
        print(f"❌ OpenAI API key validation failed: {e}")
        return False

def main():
    load_dotenv()
    
    print("Validating API keys...")
    
    # Check if keys are present
    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key:
        print("❌ OPENAI_API_KEY not found in environment")
        return
    
    if openai_key == "your_openai_api_key_here":
        print("❌ Please replace placeholder with actual API key")
        return
    
    # Validate keys
    asyncio.run(validate_openai_key())
    
    print("API key validation complete!")

if __name__ == "__main__":
    main()
```

This comprehensive development setup ensures you have all the tools needed for professional AI engineering development throughout Week 1!