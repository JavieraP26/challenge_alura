# CodeFlow - Conceptos Básicos

## Introducción

Este documento detalla los conceptos fundamentales que necesitas entender para trabajar efectivamente con CodeFlow. Cada concepto construye sobre el anterior, así que recomendamos leerlo en orden.

## 1. CI/CD: El Flujo Completo

### ¿Qué es CI/CD?

**CI (Integración Continua)**: Es la práctica de integrar cambios de código frecuentemente (varias veces al día) en un repositorio compartido. Cada integración se verifica automáticamente mediante builds y tests.

**CD (Despliegue Continuo)**: Es la práctica de desplegar automáticamente los cambios que pasan CI directamente a producción.

### Beneficios de CI/CD

- **Detección temprana de errores**: Los problemas se encuentran rápidamente
- **Feedback rápido**: Los desarrolladores saben inmediatamente si algo funciona
- **Despliegues frecuentes**: Puedes sacar features a usuarios más rápido
- **Menor riesgo**: Cambios pequeños y frecuentes son más seguros que cambios grandes

## 2. Pipeline: El Corazón de CodeFlow

### Estructura de un Pipeline

Un pipeline en CodeFlow tiene esta estructura general:

```
Trigger → Build → Test → Deploy → Monitor
```

### Fases del Pipeline

#### Trigger (Disparador)
Es el evento que inicia todo. Tipos comunes:
- **Push a rama**: Cuando haces push a `main` o `develop`
- **Pull Request**: Cuando creas un PR para revisar
- **Manual**: Un click en la interfaz de CodeFlow
- **Scheduled**: Un horario específico (ej: deploy nightly)
- **Webhook**: Desde otra herramienta externa

#### Build (Construcción)
En esta fase se compila tu código:
- Se clona el repositorio
- Se instalan dependencias (`npm install`, `pip install`, etc)
- Se compila el código (si es necesario)
- Se genera un artefacto (binario, imagen Docker, etc)

**Ejemplo** (Node.js):
```bash
npm install
npm run build
docker build -t myapp:v1.0.0 .
```

#### Test (Pruebas)
Se ejecutan diferentes tipos de pruebas:
- **Unit Tests**: Prueban funciones individuales
- **Integration Tests**: Prueban cómo interactúan componentes
- **E2E Tests**: Prueban el flujo completo desde la perspectiva del usuario
- **Security Scans**: Buscan vulnerabilidades conocidas

**Ejemplo**:
```bash
npm test                    # Pruebas unitarias
npm run test:integration   # Pruebas de integración
npm run test:e2e          # Pruebas end-to-end
```

Si alguna prueba falla, el pipeline se detiene y no continúa al Deploy.

#### Deploy (Despliegue)
El artefacto generado en Build se despliega a un ambiente:
- Se transfiere el artefacto a los servidores destino
- Se actualiza la configuración si es necesario
- Se inicia/reinicia la aplicación
- Se ejecutan health checks

**Ambientes típicos**:
- Dev: Para desarrollo activo
- Staging: Para pruebas antes de producción
- Production: El ambiente en vivo

#### Monitor (Monitoreo)
Después del despliegue, CodeFlow verifica que todo está funcionando:
- Checks de salud de la aplicación
- Métricas de rendimiento
- Logs de aplicación
- Alertas configuradas

## 3. Métodos de Despliegue

### Blue-Green Deploy

Es el más seguro. Mantienes dos ambientes idénticos: uno "Blue" (anterior) y uno "Green" (nuevo).

```
Usuarios → Load Balancer ← Blue (v1.0)
                         ← Green (v1.1) [nuevo]

Cuando Green está listo y comprobado:
Usuarios → Load Balancer ← Blue (v1.0) [anterior]
                         ← Green (v1.1) [ACTIVO]

Rollback es instantáneo: vuelves el load balancer a Blue
```

**Ventajas**:
- Rollback instantáneo
- Fácil de debuggear
- Cero downtime

**Desventajas**:
- Costo de mantener dos ambientes

### Canary Deploy

Despliegas la nueva versión solo a un pequeño porcentaje de usuarios primero.

```
Versión 1.0: 95% de usuarios
Versión 1.1: 5% de usuarios [Canary, monitoreando]

Si todo va bien:
Versión 1.0: 50% de usuarios
Versión 1.1: 50% de usuarios

Si todo sigue bien:
Versión 1.0: 0% de usuarios
Versión 1.1: 100% de usuarios
```

**Ventajas**:
- Reduce riesgo
- Puedes detectar problemas en vivo con pocos usuarios afectados

**Desventajas**:
- Más lento que Blue-Green

### Rolling Deploy

Actualiza instancias una por una sin quitar todas simultáneamente.

```
Instancia 1: v1.0 → v1.1 (Traffic redirigido momentáneamente)
Instancia 2: v1.0 → v1.1
Instancia 3: v1.0 → v1.1
Instancia 4: v1.0 → v1.1

Resultado final: Todas en v1.1, cero downtime
```

