from typing import Dict, List, Optional
from AIFoundation import AIFoundation
from collections import Counter

class PromptEngineer(AIFoundation):
    """
    PromptEngineer extends AIFoundation to support zero-shot and few-shot prompting,
    including performance tracking and comparison of strategies.
    """

    def __init__(self,model: str, provider: str, debug=True):
        super().__init__(model, provider, debug=True)
        self.prompt_library: Dict[str, Dict] = {}
        self.performance_tracking: Dict[str, Dict[str, float]] = {}
        self._initialize_templates()

    def _initialize_templates(self):
        """Initializes a library of prompt templates."""
        self.prompt_library = {
            "summarize": {
                "template": "Task: Summarize the following content.\nInstructions: {instructions}\nContent: {content}\nResponse:",
                "required_vars": ["content", "instructions"],
            },
            "classify": {
                "template": "Task: Classify the following text into one of these categories: {categories}.\nText: {text}\nClassification:",
                "required_vars": ["text", "categories"],
            },
            "extract_info": {
                "template": "Task: Extract the following information from the text: {information_to_extract}.\nText: {text}\nExtracted Information:",
                "required_vars": ["text", "information_to_extract"],
            }
        }
        self.logger.info("Prompt templates initialized.")

    def zero_shot_prompt(self, task_description: str, content: str, instructions: Optional[str] = None) -> Dict:
        """
        Constructs and sends a zero-shot prompt.

        Args:
            task_description: A brief description of the task.
            content: The input content for the task.
            instructions: Optional detailed instructions.

        Returns:
            A dict containing the prompt, response, and performance metrics.
        """
        prompt = f"Task: {task_description}\n"
        if instructions:
            prompt += f"Instructions: {instructions}\n"
        prompt += f"Content: {content}\nResponse:"

        result_dict = self.basic_chat(prompt)
        if not result_dict.get("success"):
            # Handle the error case where the chat failed
            return {"strategy": "zero_shot", "error": result_dict.get("error", "Unknown error")}

        response = result_dict.get("response")
        metadata = result_dict.get("metadata", {})

        self.performance_tracking['zero_shot'] = {
            'tokens_used': metadata.get('total_tokens', 0),
            'cost_estimate': self.estimate_cost(metadata)
        }

        return {
            "strategy": "zero_shot",
            "prompt": prompt,
            "response": response,
            "metrics": self.performance_tracking['zero_shot']
        }

    def few_shot_prompt(self, task_description: str, examples: List[Dict[str, str]], new_input: str, instructions: Optional[str] = None) -> Dict:
        """
        Constructs and sends a few-shot prompt with examples.

        Args:
            task_description: A brief description of the task.
            examples: A list of dicts with 'input' and 'output' keys.
            new_input: The new input to be processed.
            instructions: Optional detailed instructions.

        Returns:
            A dict containing the prompt, response, and performance metrics.
        """
        prompt = f"Task: {task_description}\n"
        if instructions:
            prompt += f"Instructions: {instructions}\n"
        prompt += "Examples:\n"
        for ex in examples:
            prompt += f"Input: {ex['input']}\nOutput: {ex['output']}\n"
        prompt += f"Now apply the same pattern:\nInput: {new_input}\nOutput:"

        result_dict = self.basic_chat(prompt)
        if not result_dict.get("success"):
            return {"strategy": "few_shot", "error": result_dict.get("error", "Unknown error")}

        response = result_dict.get("response")
        metadata = result_dict.get("metadata", {})

        self.performance_tracking['few_shot'] = {
            'tokens_used': metadata.get('total_tokens', 0),
            'cost_estimate': self.estimate_cost(metadata)
        }

        return {
            "strategy": "few_shot",
            "prompt": prompt,
            "response": response,
            "metrics": self.performance_tracking['few_shot']
        }

    def chain_of_thought_prompt(self, problem: str) -> Dict:
        """
        Constructs and sends a Chain-of-Thought (CoT) prompt.

        Args:
            problem: The problem statement that requires reasoning.

        Returns:
            A dict containing the prompt, response with reasoning, and metrics.
        """
        prompt = (
            f"Problem: {problem}\n\n"
            "Let's think step by step to arrive at the solution:\n"
            "1. First, I will understand the core question and identify the key pieces of information.\n"
            "2. Second, I will break down the problem into smaller, manageable steps.\n"
            "3. Third, I will solve each step, showing my work and reasoning clearly.\n"
            "4. Finally, I will consolidate the results from the steps to form the final answer.\n\n"
            "My step-by-step reasoning is:"
        )

        result_dict = self.basic_chat(prompt)
        if not result_dict.get("success"):
            return {"strategy": "chain_of_thought", "error": result_dict.get("error", "Unknown error")}

        response = result_dict.get("response")
        metadata = result_dict.get("metadata", {})

        self.performance_tracking['chain_of_thought'] = {
            'tokens_used': metadata.get('total_tokens', 0),
            'cost_estimate': self.estimate_cost(metadata)
        }

        return {
            "strategy": "chain_of_thought",
            "prompt": prompt,
            "response": response,
            "metrics": self.performance_tracking['chain_of_thought']
        }

    def self_consistency_cot(self, problem: str, num_attempts: int = 3) -> Dict:
        """
        Runs CoT multiple times to find the most consistent answer.

        Args:
            problem: The problem statement.
            num_attempts: The number of reasoning paths to generate.

        Returns:
            A dict with all reasoning paths and the most consistent final answer.
        """
        reasoning_paths = []
        final_answers = []
        self.logger.info(f"Starting self-consistency with {num_attempts} attempts.")

        for i in range(num_attempts):
            self.logger.info(f"Attempt {i+1}/{num_attempts} for self-consistency.")
            result = self.chain_of_thought_prompt(problem)
            if result.get("response"):
                reasoning_paths.append(result["response"])
                # A simple heuristic to extract the final answer
                answer_lines = [line for line in result["response"].split('\n') if "final answer" in line.lower()]
                if answer_lines:
                    final_answers.append(answer_lines[-1])
                else:
                    # Fallback to the last non-empty line
                    final_answers.append(result["response"].strip().split('\n')[-1])

        if not final_answers:
            return {"error": "Could not generate any responses."}

        # Find the most common answer
        answer_counts = Counter(final_answers)
        most_common_answer = answer_counts.most_common(1)[0][0] if answer_counts else "No consistent answer found."

        return {
            "strategy": "self_consistency_cot",
            "problem": problem,
            "reasoning_paths": reasoning_paths,
            "most_consistent_answer": most_common_answer,
            "answer_distribution": dict(answer_counts)
        }

    def add_custom_template(self, name: str, template_string: str, required_vars: List[str]):
        """
        Adds a new custom template to the prompt library.

        Args:
            name: The name of the template.
            template_string: The template string with placeholders like {variable}.
            required_vars: A list of required variable names.
        """
        if name in self.prompt_library:
            self.logger.warning(f"Template '{name}' already exists. Overwriting.")
        
        self.prompt_library[name] = {
            "template": template_string,
            "required_vars": required_vars
        }
        self.logger.info(f"Custom template '{name}' added successfully.")

    def template_prompt(self, template_name: str, variables: Dict[str, str]) -> Dict:
        """
        Generates and sends a prompt based on a stored template.

        Args:
            template_name: The name of the template to use.
            variables: A dictionary of variables to substitute into the template.

        Returns:
            A dict containing the filled prompt, response, and metrics.
        """
        if template_name not in self.prompt_library:
            error_msg = f"Template '{template_name}' not found in library."
            self.logger.error(error_msg)
            return {"strategy": "template", "error": error_msg}

        template_info = self.prompt_library[template_name]
        template = template_info["template"]
        required_vars = template_info["required_vars"]

        # Validate variables
        missing_vars = [var for var in required_vars if var not in variables]
        if missing_vars:
            error_msg = f"Missing required variables for template '{template_name}': {', '.join(missing_vars)}"
            self.logger.error(error_msg)
            return {"strategy": "template", "error": error_msg}

        prompt = template.format(**variables)

        result_dict = self.basic_chat(prompt)
        if not result_dict.get("success"):
            return {"strategy": "template", "error": result_dict.get("error", "Unknown error")}

        response = result_dict.get("response")
        metadata = result_dict.get("metadata", {})

        perf_key = f"template_{template_name}"
        self.performance_tracking[perf_key] = {
            'tokens_used': metadata.get('total_tokens', 0),
            'cost_estimate': self.estimate_cost(metadata)
        }

        return {
            "strategy": "template",
            "template_name": template_name,
            "prompt": prompt,
            "response": response,
            
            }

    def compare_strategies(self, task: str, content: str, examples: Optional[List[Dict[str, str]]] = None, instructions: Optional[str] = None) -> Dict:
        """
        Compares zero-shot and few-shot responses for a given task.

        Args:
            task: The task description.
            content: The input content for zero-shot and few-shot.
            examples: Optional list of examples for few-shot.
            instructions: Optional instructions.

        Returns:
            A dict comparing both strategies in terms of response and metrics.
        """
        results = {}

        zero_shot_result = self.zero_shot_prompt(task, content, instructions)
        results['zero_shot'] = zero_shot_result

        if examples:
            few_shot_result = self.few_shot_prompt(task, examples, content, instructions)
            results['few_shot'] = few_shot_result

            # Simple comparison logic
            comparison = {
                'better_strategy': 'few_shot' if few_shot_result['metrics']['tokens_used'] <= zero_shot_result['metrics']['tokens_used'] else 'zero_shot',
                'token_difference': abs(few_shot_result['metrics']['tokens_used'] - zero_shot_result['metrics']['tokens_used']),
                'cost_comparison': {
                    'zero_shot': zero_shot_result['metrics']['cost_estimate'],
                    'few_shot': few_shot_result['metrics']['cost_estimate']
                }
            }
            results['comparison'] = comparison

        return results

    def estimate_cost(self, usage: Dict[str, int]) -> float:
        """
        Estimate the cost based on token usage. Adjust rates based on your provider.

        Args:
            usage: A dictionary with token usage data.

        Returns:
            Estimated cost in dollars.
        """
        token_rate = 0.000002  # Example rate: $0.002 per 1K tokens
        return round(usage.get('total_tokens', 0) * token_rate, 6)

# Example main() function
def main():
    pe = PromptEngineer(model='llama3.2:1b', provider='ollama')
    
    task = "Summarize the following article"
    content = "OpenAI has released a new AI model that can..."
    instructions = "Write a short and clear summary under 50 words."
    
    examples = [
        {"input": "The cat sat on the mat. It looked around.", "output": "A cat sat on a mat and looked around."},
        {"input": "John went to the store. He bought milk.", "output": "John went to the store and bought milk."}
    ]

    # result = pe.compare_strategies(task, content, examples, instructions)
    result = pe.template_prompt("summarize", {"content": content, "instructions": instructions})
    fewshot = pe.few_shot_prompt(task_description=task, examples=examples, new_input=content, instructions=instructions)


    
    # print("Comparison Result:")
    print('few shot example')
    print(fewshot)

if __name__ == "__main__":
    main()
