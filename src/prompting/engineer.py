from typing import Dict, List, Optional
from collections import Counter
from src.core.foundation import AIFoundation


class PromptEngineer(AIFoundation):
    def __init__(self, model: str = None, provider: str = None, debug: bool = True):
        super().__init__(model, provider, debug)
        self.prompt_library: Dict[str, Dict] = {}
        self.performance_tracking: Dict[str, Dict[str, float]] = {}
        self._initialize_templates()

    def _initialize_templates(self):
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
            },
        }
        self.logger.info("Prompt templates initialized.")

    def zero_shot_prompt(self, task_description: str, content: str, instructions: Optional[str] = None) -> Dict:
        prompt = f"Task: {task_description}\n"
        if instructions:
            prompt += f"Instructions: {instructions}\n"
        prompt += f"Content: {content}\nResponse:"

        result_dict = self.basic_chat(prompt)
        if not result_dict.get("success"):
            return {"strategy": "zero_shot", "error": result_dict.get("error", "Unknown error")}

        response = result_dict.get("response")
        metadata = result_dict.get("metadata", {})

        self.performance_tracking["zero_shot"] = {
            "tokens_used": metadata.get("total_tokens", 0),
            "cost_estimate": self.estimate_cost(metadata),
        }

        return {
            "strategy": "zero_shot",
            "prompt": prompt,
            "response": response,
            "metrics": self.performance_tracking["zero_shot"],
        }

    def few_shot_prompt(self, task_description: str, examples: List[Dict[str, str]], new_input: str, instructions: Optional[str] = None) -> Dict:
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

        self.performance_tracking["few_shot"] = {
            "tokens_used": metadata.get("total_tokens", 0),
            "cost_estimate": self.estimate_cost(metadata),
        }

        return {
            "strategy": "few_shot",
            "prompt": prompt,
            "response": response,
            "metrics": self.performance_tracking["few_shot"],
        }

    def chain_of_thought_prompt(self, problem: str) -> Dict:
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

        self.performance_tracking["chain_of_thought"] = {
            "tokens_used": metadata.get("total_tokens", 0),
            "cost_estimate": self.estimate_cost(metadata),
        }

        return {
            "strategy": "chain_of_thought",
            "prompt": prompt,
            "response": response,
            "metrics": self.performance_tracking["chain_of_thought"],
        }

    def self_consistency_cot(self, problem: str, num_attempts: int = 3) -> Dict:
        reasoning_paths = []
        final_answers = []
        self.logger.info(f"Starting self-consistency with {num_attempts} attempts.")

        for i in range(num_attempts):
            self.logger.info(f"Attempt {i+1}/{num_attempts} for self-consistency.")
            result = self.chain_of_thought_prompt(problem)
            if result.get("response"):
                reasoning_paths.append(result["response"])
                answer_lines = [line for line in result["response"].split('\n') if "final answer" in line.lower()]
                if answer_lines:
                    final_answers.append(answer_lines[-1])
                else:
                    final_answers.append(result["response"].strip().split('\n')[-1])

        if not final_answers:
            return {"error": "Could not generate any responses."}

        answer_counts = Counter(final_answers)
        most_common_answer = answer_counts.most_common(1)[0][0] if answer_counts else "No consistent answer found."

        return {
            "strategy": "self_consistency_cot",
            "problem": problem,
            "reasoning_paths": reasoning_paths,
            "most_consistent_answer": most_common_answer,
            "answer_distribution": dict(answer_counts),
        }

    def add_custom_template(self, name: str, template_string: str, required_vars: List[str]):
        if name in self.prompt_library:
            self.logger.warning(f"Template '{name}' already exists. Overwriting.")
        self.prompt_library[name] = {
            "template": template_string,
            "required_vars": required_vars,
        }
        self.logger.info(f"Custom template '{name}' added successfully.")

    def template_prompt(self, template_name: str, variables: Dict[str, str]) -> Dict:
        if template_name not in self.prompt_library:
            error_msg = f"Template '{template_name}' not found in library."
            self.logger.error(error_msg)
            return {"strategy": "template", "error": error_msg}

        template_info = self.prompt_library[template_name]
        template = template_info["template"]
        required_vars = template_info["required_vars"]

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
            "tokens_used": metadata.get("total_tokens", 0),
            "cost_estimate": self.estimate_cost(metadata),
        }

        return {
            "strategy": "template",
            "template_name": template_name,
            "prompt": prompt,
            "response": response,
        }

    def compare_strategies(self, task: str, content: str, examples: Optional[List[Dict[str, str]]] = None, instructions: Optional[str] = None) -> Dict:
        results = {}

        zero_shot_result = self.zero_shot_prompt(task, content, instructions)
        results["zero_shot"] = zero_shot_result

        if examples:
            few_shot_result = self.few_shot_prompt(task, examples, content, instructions)
            results["few_shot"] = few_shot_result

            comparison = {
                "better_strategy": "few_shot" if few_shot_result["metrics"]["tokens_used"] <= zero_shot_result["metrics"]["tokens_used"] else "zero_shot",
                "token_difference": abs(few_shot_result["metrics"]["tokens_used"] - zero_shot_result["metrics"]["tokens_used"]),
                "cost_comparison": {
                    "zero_shot": zero_shot_result["metrics"]["cost_estimate"],
                    "few_shot": few_shot_result["metrics"]["cost_estimate"],
                },
            }
            results["comparison"] = comparison

        return results

    @staticmethod
    def estimate_cost(usage: Dict[str, int]) -> float:
        token_rate = 0.000002
        return round(usage.get("total_tokens", 0) * token_rate, 6)
