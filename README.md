# Challenge Alura - CodeFlow Agent

Agente inteligente con LangGraph + RAG para responder preguntas sobre la plataforma SaaS pedagógica **CodeFlow**.

## Estructura

```
challenge-alura-langgraph/
├── src/
│   ├── config/              # Configuraciones centralizadas
│   ├── prompts/             # Prompts por dominio
│   ├── document_processor/  # Lectura de documentos
│   ├── rag/                 # Sistema RAG
│   ├── agent/               # Lógica del agente LangGraph
│   └── api/                 # API para Vercel
├── documents/               # PDFs/CSVs de documentos
├── data/                    # Vector store y datos procesados
├── .env.example             # Plantilla de variables de entorno
└── requirements.txt         # Dependencias
```

## Requisitos

- Python 3.10+
- API Key de Cohere (gratis en https://cohere.com)

## Setup

1. Clona el repositorio
2. Copia `.env.example` a `.env` y añade tu COHERE_API_KEY
3. Instala dependencias: `pip install -r requirements.txt`
4. Ejecuta el agente

## Tecnologías

- **LLM**: Cohere Command R+
- **Embeddings**: Cohere Embeddings
- **Framework**: LangGraph
- **Deploy**: Vercel
