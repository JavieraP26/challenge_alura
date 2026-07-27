"""
Generate example Q&A pairs for documentation.
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent import create_and_run_agent


EXAMPLE_QUESTIONS = [
    # Basic questions
    "¿Qué es CodeFlow?",
    "¿Para qué sirve CodeFlow?",
    "¿Cuáles son las características principales de CodeFlow?",

    # Deployment strategies
    "¿Cuál es la diferencia entre Blue-Green y Canary deploy?",
    "¿Cuándo debería usar Blue-Green deploy?",
    "¿Cuándo debería usar Canary deploy?",
    "¿Qué es Rolling deploy?",

    # Configuration
    "¿Cómo configuro un pipeline en CodeFlow?",
    "¿Cuál es la estructura del archivo codeflow.yml?",
    "¿Cómo defino múltiples ambientes?",
    "¿Cómo guardo secretos en CodeFlow?",

    # Troubleshooting
    "¿Qué debo hacer si mi health check falla?",
    "¿Cómo hago un rollback si algo falla?",
    "¿Mi pipeline es muy lento, cómo optimizo?",
    "¿Cómo veo los logs de mi deploy?",

    # Security & Best Practices
    "¿Cómo protejo mis credenciales en CodeFlow?",
    "¿CodeFlow puede modificar mi código?",
    "¿Cuál es el mejor método de deploy para una app con muchos usuarios?",
    "¿Cuántas veces por día puedo hacer deploy?",
]


def generate_examples(output_file: str = "examples.json"):
    """Generate example Q&A pairs."""
    print("\n" + "="*70)
    print("GENERATING EXAMPLE Q&A PAIRS")
    print("="*70)

    agent = create_and_run_agent(mode="simple")

    if not agent:
        print("❌ Agent not initialized")
        return False

    examples = []
    output_path = Path(__file__).parent.parent / output_file

    for i, question in enumerate(EXAMPLE_QUESTIONS, 1):
        print(f"\n[{i}/{len(EXAMPLE_QUESTIONS)}] {question}")

        try:
            response = agent.answer_question(question)

            if response.get("error"):
                print(f"  ⚠️  Error: {response['error'][:50]}")
                example = {
                    "question": question,
                    "answer": None,
                    "sources": [],
                    "error": response["error"],
                }
            else:
                answer = response.get("answer", "")
                sources = response.get("sources", [])

                print(f"  ✅ Generated answer ({len(answer)} chars)")
                if sources:
                    print(f"  📚 Sources: {', '.join(sources)}")

                example = {
                    "question": question,
                    "answer": answer,
                    "sources": sources,
                    "error": None,
                }

            examples.append(example)

        except Exception as e:
            print(f"  ❌ Exception: {e}")
            examples.append({
                "question": question,
                "answer": None,
                "sources": [],
                "error": str(e),
            })

    # Save to file
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(examples, f, ensure_ascii=False, indent=2)

    print("\n" + "="*70)
    print(f"✅ Generated {len(examples)} examples")
    print(f"📄 Saved to: {output_path}")
    print("="*70 + "\n")

    return True


def print_examples_summary(examples_file: str = "examples.json"):
    """Print summary of generated examples."""
    output_path = Path(__file__).parent.parent / examples_file

    if not output_path.exists():
        print(f"❌ File not found: {output_path}")
        return

    with open(output_path, "r", encoding="utf-8") as f:
        examples = json.load(f)

    print("\n" + "="*70)
    print("EXAMPLE Q&A SUMMARY")
    print("="*70)

    successful = sum(1 for e in examples if not e.get("error"))
    failed = sum(1 for e in examples if e.get("error"))

    print(f"\nTotal: {len(examples)} examples")
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")

    print("\n" + "="*70)
    print("SAMPLE QUESTIONS")
    print("="*70)

    for i, example in enumerate(examples[:5], 1):
        print(f"\n{i}. Q: {example['question']}")
        answer = example.get("answer")
        if answer:
            answer_preview = answer[:150] + "..." if len(answer) > 150 else answer
            print(f"   A: {answer_preview}")
        else:
            print(f"   A: [Error] {example.get('error', 'Unknown error')}")

        sources = example.get("sources", [])
        if sources:
            print(f"   📚 Sources: {', '.join(sources)}")

    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--summary":
        print_examples_summary()
    else:
        generate_examples()
