"""
Main orchestration for CodeFlow Agent.
Handles initialization and coordination of all components.
"""

from typing import Optional, Dict, Any
from ..document_processor import (
    DirectoryDocumentLoader,
    TextChunker,
    print_document_stats,
    print_chunking_stats,
)
from ..rag import RAGPipeline, get_embeddings_manager
from ..config import settings
from .react_agent import CodeFlowReActAgent, SimpleCodeFlowAgent
from .state import AgentState


class CodeFlowAgentOrchestrator:
    """Orchestrates the full CodeFlow Agent pipeline."""

    def __init__(self, mode: str = "react"):
        """
        Initialize orchestrator.

        Args:
            mode: "react" for full reasoning or "simple" for fast answers
        """
        self.mode = mode
        self.rag_pipeline = None
        self.agent = None

    def initialize(self) -> bool:
        """
        Initialize all components.

        Returns:
            True if initialization successful
        """
        try:
            print("\n🚀 Initializing CodeFlow Agent...")

            # Step 1: Load documents
            print("\n📚 Loading documents...")
            loader = DirectoryDocumentLoader(settings.DOCUMENTS_PATH)
            documents = loader.load_all()
            print(f"✓ Loaded {len(documents)} documents")
            print_document_stats(settings.DOCUMENTS_PATH)

            # Step 2: Chunk documents
            print("\n✂️  Chunking documents...")
            chunker = TextChunker(chunk_size=1000, chunk_overlap=200)
            chunks = chunker.chunk_documents(documents, preserve_headers=True)
            print(f"✓ Created {len(chunks)} chunks")
            print_chunking_stats(chunks)

            # Step 3: Initialize embeddings
            print("\n🔢 Initializing embeddings...")
            embeddings_manager = get_embeddings_manager()
            print(f"✓ Using embeddings: {embeddings_manager.__class__.__name__}")
            dimension = embeddings_manager.get_embedding_dimension()
            print(f"✓ Embedding dimension: {dimension}")

            # Step 4: Initialize RAG
            print("\n🔍 Initializing RAG pipeline...")
            self.rag_pipeline = RAGPipeline(
                embeddings_manager=embeddings_manager,
                store_path=settings.VECTOR_STORE_PATH,
            )
            self.rag_pipeline.index_documents(chunks)
            stats = self.rag_pipeline.get_stats()
            print(f"✓ Vector store ready: {stats['total_vectors']} vectors")

            # Step 5: Initialize agent
            print(f"\n🤖 Initializing {self.mode.upper()} agent...")
            if self.mode == "react":
                self.agent = CodeFlowReActAgent(self.rag_pipeline)
            else:
                self.agent = SimpleCodeFlowAgent(self.rag_pipeline)
            print(f"✓ Agent ready in {self.mode} mode")

            print("\n✅ CodeFlow Agent initialized successfully!\n")
            return True

        except Exception as e:
            print(f"\n❌ Initialization error: {e}\n")
            return False

    def answer_question(self, question: str) -> Dict[str, Any]:
        """
        Answer a question.

        Args:
            question: User question

        Returns:
            Response dictionary
        """
        if not self.agent:
            return {
                "question": question,
                "answer": None,
                "error": "Agent not initialized",
            }

        if self.mode == "react":
            state = self.agent.process_question(question)
            return self.agent.get_response_dict(state)
        else:
            return self.agent.answer_question(question)

    def interactive_mode(self) -> None:
        """Run in interactive mode for testing."""
        if not self.agent:
            print("Agent not initialized")
            return

        print("\n💬 CodeFlow Agent - Interactive Mode")
        print("=" * 50)
        print("Type 'exit' or 'quit' to stop\n")

        while True:
            try:
                question = input("You: ").strip()

                if question.lower() in ["exit", "quit"]:
                    print("\nGoodbye! 👋\n")
                    break

                if not question:
                    continue

                print(f"\n🤔 Thinking...\n")
                response = self.answer_question(question)

                if response.get("error"):
                    print(f"❌ Error: {response['error']}\n")
                else:
                    print(f"Assistant: {response['answer']}\n")

                    if response.get("sources"):
                        print(f"Sources: {', '.join(response['sources'])}\n")

            except KeyboardInterrupt:
                print("\n\nInterrupted. Goodbye! 👋\n")
                break
            except Exception as e:
                print(f"Error: {e}\n")


def create_and_run_agent(mode: str = "react") -> CodeFlowAgentOrchestrator:
    """
    Create and initialize agent.

    Args:
        mode: "react" or "simple"

    Returns:
        Initialized orchestrator
    """
    orchestrator = CodeFlowAgentOrchestrator(mode=mode)
    if orchestrator.initialize():
        return orchestrator
    return None


if __name__ == "__main__":
    # Run interactive agent
    agent = create_and_run_agent(mode="simple")
    if agent:
        agent.interactive_mode()
