# CodeFlow - Preguntas Frecuentes (FAQ)

## General

### ¿Qué es CodeFlow?
CodeFlow es una plataforma SaaS que automatiza el ciclo completo de despliegue de aplicaciones, desde el código en tu repositorio hasta servidores en producción. Automatiza build, test y deploy con máxima confiabilidad.

### ¿Cuánto cuesta CodeFlow?
- **Developer**: Gratis (hasta 1 usuario, 3 pipelines)
- **Team**: $29/mes por usuario (hasta 10 usuarios)
- **Enterprise**: Precio custom (contacta a sales)

### ¿Qué lenguajes de programación soporta?
CodeFlow soporta cualquier lenguaje:
- Node.js, Python, Java, Go, Rust, C#, PHP, Ruby, etc.

Usa imágenes Docker para tener control total sobre el entorno.

### ¿Puedo usar CodeFlow con repositorios privados?
Sí. CodeFlow integra con repositorios privados en:
- GitHub (público y privado)
- GitLab (público y privado)
- Bitbucket (público y privado)
- Azure DevOps

### ¿Mis datos están seguros?
Sí. CodeFlow:
- Encripta datos en tránsito (HTTPS/TLS)
- Encripta secretos en reposo
- Cumple con SOC 2, GDPR
- No almacena código fuente
- Todos los datos se pueden borrar bajo demanda

---

## Pipelines

### ¿Cuántas veces por día puedo ejecutar un pipeline?
Sin límite. Puedes hacer deploy decenas de veces por día si quieres.

### ¿Qué pasa si mi pipeline es muy lento?
Típicamente un pipeline toma:
- Build: 2-5 minutos
- Test: 2-10 minutos
- Deploy: 1-3 minutos

**Para optimizar**:
1. Cachea dependencias (`npm ci` en lugar de `npm install`)
2. Paraleliza tests
3. Usa imágenes Docker más pequeñas
4. Corre pruebas menos frecuentes en ciertas ramas

### ¿Puedo tener pipelines diferentes para diferentes ramas?
Sí, en `codeflow.yml`:
```yaml
trigger:
  - push:
      branches:
        - main      # Pipeline A
        - develop   # Pipeline B
        - feature/* # Pipeline C
```

### ¿Qué pasa si mi test falla?
El pipeline se detiene inmediatamente. Las fases siguientes (Deploy) no se ejecutan. Debes:
1. Revisar por qué falló el test
2. Arreglar el código
3. Hacer push nuevamente

### ¿Puedo ejecutar un pipeline manualmente?
Sí. En CodeFlow Dashboard:
1. Ve a **Pipelines**
2. Selecciona tu pipeline
3. Click **Run Manual Deploy**
4. Selecciona rama/versión
5. Click **Execute**

### ¿Puedo ver el historial de pipelines pasados?
Sí. En **Dashboard → Pipeline History** ves:
- Cuándo se ejecutó
- Qué branch/commit
- Si pasó o falló
- Tiempo de ejecución
- Quién lo disparó

---

## Despliegues

### ¿Cuál es la mejor estrategia de deploy para mí?

**Blue-Green**:
- ✅ Rollback instantáneo
- ✅ Fácil de debuggear
- ❌ Costo (dos ambientes)
- **Ideal para**: Apps críticas donde cero downtime es esencial

**Canary**:
- ✅ Bajo riesgo
- ✅ Puedes detectar problemas en vivo
- ❌ Más lento (5-15 minutos)
- **Ideal para**: Apps con muchos usuarios donde fallos son costosos

**Rolling**:
- ✅ Económico (no necesita ambiente duplicado)
- ✅ Rápido (2-5 minutos)
- ❌ Versiones mixtas durante deploy
- **Ideal para**: Apps sin estado (stateless) o donde estado es temporal

### ¿Qué es Zero-Downtime?
Significa que los usuarios NO experimentan ninguna interrupción del servicio durante el deploy. La app sigue respondiendo requests sin interrupciones.

