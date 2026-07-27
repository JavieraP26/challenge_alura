# Challenge Alura - CodeFlow Agent 🤖

**Agente inteligente con LangGraph + RAG** para responder preguntas sobre la plataforma SaaS pedagógica **CodeFlow**.

Implementa el patrón **ReAct (Reasoning + Acting)** con **RAG (Retrieval-Augmented Generation)** para proporcionar respuestas precisas basadas en documentación oficial.

## ✨ Características

- ✅ **Patrón ReAct**: Reasoning → Retrieval → Generation → Refinement
- ✅ **RAG Completo**: Embeddings de Cohere + Vector Store FAISS
- ✅ **API REST**: FastAPI con documentación OpenAPI
- ✅ **Documentación Rica**: 4 documentos pedagógicos sobre CodeFlow
- ✅ **Listo para Deploy**: Configuración para Vercel, Render, Heroku
- ✅ **Testing**: Scripts de testing y generación de ejemplos

## 📁 Estructura del Proyecto

```
challenge-alura/
├── src/
│   ├── config/                  # Configuraciones centralizadas
│   │   └── settings.py
│   ├── prompts/                 # Prompts del agente
│   │   ├── system_prompts.py
│   │   ├── agent_prompts.py
│   │   └── tools_prompts.py
│   ├── document_processor/      # Carga y chunking de documentos
│   │   ├── document_loader.py
│   │   └── text_chunker.py
│   ├── rag/                     # Sistema RAG
│   │   ├── embeddings.py        # Cohere Embeddings
│   │   └── vector_store.py      # FAISS Vector Store
│   ├── agent/                   # Agente ReAct
│   │   ├── state.py
│   │   ├── react_agent.py
│   │   └── main.py
│   └── api/                     # API FastAPI
│       ├── app.py
│       └── routes.py
├── documents/                   # Documentación de CodeFlow
│   ├── 01_Introduccion_Plataforma.md
│   ├── 02_Conceptos_Basicos.md
│   ├── 03_Guia_Configuracion.md
│   └── 04_FAQ.md
├── scripts/                     # Scripts de testing
│   ├── test_agent.py
│   └── generate_examples.py
├── data/                        # Vector store (generado)
├── main.py                      # Entry point local
├── api/index.py                 # Entry point Vercel
├── vercel.json                  # Config Vercel
├── Procfile                     # Config Render/Heroku
└── requirements.txt             # Dependencias
```

## 🚀 Quickstart

### 1. Configuración Inicial

```bash
# Clonar repositorio
git clone https://github.com/JavieraP26/challenge_alura.git
cd challenge_alura

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Edita .env y agrega tu COHERE_API_KEY (gratis en https://cohere.com)
```

### 2. Ejecutar Localmente

```bash
# Modo API (HTTP)
python main.py
# Abre http://localhost:8000/api/docs en tu navegador

# Modo interactivo (chat)
python -m src.agent.main

# Testing
python scripts/test_agent.py

# Generar ejemplos Q&A
python scripts/generate_examples.py
```

### 3. Probar la API

```bash
# Salud del sistema
curl http://localhost:8000/api/health

# Responder pregunta (POST)
curl -X POST http://localhost:8000/api/answer \
  -H "Content-Type: application/json" \
  -d '{"question": "¿Qué es CodeFlow?"}'

# Responder pregunta (GET)
curl "http://localhost:8000/api/answer?question=¿Cuál%20es%20la%20diferencia%20entre%20Blue-Green%20y%20Canary?"

# Ver documentación interactiva
open http://localhost:8000/api/docs
```

## 📚 Documentación

### Documentos Incluidos

1. **01_Introduccion_Plataforma.md** (~2,000 palabras)
   - Qué es CodeFlow
   - Características principales
   - Arquitectura

2. **02_Conceptos_Basicos.md** (~2,500 palabras)
   - CI/CD fundamentals
   - Pipelines y Triggers
   - Métodos de deployment (Blue-Green, Canary, Rolling)
   - Health checks y Rollback

3. **03_Guia_Configuracion.md** (~2,800 palabras)
   - Paso a paso de setup
   - Configuración de ambientes
   - Secrets y variables de entorno
   - Integraciones

