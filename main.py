"""
AI Engineering — Week 1: Foundation & Prompt Engineering
Single entry point for the entire project.
"""

import sys
from typing import Optional


def run_cli():
    from src.core.foundation import AIFoundation

    ai = AIFoundation(model="llama3.2:1b", provider="ollama", debug=True)

    print("=" * 60)
    print("  Day 1: AI Foundation — Connection Test & Basic Chat")
    print("=" * 60)

    result = ai.test_connection()
    if result["success"]:
        print(f"  Model: {result['model']}")
        print(f"  Response: {result['response']}")
    else:
        print(f"  Connection failed: {result['message']}")
        return

    messages = [
        "What is artificial intelligence?",
        "Explain what an AI Engineer does.",
        "What are the key skills needed for AI development?",
    ]
    for i, msg in enumerate(messages, 1):
        print(f"\n  [{i}] User: {msg}")
        r = ai.basic_chat(msg)
        if r["success"]:
            print(f"      AI: {r['response'][:120]}...")
            print(f"      Tokens: {r['metadata']['total_tokens']} | "
                  f"Cost: ${r['metadata']['estimated_cost']:.6f}")

    stats = ai.get_session_stats()
    print(f"\n  Session stats: {stats['total_requests']} requests, "
          f"{stats['total_tokens']} tokens, "
          f"${stats['total_cost']:.6f} cost")

    ai.save_session_log()


def run_prompting():
    from src.prompting.engineer import PromptEngineer

    pe = PromptEngineer(model="llama3.2:1b", provider="ollama")

    task = "Summarize the following article"
    content = (
        "OpenAI has released a new AI model that can reason through complex "
        "problems step by step, achieving breakthrough results in mathematics "
        "and coding benchmarks."
    )
    instructions = "Write a short and clear summary under 50 words."

    examples = [
        {"input": "The cat sat on the mat. It looked around.",
         "output": "A cat sat on a mat and looked around."},
        {"input": "John went to the store. He bought milk.",
         "output": "John went to the store and bought milk."},
    ]

    print("=" * 60)
    print("  Day 2: Prompt Engineering — Strategy Comparison")
    print("=" * 60)

    result = pe.template_prompt("summarize", {"content": content, "instructions": instructions})
    print(f"\n  Template prompt response: {result.get('response', 'N/A')[:120]}...")

    fewshot = pe.few_shot_prompt(
        task_description=task, examples=examples, new_input=content, instructions=instructions
    )
    print(f"\n  Few-shot response: {fewshot.get('response', 'N/A')[:120]}...")

    cot = pe.chain_of_thought_prompt("Explain the concept of recursion in programming.")
    print(f"\n  Chain-of-thought response: {cot.get('response', 'N/A')[:200]}...")


def run_server(host: str = "0.0.0.0", port: int = 8000):
    import uvicorn
    uvicorn.run("src.web.app:app", host=host, port=port, reload=True)


def main():
    args = sys.argv[1:] if len(sys.argv) > 1 else []

    if not args:
        print("Usage: python main.py [cli|prompting|server]")
        print("  cli        Run Day 1 foundation examples")
        print("  prompting  Run Day 2 prompt engineering examples")
        print("  server     Start the FastAPI web server")
        return

    command = args[0]
    if command == "cli":
        run_cli()
    elif command == "prompting":
        run_prompting()
    elif command == "server":
        run_server()
    else:
        print(f"Unknown command: {command}")
        print("Available: cli, prompting, server")


if __name__ == "__main__":
    main()
