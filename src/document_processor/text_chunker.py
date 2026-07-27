"""
Text chunking for document processing.
Splits documents into manageable chunks for RAG indexing.
"""

from typing import List, Dict, Any
import re


class TextChunk:
    """Represents a chunk of text from a document."""

    def __init__(
        self,
        content: str,
        source: str,
        chunk_id: int,
        start_char: int = 0,
        metadata: Dict[str, Any] = None,
    ):
        self.content = content
        self.source = source
        self.chunk_id = chunk_id
        self.start_char = start_char
        self.end_char = start_char + len(content)
        self.metadata = metadata or {}

    def __repr__(self):
        return f"TextChunk(source='{self.source}', id={self.chunk_id}, size={len(self.content)})"


class TextChunker:
    """Splits documents into chunks for RAG."""

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ):
        """
        Initialize chunker.

        Args:
            chunk_size: Target size of each chunk in characters
            chunk_overlap: Number of overlapping characters between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_text(
        self,
        text: str,
        source: str = "unknown",
        preserve_headers: bool = True,
    ) -> List[TextChunk]:
        """
        Split text into chunks.

        Args:
            text: Text to chunk
            source: Source document name
            preserve_headers: Try to preserve headers with content

        Returns:
            List of TextChunk objects
        """
        if preserve_headers:
            return self._chunk_with_headers(text, source)
        else:
            return self._chunk_simple(text, source)

    def _chunk_simple(self, text: str, source: str) -> List[TextChunk]:
        """Simple chunking by character count."""
        chunks = []
        chunk_id = 0
        start_pos = 0

        while start_pos < len(text):
            end_pos = min(start_pos + self.chunk_size, len(text))

            # Try to break at a sentence boundary
            if end_pos < len(text):
                last_period = text.rfind(".", start_pos, end_pos)
                if last_period > start_pos + self.chunk_size // 2:
                    end_pos = last_period + 1

            chunk_content = text[start_pos:end_pos].strip()

            if chunk_content:
                chunk = TextChunk(
                    content=chunk_content,
                    source=source,
                    chunk_id=chunk_id,
                    start_char=start_pos,
                    metadata={
                        "chunk_method": "simple",
                        "char_start": start_pos,
                        "char_end": end_pos,
                    }
                )
                chunks.append(chunk)
                chunk_id += 1

            start_pos = end_pos - self.chunk_overlap

        return chunks

    def _chunk_with_headers(self, text: str, source: str) -> List[TextChunk]:
        """Chunk text while preserving markdown headers."""
        sections = self._split_by_headers(text)
        chunks = []
        chunk_id = 0

        for section_header, section_content in sections:
            section_text = section_header + "\n" + section_content if section_header else section_content

            # If section is small enough, keep as one chunk
            if len(section_text) <= self.chunk_size:
                chunk = TextChunk(
                    content=section_text.strip(),
                    source=source,
                    chunk_id=chunk_id,
                    metadata={
                        "chunk_method": "header_aware",
                        "header": section_header,
                    }
                )
                chunks.append(chunk)
                chunk_id += 1
            else:
                # Break section into smaller chunks
                sub_chunks = self._chunk_simple(section_text, source)
                for sub_chunk in sub_chunks:
                    sub_chunk.chunk_id = chunk_id
                    sub_chunk.metadata["header"] = section_header
                    sub_chunk.metadata["chunk_method"] = "header_aware"
                    chunks.append(sub_chunk)
                    chunk_id += 1

        return chunks

    def _split_by_headers(self, text: str) -> List[tuple]:
        """Split text into sections by markdown headers."""
        lines = text.split("\n")
        sections = []
        current_header = None
        current_content = []

        for line in lines:
            # Check if line is a markdown header
            if re.match(r"^#+\s", line):
                # Save previous section
                if current_content or current_header:
                    sections.append((current_header or "", "\n".join(current_content)))

                current_header = line.strip()
                current_content = []
            else:
                current_content.append(line)

        # Save last section
        if current_content or current_header:
            sections.append((current_header or "", "\n".join(current_content)))

        return [s for s in sections if s[1].strip()]  # Filter empty sections

    def chunk_documents(
        self,
        documents: List,  # List of Document objects
        preserve_headers: bool = True,
    ) -> List[TextChunk]:
        """
        Chunk multiple documents.

        Args:
            documents: List of Document objects
            preserve_headers: Try to preserve headers

        Returns:
            List of all TextChunk objects from all documents
        """
        all_chunks = []

        for doc in documents:
            chunks = self.chunk_text(
                doc.content,
                source=doc.source,
                preserve_headers=preserve_headers,
            )
            all_chunks.extend(chunks)

        return all_chunks

    def get_chunking_stats(self, chunks: List[TextChunk]) -> Dict[str, Any]:
        """Get statistics about chunks."""
        if not chunks:
            return {}

        sizes = [len(c.content) for c in chunks]
        sources = set(c.source for c in chunks)

        return {
            "total_chunks": len(chunks),
            "total_characters": sum(sizes),
            "avg_chunk_size": sum(sizes) / len(sizes),
            "min_chunk_size": min(sizes),
            "max_chunk_size": max(sizes),
            "sources": list(sources),
            "chunks_per_source": {
                source: len([c for c in chunks if c.source == source])
                for source in sources
            }
        }


def print_chunking_stats(chunks: List[TextChunk]) -> None:
    """Print chunking statistics."""
    chunker = TextChunker()
    stats = chunker.get_chunking_stats(chunks)

    if not stats:
        print("No chunks to analyze")
        return

    print(f"\n📦 Text Chunking Statistics")
    print(f"{'─' * 50}")
    print(f"Total chunks: {stats['total_chunks']}")
    print(f"Total characters: {stats['total_characters']:,}")
    print(f"Average chunk size: {stats['avg_chunk_size']:.0f} characters")
    print(f"Chunk size range: {stats['min_chunk_size']} - {stats['max_chunk_size']}")
    print(f"Documents: {len(stats['sources'])}")
    print(f"\nChunks per source:")
    for source, count in stats['chunks_per_source'].items():
        print(f"  • {source:40} {count} chunks")
    print(f"{'─' * 50}\n")
