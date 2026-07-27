"""
Document loader for CodeFlow Agent.
Handles loading and processing documents from various formats.
"""

import os
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime


class Document:
    """Represents a single document."""

    def __init__(
        self,
        content: str,
        source: str,
        metadata: Dict[str, Any] = None,
    ):
        self.content = content
        self.source = source
        self.metadata = metadata or {}
        self.loaded_at = datetime.now()

    def __repr__(self):
        return f"Document(source='{self.source}', length={len(self.content)})"


class DocumentLoader:
    """Base class for document loaders."""

    def load(self, path: str) -> List[Document]:
        """Load documents from path."""
        raise NotImplementedError

    def _get_file_size(self, path: str) -> int:
        """Get file size in bytes."""
        return os.path.getsize(path)

    def _get_file_modified_time(self, path: str) -> str:
        """Get file modification time."""
        timestamp = os.path.getmtime(path)
        return datetime.fromtimestamp(timestamp).isoformat()


class DirectoryDocumentLoader:
    """Loads documents from a directory."""

    def __init__(
        self,
        documents_path: str = "./documents",
        file_extensions: List[str] = None,
    ):
        self.documents_path = Path(documents_path)
        self.file_extensions = file_extensions or [".md", ".pdf", ".txt"]

        if not self.documents_path.exists():
            raise FileNotFoundError(f"Documents directory not found: {documents_path}")

    def load_all(self) -> List[Document]:
        """Load all supported documents from directory."""
        documents = []

        for ext in self.file_extensions:
            for file_path in self.documents_path.glob(f"*{ext}"):
                doc = self._load_single_file(str(file_path))
                if doc:
                    documents.append(doc)

        return sorted(documents, key=lambda d: d.source)

    def _load_single_file(self, file_path: str) -> Document:
        """Load a single file based on extension."""
        file_path_obj = Path(file_path)
        ext = file_path_obj.suffix.lower()

        try:
            if ext == ".md":
                return self._load_markdown(file_path)
            elif ext == ".pdf":
                return self._load_pdf(file_path)
            elif ext == ".txt":
                return self._load_text(file_path)
        except Exception as e:
            print(f"Error loading {file_path}: {e}")
            return None

    def _load_markdown(self, file_path: str) -> Document:
        """Load a Markdown file."""
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        return Document(
            content=content,
            source=Path(file_path).name,
            metadata={
                "format": "markdown",
                "file_size": os.path.getsize(file_path),
                "modified": self._get_file_modified_time(file_path),
            }
        )

    def _load_pdf(self, file_path: str) -> Document:
        """Load a PDF file."""
        try:
            from PyPDF2 import PdfReader

            reader = PdfReader(file_path)
            content = ""

            for page_num in range(len(reader.pages)):
                page = reader.pages[page_num]
                content += page.extract_text() + "\n"

            return Document(
                content=content,
                source=Path(file_path).name,
                metadata={
                    "format": "pdf",
                    "pages": len(reader.pages),
                    "file_size": os.path.getsize(file_path),
                    "modified": self._get_file_modified_time(file_path),
                }
            )
        except ImportError:
            raise ImportError("PyPDF2 is required to load PDF files. Install with: pip install PyPDF2")

    def _load_text(self, file_path: str) -> Document:
        """Load a plain text file."""
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        return Document(
            content=content,
            source=Path(file_path).name,
            metadata={
                "format": "text",
                "file_size": os.path.getsize(file_path),
                "modified": self._get_file_modified_time(file_path),
            }
        )

    def _get_file_modified_time(self, path: str) -> str:
        """Get file modification time."""
        timestamp = os.path.getmtime(path)
        return datetime.fromtimestamp(timestamp).isoformat()

    def get_document_count(self) -> Dict[str, int]:
        """Get count of documents by type."""
        documents = self.load_all()
        counts = {}

        for doc in documents:
            fmt = doc.metadata.get("format", "unknown")
            counts[fmt] = counts.get(fmt, 0) + 1

        return counts

    def get_total_content_size(self) -> int:
        """Get total size of all content in characters."""
        documents = self.load_all()
        return sum(len(doc.content) for doc in documents)


def load_documents(documents_path: str = "./documents") -> List[Document]:
    """Convenience function to load all documents."""
    loader = DirectoryDocumentLoader(documents_path)
    return loader.load_all()


def print_document_stats(documents_path: str = "./documents") -> None:
    """Print statistics about loaded documents."""
    loader = DirectoryDocumentLoader(documents_path)
    docs = loader.load_all()

    print(f"\n📊 Document Loading Statistics")
    print(f"{'─' * 50}")
    print(f"Total documents: {len(docs)}")
    print(f"Formats: {loader.get_document_count()}")
    print(f"Total content: {loader.get_total_content_size():,} characters")
    print(f"\nLoaded documents:")
    for doc in docs:
        size = len(doc.content)
        print(f"  • {doc.source:40} ({size:,} chars)")
    print(f"{'─' * 50}\n")