**Ventajas**:
- Económico (no necesita ambientes duplicados)
- Cero downtime

**Desventajas**:
- Más lento
- Versiones mixtas durante el despliegue

## 4. Ambientes en CodeFlow

### Desarrollo (Dev)
- Ambiente de trabajo para desarrolladores
- Frecuentes despliegues (múltiples por día)
- Datos pueden ser ficticios/de prueba
- Menos estricto en validaciones

### Staging (Pre-Producción)
- Copia exacta de Producción
- Última fase antes de ir a usuarios reales
- Datos similares a producción (o reales cacheados)
- Pruebas finales de integración
- Despliegues menos frecuentes (1-2 por día típicamente)

### Producción (Prod)
- Ambiente en vivo, donde los usuarios acceden
- Datos reales
- Máxima confiabilidad y performance
- Despliegues controlados y validados
- Rollback debe ser rápido si algo falla

## 5. Artifacts y Versioning

### ¿Qué es un Artifact?

Un artifact es el producto finalmente generado por tu pipeline que se despliega. Ejemplos:
- Archivo `.jar` (Java)
- Archivo `.war` (Web Java)
- Imagen Docker (cualquier lenguaje)
- Ejecutable binario (Go, Rust, C++)
- Bundle de JavaScript compilado

### Versionamiento Semántico

CodeFlow recomienda usar Semantic Versioning (SemVer) para tus releases:

```
MAJOR.MINOR.PATCH

Ejemplo: 1.5.3
         │ │ └─ PATCH: Bugfixes, cambios pequeños
         │ └──── MINOR: Nuevas features, compatibles
         └─────── MAJOR: Cambios que rompen compatibilidad
```

**Ejemplos**:
- `1.0.0` → `1.0.1`: Bugfix (PATCH)
- `1.0.1` → `1.1.0`: Nueva feature (MINOR)
- `1.1.0` → `2.0.0`: Cambio incompatible (MAJOR)

### Tagging en Git

Crea tags en tu repositorio para marcar versiones:

```bash
git tag -a v1.5.3 -m "Release version 1.5.3"
git push origin v1.5.3
```

CodeFlow automáticamente detecta estos tags y crea releases.

## 6. Health Checks y Validación

### ¿Qué es un Health Check?

Después de desplegar, CodeFlow verifica que tu aplicación está funcionando correctamente.

### Tipos de Health Checks

**HTTP Health Check**:
```
GET /health → Espera respuesta 200 OK
```

**Port Check**:
```
¿Puerto 8080 está escuchando? ¿Responde?
```

**Custom Script**:
```bash
#!/bin/bash
curl -f http://localhost:8080/api/status || exit 1
```

### Configuración en CodeFlow

```yaml
healthChecks:
  enabled: true
  endpoint: "/health"
  interval: 10 # segundos
  timeout: 5   # segundos
  retries: 3
```

Si 3 intentos fallan, CodeFlow automáticamente:
1. Notifica al equipo
2. Inicia un rollback
3. Restaura la versión anterior

## 7. Rollback: Vuelta Atrás

### ¿Cuándo hacer Rollback?

- Health checks fallan repetidamente
- Métricas críticas caen (CPU, memoria, errores)
- Usuario reporta error crítico inmediatamente post-deploy
- Timeout de request aumenta significativamente

### Tipos de Rollback

**Automático**:
```
Deploy falla Health Check → Automáticamente reverter a versión anterior
```

**Manual**:
```
Equipo hace click en botón "Rollback" en la interfaz de CodeFlow
```

**Time-based**:
```
Si en los primeros 5 minutos hay X% de errores → Rollback automático
```

## 8. Secrets y Configuraciones

### Secretos vs Configuración

**Secretos** (no deben estar en Git):
- API Keys
- Database Passwords
- JWT Secrets
- Credentials de servicios externos

**Configuración** (puede estar en Git):
- URLs de APIs
- Puertos
- Timeouts
- Feature flags

### Cómo Manejar Secretos en CodeFlow

CodeFlow provee un Secrets Manager:
1. Guardas el secret en CodeFlow (encriptado)
2. En tu pipeline, lo inyectas como variable de entorno
3. Tu aplicación lo lee de la variable de entorno

```yaml
deploy:
  env:
    DATABASE_URL: ${SECRET:db_password}
    API_KEY: ${SECRET:external_api_key}
```

## Resumen

| Concepto | Definición |
|----------|-----------|
| **Pipeline** | Secuencia automatizada de pasos |
| **Trigger** | Evento que inicia el pipeline |
| **Build** | Compilación y generación de artefacto |
| **Test** | Ejecución de pruebas automatizadas |
| **Deploy** | Despliegue a un ambiente |
| **Health Check** | Validación post-despliegue |
| **Rollback** | Reversión a versión anterior |
| **Artifact** | Producto generado (binario, imagen, etc) |

---

**Documentación creada**: 2026-07-26  
**Versión**: 1.0
