"""
ReAct Agent for CodeFlow.
Implements Reasoning + Acting pattern with RAG integration.
"""

from typing import List, Dict, Any
import cohere
from ..rag import RAGPipeline
from ..prompts import (
    SYSTEM_PROMPT_ES,
    RAG_CONTEXT_PROMPT,
    REASONING_PROMPT,
    REFINEMENT_PROMPT,
)
from ..config import settings
from .state import AgentState


class CodeFlowReActAgent:
    """ReAct agent for CodeFlow documentation."""

    def __init__(self, rag_pipeline: RAGPipeline = None):
        """
        Initialize agent.

        Args:
            rag_pipeline: RAGPipeline instance for retrieval
        """
        self.rag_pipeline = rag_pipeline
        self.client = cohere.ClientV2(api_key=settings.COHERE_API_KEY)
        self.model = settings.LLM_MODEL

    def process_question(self, question: str) -> AgentState:
        """
        Process a question through the ReAct loop.

        Args:
            question: User question

        Returns:
            AgentState with answer and reasoning
        """
        state = AgentState(question=question)

        try:
            # Step 1: Reason about the question
            state = self._reason(state)

            # Step 2: Retrieve relevant context
            state = self._retrieve_context(state)

            # Step 3: Generate answer
            state = self._generate_answer(state)

            # Step 4: Refine answer
            state = self._refine_answer(state)

            return state

        except Exception as e:
            state.set_error(str(e))
            return state

    def _reason(self, state: AgentState) -> AgentState:
        """
        Step 1: Reason about what's needed to answer the question.
        """
        reasoning_prompt = REASONING_PROMPT.format(question=state.question)

        response = self.client.messages.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": reasoning_prompt,
                }
            ],
            system=SYSTEM_PROMPT_ES,
            max_tokens=500,
        )

        reasoning = response.content[0].text
        state.add_reasoning(reasoning)
        state.add_step("THOUGHT", reasoning)

        return state

    def _retrieve_context(self, state: AgentState) -> AgentState:
        """
        Step 2: Retrieve relevant documents using RAG.
        """
        if not self.rag_pipeline:
            return state

        try:
            results = self.rag_pipeline.retrieve(state.question, k=5)

            context_texts = [r["text"] for r in results]
            state.add_context(context_texts)

            # Extract sources
            sources = set()
            for r in results:
                source = r["metadata"].get("source", "unknown")
                sources.add(source)

            state.sources = list(sources)
            state.add_step("RETRIEVAL", f"Retrieved {len(context_texts)} relevant chunks")

        except Exception as e:
            state.add_step("RETRIEVAL_ERROR", str(e))

        return state

    def _generate_answer(self, state: AgentState) -> AgentState:
        """
        Step 3: Generate answer based on context.
        """
        context_str = "\n\n".join(state.context)

        prompt = RAG_CONTEXT_PROMPT.format(
            context=context_str,
            question=state.question,
        )

        try:
            response = self.client.messages.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                system=SYSTEM_PROMPT_ES,
                max_tokens=1000,
            )

            answer = response.content[0].text
            state.answer = answer
            state.add_step("GENERATION", "Answer generated from context")

        except Exception as e:
            state.set_error(f"Error generating answer: {e}")

        return state

    def _refine_answer(self, state: AgentState) -> AgentState:
        """
        Step 4: Refine the answer for clarity.
        """
        if state.error:
            return state

        refinement_prompt = REFINEMENT_PROMPT.format(
            question=state.question,
            context="\n".join(state.context),
        )

        try:
            response = self.client.messages.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": refinement_prompt + f"\n\nRespuesta actual:\n{state.answer}",
                    }
                ],
                system=SYSTEM_PROMPT_ES,
                max_tokens=1200,
            )

            refined_answer = response.content[0].text
            state.answer = refined_answer
            state.add_step("REFINEMENT", "Answer refined for clarity")
            state.is_final = True

        except Exception as e:
            state.add_step("REFINEMENT_ERROR", str(e))
            state.is_final = True

        return state

    def get_response_dict(self, state: AgentState) -> Dict[str, Any]:
        """
        Convert AgentState to response dictionary.

        Args:
            state: AgentState instance

        Returns:
            Dictionary with formatted response
        """
        return {
            "question": state.question,
            "answer": state.answer,
            "sources": state.sources,
            "reasoning": state.reasoning,
            "steps": state.intermediate_steps,
            "error": state.error,
        }


class SimpleCodeFlowAgent:
    """Simplified agent without full ReAct (for faster responses)."""

    def __init__(self, rag_pipeline: RAGPipeline = None):
        """Initialize simple agent."""
        self.rag_pipeline = rag_pipeline
        self.client = cohere.ClientV2(api_key=settings.COHERE_API_KEY)
        self.model = settings.LLM_MODEL

    def answer_question(self, question: str) -> Dict[str, Any]:
        """
        Answer question with minimal overhead.

        Args:
            question: User question

        Returns:
            Response dictionary
        """
        # Retrieve context
        if self.rag_pipeline:
            results = self.rag_pipeline.retrieve(question, k=5)
            context_texts = [r["text"] for r in results]
            sources = list(set(r["metadata"].get("source", "unknown") for r in results))
        else:
            context_texts = []
            sources = []

        # Generate answer
        context_str = "\n\n".join(context_texts)
        prompt = RAG_CONTEXT_PROMPT.format(
            context=context_str,
            question=question,
        )

        try:
            response = self.client.messages.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                system=SYSTEM_PROMPT_ES,
                max_tokens=1000,
            )

            answer = response.content[0].text

            return {
                "question": question,
                "answer": answer,
                "sources": sources,
                "error": None,
            }

        except Exception as e:
            return {
                "question": question,
                "answer": None,
                "sources": [],
                "error": str(e),
            }
