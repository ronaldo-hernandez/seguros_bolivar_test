# GUÍA: Compilación y Ejecución con Docker

## 📦 Archivos Creados

- **Dockerfile** - Multi-stage build optimizado
- **.dockerignore** - Exclusiones para imagen ligera
- **docker-compose.yml** - Orquestación local

---

## 🏗️ Pre-requisitos

- Docker 20.10+
- Docker Compose 2.0+
- Archivo `.env` con `GEMINI_API_KEY` configurada

```bash
# Crear .env
cat > .env << EOF
GEMINI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
COMPANNIES_LIST=Acme Corp|Tech Solutions|Global Services
EOF
```

---

## ✅ Opción 1: Ejecutar con Docker (Producción)

### 1.1 Compilar imagen

```bash
# Construir imagen (primera vez)
docker build -t bpomanager-api:latest .

# Con tag de versión
docker build -t bpomanager-api:1.0.0 .

# Con buildkit para mejor caché (más rápido)
DOCKER_BUILDKIT=1 docker build -t bpomanager-api:latest .
```

### 1.2 Ejecutar contenedor

```bash
# Run simple
docker run -p 8000:8000 \
  -e GEMINI_API_KEY="sk-xxxxxx" \
  -e COMPANNIES_LIST="Acme Corp|Tech Solutions" \
  bpomanager-api:latest

# Run con archivo .env
docker run -p 8000:8000 \
  --env-file .env \
  bpomanager-api:latest

# Run con volumen (para logs)
docker run -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/logs:/app \
  bpomanager-api:latest

# Run con nombre
docker run -p 8000:8000 \
  --name bpo-api \
  --env-file .env \
  bpomanager-api:latest

# Run en background
docker run -d -p 8000:8000 \
  --name bpo-api \
  --env-file .env \
  bpomanager-api:latest
```

### 1.3 Verificar contenedor

```bash
# Ver logs
docker logs bpo-api
docker logs -f bpo-api  # follow

# Ver procesos
docker ps
docker ps -a

# Ejecutar comando en contenedor
docker exec bpo-api curl http://localhost:8000/

# Acceder a shell
docker exec -it bpo-api /bin/bash

# Health check
docker inspect bpo-api | grep -A 10 "Health"
```

### 1.4 Detener y limpiar

```bash
# Detener contenedor
docker stop bpo-api

# Eliminar contenedor
docker rm bpo-api

# Eliminar imagen
docker rmi bpomanager-api:latest

# Limpiar todo (imágenes, contenedores, volúmenes sin usar)
docker system prune -a
```

---

## 🚀 Opción 2: Ejecutar con Docker Compose (Recomendado para Desarrollo)

### 2.1 Iniciar servicios

```bash
# Levantar servicio en background
docker-compose up -d

# Levantar con rebuild de imagen
docker-compose up -d --build

# Levantar con salida en consola
docker-compose up

# Levantar específico servicio
docker-compose up -d api
```

### 2.2 Verificar servicios

```bash
# Ver estado
docker-compose ps

# Ver logs
docker-compose logs
docker-compose logs api
docker-compose logs -f api  # follow

# Ejecutar comando
docker-compose exec api curl http://localhost:8000/
docker-compose exec api bash

# Ver estadísticas
docker-compose stats
```

### 2.3 Detener y limpiar

```bash
# Pausar servicios
docker-compose pause

# Reanudar servicios
docker-compose unpause

# Detener servicios
docker-compose stop

# Eleiminar contenedores (mantiene volúmenes)
docker-compose down

# Eliminar todo (contenedores + volúmenes)
docker-compose down -v

# Reconstruir imagen
docker-compose build --no-cache
```

---

## 📊 Monitoreo y Debugging

### Ver información de imagen

```bash
# Tamaño de imagen
docker images | grep bpomanager

# Historial de capas
docker history bpomanager-api:latest

# Inspeccionar imagen
docker inspect bpomanager-api:latest
```

### Health Check

```bash
# Verificar health status
docker inspect bpo-api | grep -A 5 "Health"

# Valores esperados:
# "Status": "healthy"
# "FailingStreak": 0
```

### Logs

