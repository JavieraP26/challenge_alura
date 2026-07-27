# Quick Start - CodeFlow Agent

Guía rápida para empezar en 5 minutos.

## 1️⃣ Instalación (2 min)

```bash
# Clonar y entrar al directorio
git clone https://github.com/JavieraP26/challenge_alura.git
cd challenge_alura

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

## 2️⃣ Configuración (1 min)

```bash
# Copiar template de variables de entorno
cp .env.example .env

# Editar .env y agregar tu COHERE_API_KEY
# Consigue una gratis en: https://cohere.com
nano .env  # o usa tu editor favorito
```

Archivo `.env` debe verse así:
```
COHERE_API_KEY=tu_api_key_aqui
EMBEDDINGS_MODEL=embed-english-v3.0
LLM_MODEL=command-r-plus
ENVIRONMENT=development
DEBUG=true
```

## 3️⃣ Ejecutar (2 min)

### Opción A: API HTTP (recomendado)

```bash
python main.py
```

Abre en tu navegador: **http://localhost:8000/api/docs**

Ahora puedes:
- Ver documentación interactiva
- Probar endpoints
- Hacer requests

### Opción B: Chat Interactivo

```bash
python -m src.agent.main
```

Ingresa preguntas directamente en la terminal.

### Opción C: Testing Automático

```bash
python scripts/test_agent.py
```

Ejecuta 4 tests para validar que todo funcione.

## 🧪 Pruebas Rápidas

### Desde curl

```bash
# Health check
curl http://localhost:8000/api/health

# Preguntar algo
curl -X POST http://localhost:8000/api/answer \
  -H "Content-Type: application/json" \
  -d '{"question": "¿Qué es CodeFlow?"}'
```

### Desde Swagger UI

1. Abre: http://localhost:8000/api/docs
2. Click en "Try it out"
3. Ingresa una pregunta
4. Click "Execute"

## 📚 Preguntas de Ejemplo

Prueba estas preguntas:

1. "¿Qué es CodeFlow?"
2. "¿Cuál es la diferencia entre Blue-Green y Canary?"
3. "¿Cómo hago un rollback?"
4. "¿Cómo configuro secretos?"
5. "¿Cuál es el mejor método de deploy?"

## 🚀 Deploy en Vercel (1 minuto)

```bash
# 1. Push a GitHub
git add .
git commit -m "ready for deployment"
git push origin main

# 2. Ve a https://vercel.com
# 3. Conecta tu repositorio
# 4. Agrega variable: COHERE_API_KEY
# 5. Deploy automático
```

Tu API estará en: `https://tu-proyecto.vercel.app/api/docs`

## ⚡ Comandos Útiles

```bash
# Ver documentación API
python main.py
# Abre http://localhost:8000/api/docs

# Ejecutar tests
python scripts/test_agent.py

# Generar ejemplos Q&A
python scripts/generate_examples.py

# Ver ejemplos generados
python scripts/generate_examples.py --summary

# Modo debug
DEBUG=true python main.py

# Limpiar vector store
rm -rf data/
```

## 🐛 Troubleshooting

**Error: "COHERE_API_KEY not set"**
- Asegúrate de que `.env` tiene tu API key
- Ejecuta: `echo $COHERE_API_KEY` para verificar

**Error: "Module not found"**
- Activa el venv: `source venv/bin/activate`
- Reinstala: `pip install -r requirements.txt`

**La API tarda mucho en iniciar**
- Primera ejecución indexa documentos (normal)
- Próximas veces serán más rápidas
- El índice se cachea en `data/`

**Respuestas cortas o irrelevantes**
- Revisa que los documentos estén en `documents/`
- Ejecuta: `python scripts/test_agent.py` para diagnosticar
- Los documentos markdown deben tener contenido suficiente

## 📖 Documentación Completa

Ver [README.md](README.md) para:
- Arquitectura del proyecto
- Componentes detallados
- Tecnologías usadas
- Ejemplos avanzados

## ✅ Checklist

- [ ] Python 3.10+ instalado
- [ ] Repositorio clonado
- [ ] Venv creado y activado
- [ ] Dependencias instaladas (`pip install -r requirements.txt`)
- [ ] `.env` configurado con COHERE_API_KEY
- [ ] Servidor corriendo (`python main.py`)
- [ ] API respondiendo (http://localhost:8000/api/health)
- [ ] Swagger UI accesible (http://localhost:8000/api/docs)

## 🎉 ¡Listo!

Tu agente está corriendo. Ahora puedes:

1. **Hacer preguntas** en http://localhost:8000/api/docs
2. **Ver documentación** en `/documents`
3. **Ejecutar tests** con `python scripts/test_agent.py`
4. **Deployar** en Vercel cuando estés listo

¡Diviértete! 🚀
