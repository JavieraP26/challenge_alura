# CodeFlow - Guía de Configuración

## Introducción

Esta guía te ayudará a configurar CodeFlow para tu proyecto. Cubrimos desde la creación inicial de una cuenta hasta el primer despliegue.

## Paso 1: Crear una Cuenta

### Registro Inicial

1. Ve a www.codeflow.io
2. Click en "Sign Up"
3. Ingresa tu email y crea una contraseña
4. Verifica tu email (revisa spam si no ves el mail)
5. Completa tu perfil (nombre, empresa, rol)

### Tipos de Cuenta

- **Developer**: Para desarrolladores individuales (Gratis)
- **Team**: Para equipos pequeños ($29/mes)
- **Enterprise**: Para empresas grandes (custom pricing)

## Paso 2: Conectar tu Repositorio

### Repositorios Soportados

CodeFlow soporta:
- GitHub (Enterprise y Cloud)
- GitLab (Enterprise y Cloud)
- Bitbucket (Cloud)
- Azure DevOps

### Conectar GitHub

1. En CodeFlow, ve a **Settings** → **Connected Services**
2. Click **Connect GitHub**
3. Se abre una ventana de autorización de GitHub
4. Autoriza a CodeFlow a acceder a tus repositorios
5. Selecciona el repositorio donde está tu código
6. Click **Confirm Connection**

### Permisos Necesarios

CodeFlow necesita estos permisos:
- `repo`: Leer contenido del repositorio
- `admin:repo_hook`: Crear webhooks para triggers
- `read:org`: Leer información de organizaciones (si aplica)

**Nota de Seguridad**: CodeFlow nunca modifica tu código directamente. Solo lee y despliega.

## Paso 3: Crear tu Primer Pipeline

### Archivo de Configuración: `codeflow.yml`

Crea un archivo `codeflow.yml` en la raíz de tu repositorio:

```yaml
# codeflow.yml
name: "Build and Deploy"
version: "1.0"

trigger:
  - push:
      branches:
        - main
        - develop
  - pullRequest:
      branches:
        - main

stages:
  build:
    image: "node:18"
    steps:
      - name: "Install Dependencies"
        run: "npm install"
      
      - name: "Run Linter"
        run: "npm run lint"
      
      - name: "Build Application"
        run: "npm run build"
      
      - name: "Create Docker Image"
        run: |
          docker build -t myapp:${{ env.VERSION }} .
          docker push myregistry.azurecr.io/myapp:${{ env.VERSION }}

  test:
    image: "node:18"
    steps:
      - name: "Run Unit Tests"
        run: "npm test"
      
      - name: "Run Integration Tests"
        run: "npm run test:integration"

  deploy:
    stages:
      - name: "Deploy to Staging"
        environment: "staging"
        strategy: "blue-green"
        steps:
          - name: "Pull Latest Image"
            run: "docker pull myregistry.azurecr.io/myapp:${{ env.VERSION }}"
          
          - name: "Update Services"
            run: "docker-compose up -d"
          
          - name: "Run Health Checks"
            run: "curl -f http://localhost:8080/health"
      
      - name: "Deploy to Production"
        environment: "production"
        strategy: "canary"
        approval: true
        steps:
          - name: "Deploy to 10% of Traffic"
            run: "./scripts/deploy-canary.sh 10"
          
          - name: "Monitor for 5 minutes"
            run: "sleep 300"
          
          - name: "Deploy to 100%"
            run: "./scripts/deploy-canary.sh 100"

notifications:
  slack:
    webhook: "${SECRET:slack_webhook}"
    events:
      - on_success
      - on_failure

health_checks:
  enabled: true
  endpoint: "/health"
  interval: 10
  timeout: 5
  retries: 3

rollback_policy:
  enabled: true
  auto_rollback: true
  error_threshold: 5
  time_window: 300
```

### Explicación de Secciones

**trigger**: Cuándo ejecutar el pipeline
```yaml
trigger:
  - push:
      branches: [main, develop]  # Ejecuta en push a main o develop
  - pullRequest:
      branches: [main]            # Ejecuta en PR a main
```

**stages**: Las fases del pipeline (build, test, deploy)
```yaml
stages:
  build:
    image: "node:18"              # Docker image a usar
    steps:                        # Pasos dentro de build
      - name: "Install"
        run: "npm install"
```

**environment**: A dónde desplegar
```yaml
environment: "staging"            # Despliega a Staging
environment: "production"         # Despliega a Producción
```

**approval**: Requiere aprobación manual
```yaml
approval: true                    # Alguien debe aprobarlo
approval: false                   # Se ejecuta automáticamente
```

## Paso 4: Configurar Ambientes

### Crear Ambientes en CodeFlow

1. Ve a **Settings** → **Environments**
2. Click **Add Environment**
3. Configura cada uno:

#### Desarrollo
```
Name: Development
Servers: localhost:8000
Branch: develop
Auto-deploy: Yes (en push)
```

#### Staging
```
Name: Staging
Servers: staging.example.com
Branch: main
Auto-deploy: No (requiere aprobación)
Deploy Strategy: Blue-Green
```