```bash
# Ver últimas 100 líneas
docker logs --tail 100 bpo-api

# Ver por timestamp
docker logs --since 2026-03-22T15:00:00 bpo-api

# Filtrar por palabra clave
docker logs bpo-api 2>&1 | grep ERROR

# Guardar logs a archivo
docker logs bpo-api > logs.txt 2>&1
```

---

## 🔧 Troubleshooting

### Problema: Puerto 8000 ya en uso

```bash
# Solución 1: Usar puerto diferente
docker run -p 8001:8000 \
  --env-file .env \
  bpomanager-api:latest

# Solución 2: Ver qué está usando puerto 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Solución 3: Matar proceso (cuidado)
kill -9 <PID>
```

### Problema: GEMINI_API_KEY no válida

```bash
# Verificar variable en contenedor
docker exec bpo-api env | grep GEMINI

# Verificar en logs
docker logs bpo-api | grep -i "gemini\|api key"
```

### Problema: Contenedor se detiene inmediatamente

```bash
# Revisar logs
docker logs bpo-api

# Revisar salida completa
docker run --env-file .env bpomanager-api:latest

# Entrar a modo DEBUG
docker run -it --env-file .env \
  --entrypoint /bin/bash \
  bpomanager-api:latest
```

### Problema: Acceso a archivos generados

```bash
# Los archivos crm_register.txt y logger.txt están dentro del contenedor
# Copiar desde contenedor a host
docker cp bpo-api:/app/crm_register.txt ./
docker cp bpo-api:/app/logger.txt ./

# O usar volumen (preferido)
docker run -v $(pwd)/data:/app \
  --env-file .env \
  bpomanager-api:latest
```

---

## 📈 Performance y Optimizaciones

### Ejecutar con múltiples workers

```bash
# Modificar CMD en docker-compose.yml o en run:
docker run -p 8000:8000 \
  --env-file .env \
  bpomanager-api:latest \
  python -m uvicorn main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers 4  # paralelo
```

### Limitar recursos

```bash
# Limitar CPU (0.5 core)
docker run -p 8000:8000 \
  --cpus="0.5" \
  --env-file .env \
  bpomanager-api:latest

# Limitar memoria (512 MB)
docker run -p 8000:8000 \
  --memory="512m" \
  --env-file .env \
  bpomanager-api:latest

# Ambos límites
docker run -p 8000:8000 \
  --cpus="0.5" \
  --memory="512m" \
  --memory-swap="512m" \
  --env-file .env \
  bpomanager-api:latest
```

---

## 🌐 Acceso a la Aplicación

Una vez ejecutando, acceder a:

- **API Root:** http://localhost:8000/
- **API Docs (Swagger):** http://localhost:8000/docs
- **API Redoc:** http://localhost:8000/redoc
- **Health Check:** `curl http://localhost:8000/`

### Prueba rápida

```bash
# Desde host
curl -X GET http://localhost:8000/

# Desde dentro de otro contenedor
docker run --rm --network bpomanager-network \
  curlimages/curl \
  curl http://api:8000/
```

---

## 📦 Push a Registro (ECR, Docker Hub)

### Opción 1: Docker Hub

```bash
# Login
docker login

# Tag imagen
docker tag bpomanager-api:latest username/bpomanager-api:latest

# Push
docker push username/bpomanager-api:latest

# Pull desde registr
docker pull username/bpomanager-api:latest
```

### Opción 2: AWS ECR

```bash
# Login a ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin 123456789.dkr.ecr.us-east-1.amazonaws.com

# Tag
docker tag bpomanager-api:latest \
  123456789.dkr.ecr.us-east-1.amazonaws.com/bpomanager:latest

# Push
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/bpomanager:latest
```

---

## 📝 Guía Rápida

**Desarrollo local:**
```bash
docker-compose up -d
# Acceder: http://localhost:8000/docs
```

**Testing:**
```bash
docker build -t bpomanager:test .
docker run --env-file .env bpomanager:test
```

**Producción:**
```bash
docker build -t bpomanager:1.0.0 .
docker tag bpomanager:1.0.0 registry/bpomanager:latest
docker push registry/bpomanager:latest
```

---

**Última actualización:** 22 de marzo de 2026