CodeFlow logra esto mediante:
- Blue-Green: Cambio instantáneo de tráfico
- Canary: Transición gradual
- Rolling: Actualización progresiva sin quitar todas las instancias

### ¿Cómo hago rollback?

**Automático** (configurado):
```yaml
rollback_policy:
  auto_rollback: true
  error_threshold: 5
```

Si 5% de errores ocurren en primeros 5 minutos, rollback automático a versión anterior.

**Manual**:
1. En CodeFlow Dashboard
2. Ve a **Deployments**
3. Encuentra el deployment que quieres revertir
4. Click **Rollback**
5. Selecciona versión anterior
6. Click **Execute**

Rollback típicamente toma 1-3 minutos.

### ¿Puedo desplegar sin ejecutar tests?
Técnicamente sí (configurando pipeline), pero **no lo recomendamos**.

Los tests son tu red de seguridad. Sin ellos:
- Cambios rotos llegan a producción
- Tiempo de debugging aumenta
- Más rollbacks necesarios

### ¿Qué pasa si despliegue y luego todos los usuarios ven un error?
Con Canary Deploy:
- Primero solo 10% de usuarios ven el error
- Rollback automático se dispara
- 90% de usuarios nunca vieron el error

Con Blue-Green:
- Puedes hacer rollback en segundos

Con Rolling:
- Si health check falla, el deploy se detiene
- Versión anterior sigue funcionando

### ¿Puedo desplegar solo a ciertos usuarios?
Sí, con Canary Deploy. Canary normalmente significa:
- 10% de usuarios (o específico grupo de regiones)
- Monitorea por X minutos
- Si todo bien, expande a más usuarios

---

## Ambientes

### ¿Necesito 3 ambientes (Dev, Staging, Prod)?
Técnicamente no, pero es una best practice:

- **Dev**: Para probar localmente cambios antes de push
- **Staging**: Para probar cambios antes de producción (ambiente real)
- **Production**: Para usuarios reales

Mínimo recomendado es **Staging + Producción**. 

Solo Dev sin Staging es riesgoso (problemas que no apareció en dev pueden aparecer en prod).

### ¿Puedo tener múltiples instancias en Producción?
Sí. Típicamente:

```
Producción:
  - prod1.example.com (instancia 1)
  - prod2.example.com (instancia 2)
  - prod3.example.com (instancia 3)

Load Balancer distribuye tráfico entre las 3
```

CodeFlow despliega a todas automáticamente (si usas Rolling deploy, una a la vez).

### ¿Puedo desplegar versiones diferentes a ambientes diferentes?
Sí. En `codeflow.yml`:

```yaml
deploy:
  staging:
    strategy: blue-green
    approval: false      # Auto-deploy
    version: latest
  
  production:
    strategy: canary
    approval: true       # Requiere aprobación manual
    version: tagged      # Solo tags (v1.0.0, v1.1.0)
```

---

## Seguridad

### ¿Cómo manejo contraseñas y API keys?
Usa **Secrets** en CodeFlow:

1. **Settings → Secrets**
2. Crea un secret: `DATABASE_PASSWORD=xxx`
3. En pipeline: `env: DB_PASS=${SECRET:DATABASE_PASSWORD}`
4. Tu app lo lee de variable de entorno

**Nunca** hagas commit de secretos a Git.

### ¿CodeFlow puede modificar mi código?
No. CodeFlow:
- Solo **lee** tu repositorio
- Solo **ejecuta** comandos que defines
- **Nunca** hace commits
- **Nunca** modifica tu código

### ¿Qué si alguien obtiene acceso no autorizado?
CodeFlow tiene:
- **Role-based Access Control (RBAC)**
  - Admin: Todo
  - DevOps: Crear/editar pipelines y deploys
  - Developer: Ver pipelines, ejecutar manuales
- **Audit Logs**: Quién hizo qué y cuándo
- **Two-Factor Authentication (2FA)**: Opcional pero recomendado

### ¿Cómo reporto una vulnerabilidad de seguridad?
Email a: **security@codeflow.io**

