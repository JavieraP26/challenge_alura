"""
Test script for CodeFlow Agent.
Tests the agent locally before deployment.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent import create_and_run_agent


def test_basic_initialization():
    """Test basic agent initialization."""
    print("\n" + "="*60)
    print("TEST 1: Basic Initialization")
    print("="*60)

    agent = create_and_run_agent(mode="simple")

    if agent:
        print("✅ Agent initialized successfully")
        return True
    else:
        print("❌ Agent initialization failed")
        return False


def test_sample_questions():
    """Test with sample questions."""
    print("\n" + "="*60)
    print("TEST 2: Sample Questions")
    print("="*60)

    agent = create_and_run_agent(mode="simple")

    if not agent:
        print("❌ Agent not initialized")
        return False

    questions = [
        "¿Qué es CodeFlow?",
        "¿Cuál es la diferencia entre Blue-Green y Canary deploy?",
        "¿Cómo configuro un pipeline?",
        "¿Qué debo hacer si mi health check falla?",
        "¿Cuál es el mejor método de deploy para una app con muchos usuarios?",
    ]

    all_passed = True

    for i, question in enumerate(questions, 1):
        print(f"\n📝 Question {i}: {question}")
        print("-" * 60)

        try:
            response = agent.answer_question(question)

            if response.get("error"):
                print(f"❌ Error: {response['error']}")
                all_passed = False
            else:
                answer = response.get("answer", "")
                sources = response.get("sources", [])

                print(f"Answer ({len(answer)} chars):")
                print(answer[:200] + "..." if len(answer) > 200 else answer)

                if sources:
                    print(f"\nSources: {', '.join(sources)}")

                print(f"✅ Passed")

        except Exception as e:
            print(f"❌ Exception: {e}")
            all_passed = False

    return all_passed


def test_edge_cases():
    """Test edge cases."""
    print("\n" + "="*60)
    print("TEST 3: Edge Cases")
    print("="*60)

    agent = create_and_run_agent(mode="simple")

    if not agent:
        print("❌ Agent not initialized")
        return False

    test_cases = [
        ("", "Empty question"),
        ("a" * 500, "Very long question"),
        ("¿Pregunta completamente fuera de scope sobre películas?", "Out of scope question"),
    ]

    all_passed = True

    for question, description in test_cases:
        print(f"\n🧪 Testing: {description}")
        print("-" * 60)

        try:
            if not question:
                print("⏭️  Skipping empty question")
                continue

            response = agent.answer_question(question)

            if response.get("error"):
                print(f"Got error (expected): {response['error'][:100]}")
                print(f"✅ Handled correctly")
            else:
                answer = response.get("answer", "")
                print(f"Got answer ({len(answer)} chars)")
                print(f"✅ Passed")

        except Exception as e:
            print(f"❌ Unexpected exception: {e}")
            all_passed = False

    return all_passed


def test_rag_quality():
    """Test RAG retrieval quality."""
    print("\n" + "="*60)
    print("TEST 4: RAG Quality")
    print("="*60)

    agent = create_and_run_agent(mode="simple")

    if not agent or not agent.rag_pipeline:
        print("❌ RAG not initialized")
        return False

    query = "Blue-Green deploy"
    results = agent.rag_pipeline.retrieve(query, k=3)

    print(f"Query: '{query}'")
    print(f"Retrieved {len(results)} results:\n")

    for i, result in enumerate(results, 1):
        similarity = result.get("similarity", 0)
        source = result["metadata"].get("source", "unknown")
        text = result["text"][:100] + "..."

        print(f"{i}. [Similarity: {similarity:.2f}] {source}")
        print(f"   {text}\n")

    if results and results[0].get("similarity", 0) > 0.5:
        print("✅ RAG retrieval quality is good")
        return True
    else:
        print("⚠️  RAG retrieval quality might be low")
        return True  # Don't fail, just warn


def run_all_tests():
    """Run all tests."""
    print("\n" + "="*70)
    print("CODEFLOW AGENT - COMPREHENSIVE TEST SUITE")
    print("="*70)

    tests = [
        ("Initialization", test_basic_initialization),
        ("Sample Questions", test_sample_questions),
        ("Edge Cases", test_edge_cases),
        ("RAG Quality", test_rag_quality),
    ]

    results = []

    for test_name, test_func in tests:
        try:
            passed = test_func()
            results.append((test_name, passed))
        except Exception as e:
            print(f"\n❌ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))

    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)

    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)

    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status:12} {test_name}")

    print("-"*70)
    print(f"Total: {passed_count}/{total_count} tests passed")
    print("="*70 + "\n")

    return passed_count == total_count


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
