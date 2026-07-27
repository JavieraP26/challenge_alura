"""
Agent state definition for LangGraph.
Defines the state that flows through the agent graph.
"""

from typing import List, Dict, Any
from dataclasses import dataclass, field


@dataclass
class AgentState:
    """State that flows through the agent graph."""

    question: str
    context: List[str] = field(default_factory=list)
    reasoning: str = ""
    intermediate_steps: List[Dict[str, str]] = field(default_factory=list)
    answer: str = ""
    sources: List[str] = field(default_factory=list)
    error: str = ""
    is_final: bool = False

    def add_context(self, context: List[str]) -> None:
        """Add retrieved context."""
        self.context = context

    def add_reasoning(self, reasoning: str) -> None:
        """Add reasoning step."""
        self.reasoning = reasoning

    def add_step(self, action: str, observation: str) -> None:
        """Add intermediate step."""
        step = {
            "action": action,
            "observation": observation,
        }
        self.intermediate_steps.append(step)

    def set_answer(self, answer: str, sources: List[str] = None) -> None:
        """Set final answer."""
        self.answer = answer
        if sources:
            self.sources = sources
        self.is_final = True

    def set_error(self, error: str) -> None:
        """Set error state."""
        self.error = error
        self.is_final = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "question": self.question,
            "context": self.context,
            "reasoning": self.reasoning,
            "intermediate_steps": self.intermediate_steps,
            "answer": self.answer,
            "sources": self.sources,
            "error": self.error,
        }