No reportes vulnerabilidades públicamente. Veremos y parcharemos lo antes posible.

---

## Troubleshooting

### Mi pipeline falla diciendo "Permission denied"
**Causas comunes**:
1. Archivo de configuración tiene permisos restringidos
2. Variable de entorno no está definida
3. Secret no está configurado

**Solución**:
1. Verifica permisos de archivo: `chmod 644 codeflow.yml`
2. En CodeFlow Settings, revisa variables y secrets
3. Verifica que el secret existe: `Settings → Secrets`

### Health check falla post-deploy, pero app funciona localmente
**Causas comunes**:
1. Endpoint `/health` no existe
2. App tarda más que el timeout
3. App escucha en puerto diferente

**Solución**:
1. SSH a servidor: `curl http://localhost:8080/health`
2. Aumenta timeout en `codeflow.yml`: `timeout: 30`
3. Verifica que app escucha en puerto correcto

### Deploy tarda mucho
**Causas comunes**:
1. Tests son muy lentos
2. Build (compilación) es lenta
3. Transfer de artefactos es lento

**Solución**:
1. Paraleliza tests (`npm test -- --parallel`)
2. Usa caché de dependencias
3. Comprime artefactos antes de transferencia

### Rollback automático sigue ocurriendo
**Causas comunes**:
1. App tiene bugs que causan errores
2. `error_threshold` está muy bajo
3. Health check es demasiado estricto

**Solución**:
1. Revisa logs: ¿Qué error ocurre?
2. Aumenta `error_threshold`: `error_threshold: 10` (10%)
3. Relaja health check: `timeout: 10`, `retries: 5`

### ¿Cómo veo los logs de mi deploy?
En CodeFlow Dashboard:
1. Ve a **Deployments**
2. Haz click en el deployment
3. **Logs** muestra output completo de cada paso

También puedes SSH al servidor:
```bash
ssh user@prod1.example.com
tail -f /var/log/myapp.log
```

---

## Integración con Herramientas Externas

### ¿Puedo integrar CodeFlow con Slack?
Sí. **Settings → Integrations → Slack**

Recibirás notificaciones como:
```
🚀 Deploy Started
Repository: myapp
Branch: main
Deployment: Staging
```

### ¿Puedo integrar con DataDog, New Relic, etc.?
Sí, mediante webhooks. En `codeflow.yml`:

```yaml
notifications:
  webhook:
    url: "https://api.datadoghq.com/api/v1/events"
    events: [on_success, on_failure]
    headers:
      DD-API-KEY: "${SECRET:datadog_key}"
```

### ¿Puedo disparar un deploy desde otra herramienta?
Sí, usando la API de CodeFlow:

```bash
curl -X POST https://api.codeflow.io/deployments \
  -H "Authorization: Bearer $CODEFLOW_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "pipeline": "my-pipeline",
    "environment": "staging",
    "version": "main"
  }'
```

---

## Best Practices

### ¿Cuándo debo hacer deploy a Producción?
- Después de testing en Staging
- Durante horas de oficina (alguien puede hacer rollback rápidamente)
- Después de code review
- Cuando el equipo está disponible

### ¿Debo hacer deploy varias veces al día?
Sí, si es posible. Deploys pequeños y frecuentes son más seguros que cambios grandes:
- Errores son más fáciles de encontrar
- Rollback impacta a menos usuarios
- Feedback es más rápido

### ¿Qué debería tener en Staging vs Producción?
```
Staging:
- Datos similares a prod (anónimizados)
- Infraestructura similar
- Probar antes de prod

Producción:
- Datos reales
- Alta disponibilidad
- Backups automáticos
```

### ¿Cuándo usar Canary vs Blue-Green?
```
Canary:
- Apps con muchos usuarios
- Cambios grandes/riesgosos
- Quieres monitoreo de usuarios reales

Blue-Green:
- Apps críticas
- Rollback debe ser instantáneo
- Cambios menores
```

---

**Documentación creada**: 2026-07-26  
**Versión**: 1.0  
**Última actualización**: 2026-07-26