4. **04_FAQ.md** (~1,800 palabras)
   - Preguntas frecuentes
   - Troubleshooting
   - Best practices

### Ejemplos de Preguntas

El agente puede responder preguntas como:

- "¿Qué es CodeFlow?" → Explicación detallada
- "¿Cuál es la diferencia entre Blue-Green y Canary deploy?" → Comparativa con pros/contras
- "¿Cómo configuro un pipeline?" → Instrucciones step-by-step
- "¿Mi health check falla, qué hago?" → Troubleshooting
- "¿Cuál es el mejor método de deploy?" → Recomendación basada en contexto

## 🏗️ Arquitectura

### Flujo ReAct

```
Usuario pregunta
      ↓
1. THOUGHT: Razonar sobre la pregunta
      ↓
2. ACTION: Buscar contexto relevante (RAG)
      ↓
3. OBSERVATION: Procesar contexto recuperado
      ↓
4. REFLECTION: Generar respuesta
      ↓
5. REFINEMENT: Mejorar claridad
      ↓
Respuesta final con fuentes
```

### Componentes Clave

- **Embeddings**: Cohere (gratis) o SentenceTransformers (local)
- **Vector Store**: FAISS para búsqueda eficiente
- **LLM**: Cohere Command R+ para generación
- **API**: FastAPI con soporte ASGI/WSGI
- **Deploy**: Listo para Vercel, Render, Heroku

## 📦 Tecnologías

```
Backend:
- Python 3.11+
- FastAPI 0.109+
- Cohere API (gratis)
- FAISS para búsqueda vectorial
- LangGraph para orquestación

Frontend (Documentación):
- Swagger UI (auto-generado)

Deploy:
- Vercel (serverless)
- Render / Heroku (alternativas)
```

## 🧪 Testing

```bash
# Test completo (4 pruebas)
python scripts/test_agent.py

# Resultado esperado:
# ✅ PASSED: Initialization
# ✅ PASSED: Sample Questions
# ✅ PASSED: Edge Cases
# ✅ PASSED: RAG Quality
```

## 🌐 Deploy en Vercel

```bash
# 1. Push a GitHub
git push origin main

# 2. Conectar a Vercel
# - Ve a https://vercel.com
# - Conecta tu repositorio
# - Agrega variable de entorno: COHERE_API_KEY

# 3. Deploy automático
# Vercel deployará automáticamente en cada push

# 4. Tu API estará en:
# https://tu-proyecto.vercel.app/api/answer
# https://tu-proyecto.vercel.app/api/docs
```

## 📊 Estadísticas del Proyecto

- **Documentación**: 9,100+ palabras
- **Chunks**: ~40-50 chunks (según chunking)
- **Endpoints API**: 7 endpoints
- **Patrón**: ReAct + RAG
- **Cobertura**: 4 documentos + 20+ ejemplos

## 🎓 Aprendizajes

Este proyecto enseña:

1. **LangGraph**: Orquestación de agentes IA
2. **RAG**: Recuperación + Generación con LLMs
3. **Embeddings**: Vectorización de texto
4. **FAISS**: Búsqueda vectorial eficiente
5. **FastAPI**: Construcción de APIs modernas
6. **Serverless**: Deploy sin infraestructura
7. **Prompting**: Diseño de prompts efectivos
8. **Arquitectura Modular**: Código limpio y reutilizable

## 🤝 Contribuciones

Mejoras sugeridas:
- [ ] Agregar más documentos de ejemplo
- [ ] Implementar caché de respuestas
- [ ] Agregar autenticación/API keys
- [ ] Implementar logging y monitoreo
- [ ] Agregar tests unitarios
- [ ] Crear cliente web (Next.js/React)
- [ ] Agregar streaming de respuestas

## 📝 Licencia

MIT License - Ver LICENSE file

## 🙋 Support

Para preguntas o issues:
1. Revisa la documentación en `/documents`
2. Corre `python scripts/test_agent.py` para diagnóstico
3. Abre un issue en GitHub

---

**Creado para**: Challenge Alura - LangGraph Course  
**Tecnología**: Python + LangGraph + Cohere + FAISS + FastAPI  
**Status**: ✅ Production Ready
