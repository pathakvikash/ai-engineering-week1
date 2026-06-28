# Day 4: Production Python Architecture & API Management

## 🎯 Learning Objective
Build enterprise-grade Python architecture for AI applications with advanced error handling, performance optimization, connection pooling, and scalable design patterns.

## 📖 Context & Background (20 min)

### Production AI Architecture Requirements
Production AI systems require robust Python architecture that can handle:
- High-volume API requests with connection pooling
- Sophisticated error recovery and retry mechanisms
- Performance optimization for cost and speed
- Scalable design patterns for team development
- Comprehensive monitoring and observability

### Enterprise Python Patterns for AI
- **Factory Pattern**: Dynamic prompt strategy selection
- **Observer Pattern**: Event-driven analytics and logging
- **Circuit Breaker**: Protecting against API failures
- **Connection Pooling**: Efficient resource management
- **Async/Await**: Concurrent API operations

### Production Challenges
- Rate limiting and quota management
- Cost optimization across different models
- Memory management for long-running applications
- Error recovery without losing user context
- Performance monitoring and alerting

## 📚 Required Study Resources (30 min)

**Study these resources before starting exercises:**

1. **[Python Design Patterns for AI](https://refactoring.guru/design-patterns/python)** (12 min)
   - Focus on: Factory, Observer, Strategy patterns

2. **[Async Python for API Clients](https://docs.python.org/3/library/asyncio.html)** (8 min)
   - Focus on: async/await, aiohttp, concurrent operations

3. **[Production Error Handling](https://docs.python.org/3/tutorial/errors.html)** (5 min)
   - Focus on: Exception hierarchies, custom exceptions

4. **[Python Performance Optimization](https://docs.python.org/3/library/profile.html)** (5 min)
   - Focus on: Profiling, memory management, optimization

---

## 🛠 Exercise 1: Enterprise AI Client Architecture

### Context
Production AI applications need sophisticated client architecture that can handle multiple models, connection pooling, and complex error scenarios.

### Your Task
Build an enterprise-grade AI client that can manage connections, handle retries, and optimize performance for high-volume usage.

### Resources for Implementation
- **Connection pooling**: Research "Python connection pooling best practices"
- **Circuit breaker pattern**: Research "circuit breaker implementation Python"
- **Retry strategies**: Research "exponential backoff retry Python"

### Guided Implementation (Pseudo-code)
```python
import asyncio
import aiohttp
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum
import time
import logging
from contextlib import asynccontextmanager

class ModelProvider(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"

@dataclass
class AIClientConfig:
    # DEFINE comprehensive configuration
    provider: ModelProvider
    api_key: str
    base_url: str
    timeout: float = 30.0
    max_retries: int = 3
    retry_delay: float = 1.0
    max_connections: int = 100
    rate_limit_rpm: int = 3000
    circuit_breaker_threshold: int = 5
    performance_tracking: bool = True

class CircuitBreaker:
    def __init__(self, failure_threshold: int, recovery_timeout: float):
        # INITIALIZE circuit breaker state
        # TRACK failure counts and timing
        # IMPLEMENT state transitions (CLOSED -> OPEN -> HALF_OPEN)
        pass
    
    async def call(self, func: Callable, *args, **kwargs):
        # CHECK circuit breaker state
        # EXECUTE function if circuit is closed or half-open
        # HANDLE failures and update circuit state
        # RETURN result or raise CircuitBreakerOpen exception
        pass

class ConnectionPool:
    def __init__(self, max_connections: int, timeout: float):
        # INITIALIZE aiohttp connector with connection limits
        # SETUP session management
        # CONFIGURE timeout and keepalive settings
        pass
    
    @asynccontextmanager
    async def get_session(self):
        # PROVIDE managed session with automatic cleanup
        # HANDLE session recycling and health checks
        # TRACK connection usage statistics
        pass

class EnterpriseAIClient:
    def __init__(self, config: AIClientConfig):
        # INITIALIZE configuration and components
        self.config = config
        self.connection_pool = ConnectionPool(config.max_connections, config.timeout)
        self.circuit_breaker = CircuitBreaker(config.circuit_breaker_threshold, 60.0)
        self.rate_limiter = RateLimiter(config.rate_limit_rpm)
        self.performance_monitor = PerformanceMonitor()
        
        # SETUP provider-specific adapters
        self.provider_adapter = self._create_provider_adapter()
        
        # INITIALIZE async locks and semaphores
        self._request_semaphore = asyncio.Semaphore(config.max_connections)
        
    def _create_provider_adapter(self):
        # FACTORY PATTERN: Create provider-specific adapter
        adapters = {
            ModelProvider.OPENAI: OpenAIAdapter,
            ModelProvider.ANTHROPIC: AnthropicAdapter,
            ModelProvider.GOOGLE: GoogleAdapter
        }
        # RETURN configured adapter for provider
        pass
    
    async def chat_completion(self, messages: List[Dict], model: str, **kwargs) -> Dict[str, Any]:
        # ACQUIRE rate limiting permission
        await self.rate_limiter.acquire()
        
        # ACQUIRE connection semaphore
        async with self._request_semaphore:
            # EXECUTE with circuit breaker protection
            return await self.circuit_breaker.call(
                self._execute_chat_completion, messages, model, **kwargs
            )
    
    async def _execute_chat_completion(self, messages: List[Dict], model: str, **kwargs):
        # START performance tracking
        start_time = time.time()
        
        try:
            # GET managed connection from pool
            async with self.connection_pool.get_session() as session:
                # PREPARE request using provider adapter
                request_data = self.provider_adapter.prepare_request(messages, model, **kwargs)
                
                # EXECUTE request with retry logic
                response = await self._request_with_retry(session, request_data)
                
                # PARSE and validate response
                parsed_response = self.provider_adapter.parse_response(response)
                
                # TRACK performance metrics
                duration = time.time() - start_time
                self.performance_monitor.record_success(duration, parsed_response)
                
                return parsed_response
                
        except Exception as e:
            # RECORD failure metrics
            self.performance_monitor.record_failure(e, time.time() - start_time)
            # RE-RAISE with context
            raise AIClientException(f"Chat completion failed: {str(e)}") from e
    
    async def _request_with_retry(self, session, request_data):
        # IMPLEMENT exponential backoff retry
        for attempt in range(self.config.max_retries + 1):
            try:
                # MAKE HTTP request
                response = await session.post(**request_data)
                
                # CHECK for retryable errors
                if self._is_retryable_error(response.status):
                    if attempt < self.config.max_retries:
                        # CALCULATE backoff delay
                        delay = self.config.retry_delay * (2 ** attempt)
                        await asyncio.sleep(delay)
                        continue
                
                # RAISE for non-retryable errors
                response.raise_for_status()
                return await response.json()
                
            except asyncio.TimeoutError:
                if attempt < self.config.max_retries:
                    await asyncio.sleep(self.config.retry_delay * (2 ** attempt))
                    continue
                raise
        
        raise MaxRetriesExceeded(f"Failed after {self.config.max_retries} attempts")
```

### AI Assistant Prompt for Help
```
Help me build an enterprise-grade AI client architecture in Python:

1. How to implement connection pooling and session management for high-volume API usage
2. Circuit breaker patterns that protect against cascading failures in AI systems
3. Sophisticated retry logic with exponential backoff and jitter for different error types
4. Rate limiting implementation that respects API quotas while maximizing throughput
5. Performance monitoring and metrics collection for production AI applications

Focus on async/await patterns, error handling, and scalability for enterprise deployment.
```

### Validation Questions
- Can your client handle hundreds of concurrent requests efficiently?
- Does the circuit breaker prevent cascading failures during API outages?
- Are connection resources properly managed and recycled?

### Bonus Exercises
1. **Multi-Provider Support**: Support multiple AI providers with seamless switching
2. **Adaptive Rate Limiting**: Dynamically adjust rates based on API response headers
3. **Request Prioritization**: Priority queues for different types of AI requests

---

## 🛠 Exercise 2: Advanced Error Handling & Recovery

### Context
Production AI systems must gracefully handle various failure modes while maintaining user experience and system stability.

### Your Task
Build a comprehensive error handling system with custom exceptions, recovery strategies, and user-friendly error communication.

### Resources for Implementation
- **Python exception hierarchies**: Research "custom exception classes Python best practices"
- **Error recovery patterns**: Research "error recovery strategies in distributed systems"
- **Graceful degradation**: Research "graceful degradation in AI applications"

### Guided Implementation (Pseudo-code)
```python
class AIException(Exception):
    """Base exception for all AI-related errors"""
    def __init__(self, message: str, error_code: str = None, retry_after: float = None):
        super().__init__(message)
        self.error_code = error_code
        self.retry_after = retry_after
        self.timestamp = time.time()
        self.context = {}

class AuthenticationError(AIException):
    """API authentication failures"""
    def __init__(self, message: str, provider: str):
        super().__init__(message, "AUTH_FAILED")
        self.provider = provider

class RateLimitError(AIException):
    """Rate limiting errors with retry timing"""
    def __init__(self, message: str, retry_after: float, quota_type: str):
        super().__init__(message, "RATE_LIMITED", retry_after)
        self.quota_type = quota_type

class ModelError(AIException):
    """Model-specific errors (overloaded, unavailable, etc.)"""
    def __init__(self, message: str, model_name: str, suggested_alternative: str = None):
        super().__init__(message, "MODEL_ERROR")
        self.model_name = model_name
        self.suggested_alternative = suggested_alternative

class ContextError(AIException):
    """Context length or format errors"""
    def __init__(self, message: str, current_tokens: int, max_tokens: int):
        super().__init__(message, "CONTEXT_ERROR")
        self.current_tokens = current_tokens
        self.max_tokens = max_tokens

class ErrorRecoveryManager:
    def __init__(self):
        # INITIALIZE recovery strategies
        self.recovery_strategies = {
            AuthenticationError: self._handle_auth_error,
            RateLimitError: self._handle_rate_limit,
            ModelError: self._handle_model_error,
            ContextError: self._handle_context_error,
            TimeoutError: self._handle_timeout,
            NetworkError: self._handle_network_error
        }
        
        # SETUP retry policies
        self.retry_policies = {
            "auth": {"max_attempts": 1, "backoff": None},  # Don't retry auth failures
            "rate_limit": {"max_attempts": 5, "backoff": "exponential"},
            "model": {"max_attempts": 3, "backoff": "linear"},
            "context": {"max_attempts": 1, "backoff": None},  # Requires manual intervention
            "timeout": {"max_attempts": 3, "backoff": "exponential"},
            "network": {"max_attempts": 5, "backoff": "exponential"}
        }
    
    async def handle_error(self, error: Exception, original_request: Dict) -> Dict[str, Any]:
        # IDENTIFY error type and context
        error_type = type(error)
        
        # GET appropriate recovery strategy
        if error_type in self.recovery_strategies:
            recovery_handler = self.recovery_strategies[error_type]
            
            # ATTEMPT recovery
            recovery_result = await recovery_handler(error, original_request)
            
            # RETURN recovery outcome
            return {
                "recovered": recovery_result.get("success", False),
                "action_taken": recovery_result.get("action", "none"),
                "retry_recommended": recovery_result.get("retry", False),
                "user_message": recovery_result.get("user_message", "An error occurred"),
                "alternative_options": recovery_result.get("alternatives", [])
            }
        
        # HANDLE unknown errors with generic strategy
        return await self._handle_unknown_error(error, original_request)
    
    async def _handle_auth_error(self, error: AuthenticationError, request: Dict):
        # LOG authentication failure
        # CHECK if API key needs refresh
        # SUGGEST corrective actions
        return {
            "success": False,
            "action": "authentication_check",
            "retry": False,
            "user_message": "Authentication failed. Please check your API key configuration.",
            "alternatives": ["verify_api_key", "check_account_status"]
        }
    
    async def _handle_rate_limit(self, error: RateLimitError, request: Dict):
        # EXTRACT retry timing from error
        # SCHEDULE retry if appropriate
        # SUGGEST optimization strategies
        return {
            "success": False,
            "action": "rate_limit_wait",
            "retry": True,
            "retry_after": error.retry_after,
            "user_message": f"Rate limit reached. Retrying in {error.retry_after} seconds.",
            "alternatives": ["reduce_request_rate", "upgrade_plan"]
        }
    
    async def _handle_model_error(self, error: ModelError, request: Dict):
        # CHECK if alternative model available
        # ATTEMPT model fallback if configured
        if error.suggested_alternative:
            try:
                # RETRY with alternative model
                modified_request = request.copy()
                modified_request["model"] = error.suggested_alternative
                
                return {
                    "success": True,
                    "action": "model_fallback",
                    "retry": True,
                    "modified_request": modified_request,
                    "user_message": f"Switched to alternative model: {error.suggested_alternative}"
                }
            except Exception:
                pass
        
        return {
            "success": False,
            "action": "model_unavailable",
            "retry": False,
            "user_message": f"Model {error.model_name} is currently unavailable.",
            "alternatives": ["try_different_model", "wait_and_retry"]
        }
    
    async def _handle_context_error(self, error: ContextError, request: Dict):
        # CALCULATE context reduction needed
        reduction_needed = error.current_tokens - error.max_tokens
        
        # SUGGEST context optimization
        return {
            "success": False,
            "action": "context_optimization_needed",
            "retry": False,
            "user_message": f"Context too long by {reduction_needed} tokens. Please reduce input size.",
            "alternatives": ["compress_context", "split_request", "use_different_model"],
            "reduction_needed": reduction_needed
        }

class GracefulDegradationManager:
    def __init__(self):
        # DEFINE degradation strategies
        self.degradation_strategies = {
            "high_latency": self._reduce_quality_for_speed,
            "api_unavailable": self._use_cached_responses,
            "quota_exceeded": self._switch_to_free_tier,
            "model_overloaded": self._use_simpler_model
        }
    
    async def apply_degradation(self, error_context: Dict, original_request: Dict):
        # IDENTIFY appropriate degradation strategy
        # MODIFY request for degraded service
        # RETURN degraded but functional response
        pass
```

### AI Assistant Prompt for Help
```
Guide me in building comprehensive error handling and recovery for production AI systems:

1. How to design custom exception hierarchies that capture all relevant error context
2. Recovery strategies for different types of AI API failures (auth, rate limits, model issues)
3. Graceful degradation techniques that maintain user experience during failures
4. Error communication strategies that are helpful to users without exposing system details
5. Monitoring and alerting patterns for AI system error tracking

Focus on building resilient systems that handle errors gracefully and recover automatically when possible.
```

### Validation Questions
- Do your custom exceptions capture all necessary context for debugging and recovery?
- Can your system recover automatically from transient failures?
- Are error messages helpful to users while maintaining security?

### Bonus Exercises
1. **Error Pattern Analysis**: Detect and predict recurring error patterns
2. **User-Specific Error Handling**: Customize error responses based on user context
3. **Error Recovery Analytics**: Track success rates of different recovery strategies

---

## 🛠 Exercise 3: Performance Optimization & Monitoring

### Context
Production AI systems require continuous performance monitoring and optimization to maintain cost efficiency and user experience.

### Your Task
Build a comprehensive performance monitoring and optimization system with real-time metrics and automated optimizations.

### Resources for Implementation
- **Python profiling**: Research "Python performance profiling production applications"
- **Metrics collection**: Research "application metrics collection Python"
- **Performance optimization**: Research "optimizing Python async applications"

### Guided Implementation (Pseudo-code)
```python
class PerformanceMonitor:
    def __init__(self):
        # INITIALIZE metrics collection
        self.metrics = {
            "request_counts": defaultdict(int),
            "response_times": defaultdict(list),
            "token_usage": defaultdict(list),
            "error_rates": defaultdict(int),
            "cost_tracking": defaultdict(float),
            "cache_hit_rates": defaultdict(int)
        }
        
        # SETUP time-series data storage
        self.time_series_data = defaultdict(lambda: defaultdict(list))
        
        # INITIALIZE performance thresholds
        self.thresholds = {
            "max_response_time": 5.0,  # seconds
            "max_error_rate": 0.05,    # 5%
            "max_cost_per_hour": 100.0, # dollars
            "min_cache_hit_rate": 0.3   # 30%
        }
    
    @contextmanager
    def track_request(self, operation: str, metadata: Dict = None):
        # START timing and resource tracking
        start_time = time.time()
        start_memory = self._get_memory_usage()
        
        try:
            yield self  # Allow monitored operation to execute
            
            # RECORD success metrics
            duration = time.time() - start_time
            memory_delta = self._get_memory_usage() - start_memory
            
            self._record_success(operation, duration, memory_delta, metadata)
            
        except Exception as e:
            # RECORD failure metrics
            duration = time.time() - start_time
            self._record_failure(operation, duration, e, metadata)
            raise
    
    def _record_success(self, operation: str, duration: float, memory_delta: int, metadata: Dict):
        # UPDATE success counters
        self.metrics["request_counts"][operation] += 1
        self.metrics["response_times"][operation].append(duration)
        
        # TRACK token usage if available
        if metadata and "tokens" in metadata:
            self.metrics["token_usage"][operation].append(metadata["tokens"])
        
        # TRACK costs if available
        if metadata and "cost" in metadata:
            self.metrics["cost_tracking"][operation] += metadata["cost"]
        
        # STORE time-series data
        timestamp = time.time()
        self.time_series_data[operation]["response_times"].append((timestamp, duration))
        
        # CHECK performance thresholds
        self._check_performance_thresholds(operation)
    
    def _record_failure(self, operation: str, duration: float, error: Exception, metadata: Dict):
        # UPDATE failure counters
        self.metrics["error_rates"][operation] += 1
        self.metrics["request_counts"][operation] += 1  # Total requests include failures
        
        # CLASSIFY error type
        error_type = type(error).__name__
        self.time_series_data[operation]["errors"].append((time.time(), error_type))
        
        # TRIGGER alerts if error rate too high
        self._check_error_rate_threshold(operation)
    
    def get_performance_dashboard(self) -> Dict[str, Any]:
        # CALCULATE current performance metrics
        dashboard = {}
        
        for operation in self.metrics["request_counts"]:
            total_requests = self.metrics["request_counts"][operation]
            error_count = self.metrics["error_rates"][operation]
            
            # CALCULATE statistics
            avg_response_time = sum(self.metrics["response_times"][operation]) / len(self.metrics["response_times"][operation]) if self.metrics["response_times"][operation] else 0
            error_rate = error_count / total_requests if total_requests > 0 else 0
            total_cost = self.metrics["cost_tracking"][operation]
            
            dashboard[operation] = {
                "total_requests": total_requests,
                "avg_response_time": avg_response_time,
                "error_rate": error_rate,
                "total_cost": total_cost,
                "requests_per_minute": self._calculate_rpm(operation),
                "cost_per_request": total_cost / total_requests if total_requests > 0 else 0
            }
        
        return dashboard
    
    def optimize_performance(self, operation: str) -> List[str]:
        # ANALYZE performance patterns
        recommendations = []
        
        # CHECK response time patterns
        recent_times = self.metrics["response_times"][operation][-100:]  # Last 100 requests
        if recent_times:
            avg_time = sum(recent_times) / len(recent_times)
            if avg_time > self.thresholds["max_response_time"]:
                recommendations.append("Consider using faster model or reducing prompt complexity")
        
        # CHECK token usage efficiency
        recent_tokens = self.metrics["token_usage"][operation][-100:]
        if recent_tokens:
            avg_tokens = sum(recent_tokens) / len(recent_tokens)
            recommendations.append(f"Average token usage: {avg_tokens:.0f}. Consider prompt optimization.")
        
        # CHECK cost efficiency
        total_cost = self.metrics["cost_tracking"][operation]
        total_requests = self.metrics["request_counts"][operation]
        if total_requests > 0:
            cost_per_request = total_cost / total_requests
            if cost_per_request > 0.10:  # More than 10 cents per request
                recommendations.append("High cost per request. Consider model optimization or prompt tuning.")
        
        return recommendations

class AutoOptimizer:
    def __init__(self, performance_monitor: PerformanceMonitor):
        self.monitor = performance_monitor
        
        # DEFINE optimization strategies
        self.optimization_strategies = {
            "high_latency": self._optimize_for_speed,
            "high_cost": self._optimize_for_cost,
            "high_error_rate": self._optimize_for_reliability,
            "low_cache_hit": self._optimize_caching
        }
    
    async def auto_optimize(self, operation: str, issue_type: str):
        # GET current performance baseline
        baseline = self.monitor.get_performance_dashboard()[operation]
        
        # APPLY optimization strategy
        if issue_type in self.optimization_strategies:
            optimization_func = self.optimization_strategies[issue_type]
            optimization_result = await optimization_func(operation, baseline)
            
            return optimization_result
        
        return {"optimized": False, "reason": "No optimization strategy available"}
    
    async def _optimize_for_speed(self, operation: str, baseline: Dict):
        # SUGGEST faster model alternatives
        # RECOMMEND prompt simplification
        # ENABLE response caching where appropriate
        optimizations = {
            "model_suggestions": ["gpt-3.5-turbo", "claude-instant"],
            "prompt_optimizations": ["reduce_examples", "simplify_instructions"],
            "caching_opportunities": ["enable_response_cache", "cache_common_patterns"]
        }
        
        return {"optimized": True, "strategies": optimizations, "expected_improvement": "30-50% faster"}
    
    async def _optimize_for_cost(self, operation: str, baseline: Dict):
        # IDENTIFY cost reduction opportunities
        # SUGGEST model downgrades where quality permits
        # RECOMMEND prompt token reduction
        optimizations = {
            "model_suggestions": ["gpt-3.5-turbo", "claude-haiku"],
            "prompt_optimizations": ["reduce_token_count", "optimize_examples"],
            "batch_opportunities": ["batch_similar_requests", "use_async_processing"]
        }
        
        return {"optimized": True, "strategies": optimizations, "expected_savings": "20-40% cost reduction"}
```

### AI Assistant Prompt for Help
```
Help me build comprehensive performance monitoring and optimization for production AI systems:

1. How to collect meaningful performance metrics for AI applications without impacting performance
2. Real-time monitoring techniques that can detect performance degradation quickly
3. Automated optimization strategies that can improve performance without human intervention
4. Performance alerting systems that notify teams of issues before they impact users
5. Cost optimization techniques that balance performance with budget constraints

Focus on production-ready monitoring solutions that scale with application growth.
```

### Validation Questions
- Does your monitoring system provide actionable insights about performance issues?
- Can your auto-optimization features improve performance without manual intervention?
- Are your performance thresholds appropriate for production workloads?

### Bonus Exercises
1. **Predictive Performance Analytics**: Predict performance issues before they occur
2. **A/B Testing Framework**: Test performance optimizations systematically
3. **Resource Usage Optimization**: Optimize memory and CPU usage patterns

---

## 🛠 Exercise 4: Scalable Architecture Patterns

### Context
Enterprise AI applications need architecture patterns that support team development, testing, and deployment at scale.

### Your Task
Build a scalable architecture with dependency injection, plugin systems, and configuration management for large AI applications.

### Resources for Implementation
- **Dependency injection**: Research "dependency injection patterns Python"
- **Plugin architecture**: Research "Python plugin system design"
- **Configuration management**: Research "Python configuration management production"

### Guided Implementation (Pseudo-code)
```python
from abc import ABC, abstractmethod
from typing import Protocol, Dict, Any, List, Optional
import importlib
from pathlib import Path

class AIProvider(Protocol):
    """Protocol defining AI provider interface"""
    async def chat_completion(self, messages: List[Dict], model: str, **kwargs) -> Dict[str, Any]:
        ...
    
    def get_available_models(self) -> List[str]:
        ...
    
    def calculate_cost(self, usage: Dict) -> float:
        ...

class PromptStrategy(ABC):
    """Abstract base class for prompt strategies"""
    
    @abstractmethod
    async def execute(self, input_data: Dict, context: Dict) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def get_strategy_name(self) -> str:
        pass

class ConfigurationManager:
    def __init__(self, config_path: str = "config"):
        # LOAD configuration from multiple sources
        self.config = self._load_configuration(config_path)
        
        # SETUP environment-specific overrides
        self._apply_environment_overrides()
        
        # VALIDATE configuration
        self._validate_configuration()
    
    def _load_configuration(self, config_path: str) -> Dict[str, Any]:
        # LOAD from multiple sources in priority order:
        #   1. Environment variables
        #   2. Local config files
        #   3. Default configuration
        
        config = {}
        
        # LOAD default configuration
        config.update(self._load_default_config())
        
        # LOAD environment-specific config
        env = os.getenv("APP_ENV", "development")
        config.update(self._load_env_config(config_path, env))
        
        # APPLY environment variable overrides
        config.update(self._load_env_overrides())
        
        return config
    
    def get(self, key: str, default: Any = None) -> Any:
        # SUPPORT nested key access (e.g., "database.host")
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value

class PluginManager:
    def __init__(self, plugin_directory: str = "plugins"):
        self.plugin_directory = Path(plugin_directory)
        self.loaded_plugins = {}
        self.plugin_registry = {
            "prompt_strategies": {},
            "ai_providers": {},
            "post_processors": {},
            "analyzers": {}
        }
    
    def discover_plugins(self):
        # SCAN plugin directory for Python modules
        if not self.plugin_directory.exists():
            return
        
        for plugin_file in self.plugin_directory.glob("*.py"):
            if plugin_file.name.startswith("__"):
                continue
            
            # DYNAMICALLY import plugin module
            module_name = plugin_file.stem
            spec = importlib.util.spec_from_file_location(module_name, plugin_file)
            module = importlib.util.module_from_spec(spec)
            
            try:
                spec.loader.exec_module(module)
                self.loaded_plugins[module_name] = module
                
                # REGISTER plugin components
                self._register_plugin_components(module_name, module)
                
            except Exception as e:
                logging.error(f"Failed to load plugin {module_name}: {e}")
    
    def _register_plugin_components(self, module_name: str, module):
        # DISCOVER and register different types of components
        
        # FIND prompt strategies
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if (isinstance(attr, type) and 
                issubclass(attr, PromptStrategy) and 
                attr != PromptStrategy):
                
                strategy_instance = attr()
                strategy_name = strategy_instance.get_strategy_name()
                self.plugin_registry["prompt_strategies"][strategy_name] = strategy_instance
        
        # FIND AI providers
        # FIND post processors
        # FIND analyzers
    
    def get_plugin(self, plugin_type: str, plugin_name: str) -> Optional[Any]:
        # RETRIEVE plugin by type and name
        return self.plugin_registry.get(plugin_type, {}).get(plugin_name)
    
    def list_plugins(self, plugin_type: str = None) -> Dict[str, List[str]]:
        # LIST all available plugins by type
        if plugin_type:
            return {plugin_type: list(self.plugin_registry.get(plugin_type, {}).keys())}
        return {k: list(v.keys()) for k, v in self.plugin_registry.items()}

class DependencyContainer:
    def __init__(self):
        self._services = {}
        self._singletons = {}
        self._factories = {}
    
    def register_singleton(self, interface: type, implementation: type):
        # REGISTER singleton service
        self._singletons[interface] = implementation
    
    def register_transient(self, interface: type, implementation: type):
        # REGISTER transient service (new instance each time)
        self._services[interface] = implementation
    
    def register_factory(self, interface: type, factory_func: callable):
        # REGISTER factory function for complex construction
        self._factories[interface] = factory_func
    
    def resolve(self, interface: type) -> Any:
        # RESOLVE service instance
        
        # CHECK for singleton
        if interface in self._singletons:
            if not hasattr(self, f"_singleton_{interface.__name__}"):
                instance = self._create_instance(self._singletons[interface])
                setattr(self, f"_singleton_{interface.__name__}", instance)
            return getattr(self, f"_singleton_{interface.__name__}")
        
        # CHECK for factory
        if interface in self._factories:
            return self._factories[interface](self)
        
        # CHECK for transient
        if interface in self._services:
            return self._create_instance(self._services[interface])
        
        raise ValueError(f"No registration found for {interface}")
    
    def _create_instance(self, implementation: type) -> Any:
        # INSPECT constructor parameters
        # RESOLVE dependencies recursively
        # CREATE and return instance
        
        import inspect
        sig = inspect.signature(implementation.__init__)
        dependencies = {}
        
        for param_name, param in sig.parameters.items():
            if param_name == 'self':
                continue
            
            if param.annotation != inspect.Parameter.empty:
                dependencies[param_name] = self.resolve(param.annotation)
        
        return implementation(**dependencies)

class EnterpriseAIApplication:
    def __init__(self, config_path: str = "config"):
        # INITIALIZE core components
        self.config = ConfigurationManager(config_path)
        self.container = DependencyContainer()
        self.plugin_manager = PluginManager(self.config.get("plugins.directory", "plugins"))
        
        # SETUP dependency injection
        self._configure_dependencies()
        
        # DISCOVER and load plugins
        self.plugin_manager.discover_plugins()
        
        # INITIALIZE application components
        self._initialize_components()
    
    def _configure_dependencies(self):
        # REGISTER core services
        self.container.register_singleton(ConfigurationManager, lambda: self.config)
        self.container.register_singleton(PluginManager, lambda: self.plugin_manager)
        
        # REGISTER AI provider based on configuration
        provider_type = self.config.get("ai.provider", "openai")
        if provider_type == "openai":
            self.container.register_singleton(AIProvider, OpenAIProvider)
        elif provider_type == "anthropic":
            self.container.register_singleton(AIProvider, AnthropicProvider)
        
        # REGISTER other components
        self.container.register_transient(PerformanceMonitor, PerformanceMonitor)
        self.container.register_transient(ErrorRecoveryManager, ErrorRecoveryManager)
    
    async def process_request(self, request_type: str, request_data: Dict) -> Dict[str, Any]:
        # RESOLVE required services
        ai_provider = self.container.resolve(AIProvider)
        performance_monitor = self.container.resolve(PerformanceMonitor)
        
        # GET appropriate prompt strategy from plugins
        strategy = self.plugin_manager.get_plugin("prompt_strategies", request_type)
        if not strategy:
            strategy = self.plugin_manager.get_plugin("prompt_strategies", "default")
        
        # EXECUTE request with monitoring
        with performance_monitor.track_request(request_type):
            result = await strategy.execute(request_data, {"ai_provider": ai_provider})
        
        return result
```

### AI Assistant Prompt for Help
```
Guide me in building scalable architecture patterns for enterprise AI applications:

1. How to implement dependency injection that supports testing and modularity
2. Plugin system design that allows easy extension without core code changes
3. Configuration management that works across development, staging, and production
4. Service registration patterns that support different lifecycle management needs
5. Architecture patterns that enable team development and maintenance at scale

Focus on patterns that support long-term maintainability and team collaboration.
```

### Validation Questions
- Can your architecture support multiple teams working on different components?
- Is your configuration system flexible enough for different deployment environments?
- Does your plugin system allow for easy extension without core changes?

### Bonus Exercises
1. **Microservice Architecture**: Split components into deployable microservices
2. **Event-Driven Architecture**: Implement pub/sub patterns for component communication
3. **Health Check System**: Monitor application and component health automatically

---

## 📊 Daily Assessment Quiz

### Knowledge Check (Research-Based)
Research and answer using your AI assistant:

1. **Research Prompt**: "Compare different Python async patterns for AI API clients. What are the performance and complexity trade-offs of each approach?"

2. **Research Prompt**: "Analyze production error handling strategies for AI applications. How do you balance automatic recovery with user notification?"

3. **Research Prompt**: "Investigate performance monitoring techniques for high-volume AI applications. What metrics are most critical for production systems?"

4. **Research Prompt**: "Research scalable architecture patterns for AI applications. How do you design systems that can handle both development and production requirements?"

5. **Research Prompt**: "Examine dependency injection and plugin patterns in Python. How do these patterns improve testability and maintainability in AI systems?"

### Practical Assessment
- [ ] Enterprise AI client with connection pooling and circuit breakers
- [ ] Comprehensive error handling with custom exceptions and recovery
- [ ] Performance monitoring with real-time metrics and auto-optimization
- [ ] Scalable architecture with dependency injection and plugin system
- [ ] Production-ready configuration and deployment patterns

---

## 🔮 Tomorrow Preview: First Agent Foundation

**Preparation Research Task:**
```
Research agent architecture patterns for Day 5:

1. What are the core components of an AI agent architecture?
2. How do you implement agent memory and state management?
3. What are the different types of AI agents and their use cases?
4. How do you design agent decision-making and tool usage patterns?
5. What are the best practices for agent testing and validation?

Focus on production-ready agent architectures that can be extended throughout the course.
```

Tomorrow you'll combine everything learned this week to build your first intelligent AI agent using the robust foundation and advanced techniques you've mastered.