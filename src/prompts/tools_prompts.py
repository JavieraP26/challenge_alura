"""
Tool-specific prompts for CodeFlow Agent.
These prompts describe how to use each tool available to the agent.
"""

SEARCH_DOCUMENTS_TOOL = """
Herramienta: search_documents

Descripción: Busca información en la documentación oficial de CodeFlow.

Uso: Usa esta herramienta cuando necesites encontrar información específica sobre:
- Cómo configurar algo
- Conceptos de CodeFlow
- Pasos a seguir para un proceso
- Diferencias entre opciones

Ejemplos de búsqueda:
- "blue-green deploy" → Explicación de Blue-Green deployment
- "health check configuration" → Cómo configurar health checks
- "rollback" → Cómo hacer rollback
- "pipeline yaml" → Estructura del archivo codeflow.yml

Retorna: Fragmentos relevantes de la documentación
"""

RETRIEVE_CONTEXT_TOOL = """
Herramienta: retrieve_context

Descripción: Recupera contexto similar de documentos usando embedding/RAG.

Uso: Usa esta herramienta para encontrar:
- Ejemplos de configuración
- Casos de uso similares
- Mejores prácticas relacionadas
- Troubleshooting de problemas

Parámetros:
- query: Lo que estás buscando
- top_k: Número de resultados (default: 3)
- threshold: Similitud mínima (0.0-1.0, default: 0.7)

Retorna: Documentos ordenados por relevancia
"""

FAQ_LOOKUP_TOOL = """
Herramienta: faq_lookup

Descripción: Busca respuestas en la sección FAQ.

Uso: Usa cuando la pregunta probablemente ya esté respondida en FAQ:
- Preguntas de usuarios comunes
- Troubleshooting básico
- Información general sobre pricing
- Seguridad y privacidad

Ejemplos:
- "¿Cuánto cuesta CodeFlow?"
- "¿Cómo reporto una vulnerabilidad?"
- "¿Mi pipeline es muy lento, cómo optimizo?"

Retorna: Respuestas del FAQ directamente
"""

CODE_EXAMPLE_TOOL = """
Herramienta: code_example_tool

Descripción: Obtiene ejemplos de código de la documentación.

Uso: Cuando necesitas proporcionar ejemplos de configuración:
- Ejemplos de codeflow.yml
- Scripts de deploy
- Configuración de ambientes
- Health check scripts

Parámetros:
- language: El lenguaje del ejemplo (yaml, bash, javascript, etc)
- topic: Qué tipo de ejemplo (pipeline, deploy, secret, etc)

Retorna: Ejemplos formateados con syntax highlighting
"""

TOOL_DESCRIPTIONS = """
Descripción de herramientas disponibles para el agente CodeFlow:

1. **search_documents**
   - Función: Busca información en documentación oficial
   - Mejor para: Preguntas específicas sobre cómo hacer algo
   - Entrada: Query de búsqueda
   - Salida: Texto relevante de documentos

2. **retrieve_rag_context**
   - Función: Recupera contexto similar usando embeddings
   - Mejor para: Encontrar ejemplos y casos de uso relacionados
   - Entrada: Query de búsqueda
   - Salida: Documentos ordenados por relevancia

3. **faq_lookup**
   - Función: Busca en FAQ
   - Mejor para: Preguntas muy comunes
   - Entrada: Término de búsqueda
   - Salida: Respuesta del FAQ

4. **format_response**
   - Función: Estructura una respuesta
   - Mejor para: Formatear respuestas complejas
   - Entrada: Información cruda
   - Salida: Respuesta estructurada

5. **validate_answer**
   - Función: Valida que la respuesta es correcta
   - Mejor para: Verificar respuestas antes de enviar
   - Entrada: Pregunta y respuesta
   - Salida: Validación o sugerencias

GUÍA DE SELECCIÓN:
- Pregunta simple → search_documents
- Pregunta con contexto → retrieve_rag_context
- Pregunta muy común → faq_lookup
- Respuesta compleja → format_response después de search
"""

PROMPT_TOOL_INSTRUCTION = """
Instrucciones para seleccionar y usar herramientas:

REGLA 1: Evalúa la pregunta
- ¿Es específica y técnica? → search_documents
- ¿Necesita contexto amplio? → retrieve_rag_context
- ¿Es pregunta común? → faq_lookup

REGLA 2: Busca la información necesaria
- Usa las herramientas apropiadas
- Recopila al menos 2-3 fragmentos de información
- Si no encuentras suficiente, busca de otra forma

REGLA 3: Estructura la respuesta
- Si tienes información, úsala directamente
- Si es respuesta compleja, usa format_response
- Valida la respuesta antes de entregar

REGLA 4: Si no encuentras información
- Búsqueda fallida → indica claramente
- Sé honesto: "No encontré esa información en la documentación"
- Sugiere alternativas o documentación relacionada

Ejemplo de flujo:
1. Usuario pregunta: "¿Cuál es mejor, Blue-Green o Canary?"
2. Agent piensa: "Pregunta de comparación, necesito buscar ambos"
3. Action: search_documents("blue-green deploy advantages")
4. Action: search_documents("canary deploy advantages")
5. Observation: Obtiene información de ambos
6. Final Answer: Proporciona respuesta comparativa
"""