#### Producción
```
Name: Production
Servers: prod1.example.com, prod2.example.com
Branch: main (solo tags)
Auto-deploy: No (requiere aprobación)
Deploy Strategy: Canary (10% → 50% → 100%)
Approval Required: Yes
```

### Variables de Entorno por Ambiente

En CodeFlow, puedes definir variables diferentes para cada ambiente:

**Settings → Environment Variables**

```
Development:
  DB_HOST=localhost
  DB_PORT=5432
  LOG_LEVEL=debug

Staging:
  DB_HOST=staging-db.example.com
  DB_PORT=5432
  LOG_LEVEL=info

Production:
  DB_HOST=prod-db.example.com
  DB_PORT=5432
  LOG_LEVEL=error
```

Tu aplicación lee estas variables:
```javascript
const dbHost = process.env.DB_HOST;
const dbPort = process.env.DB_PORT;
```

## Paso 5: Configurar Secrets

### Crear Secretos

**Settings → Secrets → Add Secret**

Ejemplos de secretos a guardar:
- Database passwords
- API keys
- JWT secrets
- AWS access keys

```
Name: db_password
Value: [tu_password_aqui]

Name: api_key_external
Value: [api_key_aqui]

Name: slack_webhook
Value: https://hooks.slack.com/...
```

### Usar Secretos en Pipeline

En `codeflow.yml`:
```yaml
steps:
  - name: "Connect to Database"
    env:
      DATABASE_URL: "${SECRET:db_password}"
    run: "npm run migrate"

  - name: "Call External API"
    env:
      API_KEY: "${SECRET:api_key_external}"
    run: "npm run sync-data"
```

## Paso 6: Configurar Notificaciones

### Slack Integration

**Settings → Integrations → Slack**

1. Click "Connect to Slack"
2. Autoriza a CodeFlow
3. Selecciona el channel (#deployments, #devops, etc)
4. Click "Connect"

### Email Notifications

**Settings → Notifications**

```
On Build Success: email@example.com
On Build Failure: email@example.com, devops@example.com
On Deployment: devops@example.com
```

### Custom Webhooks

Para integraciones personalizadas:

```yaml
notifications:
  webhook:
    url: "https://your-webhook-endpoint.com/deployments"
    events:
      - on_success
      - on_failure
    headers:
      Authorization: "Bearer ${SECRET:webhook_token}"
```

## Paso 7: Configurar Deploy Strategies

### Blue-Green

En `codeflow.yml`:
```yaml
deploy:
  strategy: "blue-green"
  health_check:
    endpoint: "/health"
    timeout: 30
  switchover_delay: 60  # segundos antes de cambiar tráfico
```

### Canary

```yaml
deploy:
  strategy: "canary"
  stages:
    - percentage: 10
      duration: 300  # 5 minutos
    - percentage: 50
      duration: 300
    - percentage: 100
  error_threshold: 5  # Si 5% de errores, rollback
```

### Rolling

```yaml
deploy:
  strategy: "rolling"
  batch_size: 1         # Actualiza 1 instancia a la vez
  health_check_delay: 30  # Espera 30s entre batches
```

## Paso 8: Tu Primer Deploy

### 1. Push Cambios a tu Repositorio

```bash
git add .
git commit -m "feat: primera feature"
git push origin main
```

### 2. Monitorea el Pipeline

En CodeFlow:
1. Ve a **Dashboard**
2. Verás tu pipeline ejecutándose
3. Haz click para ver logs detallados de cada paso

### 3. Aprueba Despliegue (si requiere aprobación)

Si configuraste `approval: true`:
1. Ve a **Deployments**
2. Verás un despliegue pendiente
3. Click **Approve** para proceder

### 4. Verifica el Despliegue

```bash
# SSH a tu servidor
ssh user@staging.example.com

# Verifica que la app está corriendo
curl http://localhost:8080/health
```

## Solución de Problemas Comunes

### Pipeline se detiene en Build

**Problema**: `npm install` o compilación falla

**Solución**:
1. Revisa los logs en CodeFlow
2. Ejecuta localmente: `npm install`
3. Verifica que todas las dependencias están en `package.json`

### Health Check falla post-deploy

**Problema**: La app se despliega pero health check no responde

**Solución**:
1. Verifica que el endpoint `/health` existe
2. Aumenta el `timeout` en `codeflow.yml`
3. SSH al servidor y test manual: `curl http://localhost:8080/health`

### Rollback automático ocurre

**Problema**: La aplicación se despliega pero CodeFlow hace rollback

**Solución**:
1. Revisa los logs post-deploy
2. Aumenta `error_threshold` en `rollback_policy`
3. Verifica que el servidor tiene suficientes recursos

## Checklist de Configuración Inicial

- [ ] Cuenta creada en CodeFlow
- [ ] Repositorio conectado (GitHub/GitLab/Bitbucket)
- [ ] Archivo `codeflow.yml` creado en raíz del repo
- [ ] Ambientes configurados (Dev, Staging, Prod)
- [ ] Secretos guardados (DB password, API keys)
- [ ] Notificaciones configuradas (Slack, Email)
- [ ] Deploy strategy elegida (Blue-Green, Canary, Rolling)
- [ ] Primer deploy ejecutado exitosamente
- [ ] Health checks validados

---

**Documentación creada**: 2026-07-26  
**Versión**: 1.0
