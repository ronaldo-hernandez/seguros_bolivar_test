# BPO Manager API

API REST de automatización de procesamiento de solicitudes de clientes usando inteligencia artificial (Google Gemini). El sistema clasifica y gestiona incidencias mediante análisis inteligente, integración CRM y logging persistente.

**Stack Tecnológico:** FastAPI • Google Generative AI • Python 3.x

---

## 📋 Tabla de Contenidos

1. [Descripción General](#descripción-general)
2. [Estructura del Proyecto](#estructura-del-proyecto)
3. [Instalación](#instalación)
4. [Variables de Entorno](#variables-de-entorno)
5. [Cómo Hacer Requests](#cómo-hacer-requests)
6. [Respuestas y Códigos de Error](#respuestas-y-códigos-de-error)
7. [Arquitectura](#arquitectura)
8. [Escenarios de Pruebas](#escenarios-de-pruebas)
9. [Deployment en Cloud](#deployment-en-cloud)

---

## 🎯 Descripción General

**BPO Manager API** automatiza el ciclo de vida de solicitudes de clientes mediante:

- ✅ **Validación estructurada** de solicitudes entrada
- 🤖 **Análisis inteligente** con Gemini LLM para clasificación automática
- 📊 **Integración CRM** para gestión de incidencias externas
- 📝 **Logging exhaustivo** con auditoría completa
- 🔀 **Orquestación modular** con patrón Chain of Responsibility

**Flujo de procesamiento:**
```
Solicitud del Cliente → Validación → Análisis LLM → 
Decisión (CRM/Cierre/Info) → Respuesta Formateada → Cliente
```

---

## 🗂️ Estructura del Proyecto

```
src/
├── main.py                          # Punto de entrada FastAPI + eventos de startup
├── requirements.txt                 # Dependencias Python
├── .env                            # Variables de entorno (no versionado)
├── crm_register.txt                # Registro de incidencias (generado)
├── logger.txt                      # Log de auditoría (generado)
│
├── common/
│   └── orchestrator_class.py       # Orquestador con Chain of Responsibility
│
├── handlers/
│   ├── __init__.py
│   └── exceptions.py               # Gestión centralizada de excepciones
│
├── models/
│   └── request_schema.py           # Validación de schemas con Pydantic
│
├── providers/
│   └── gemini_llm/
│       ├── api.py                  # Integración Google Generative AI
│       └── utils/
│           └── functions.py        # Definición de tool calling (analize_request)
│
├── routes/
│   ├── __init__.py
│   └── api.py                      # Definición de endpoints
│
├── services/
│   ├── bpo_manager.py              # Orquestador de alto nivel
│   ├── crm/
│   │   └── crm_service.py          # Servicio de registro CRM
│   ├── formatter/
│   │   └── response.py             # Formateo de respuesta final
│   ├── logger/
│   │   └── logger_service.py       # Servicio de logging
│   └── reader_agent/
│       └── reader_service.py       # Análisis con LLM
│
└── utils/
    ├── logger.py                   # Logger singleton
    └── variables.py                # Configuración centralizada
```

---

## 🚀 Instalación

### Requisitos
- Python 3.8+
- pip o conda
- Clave API de Google Generative AI

### Pasos

1. **Clonar y navegar al proyecto**
```bash
cd /Users/ronaldohernandez/Downloads/src
```

2. **Crear virtual environment (opcional pero recomendado)**
```bash
python -m venv venv
source venv/bin/activate  # En macOS/Linux
# o
venv\Scripts\activate     # En Windows
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Configurar variables de entorno** (ver sección siguiente)

5. **Ejecutar servidor**
```bash
# Desarrollo con auto-reload
python -m uvicorn main:app --reload

# Producción
python -m uvicorn main:app --host 0.0.0.0 --port 8000

# Con workers
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

El servidor estará disponible en: `http://localhost:8000`

---

## 🔐 Variables de Entorno

Las variables se cargan desde un archivo `.env` en la raíz del proyecto.

### Archivo `.env` recomendado

```env
# ============================================
# GOOGLE GENERATIVE AI (REQUERIDO)
# ============================================
GEMINI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# ============================================
# CONFIGURACIÓN DE EMPRESAS
# ============================================
# Lista de empresas válidas separadas por "|"
# Se usa para validar el campo 'company' en las solicitudes
COMPANNIES_LIST=Acme Corp|Tech Solutions|Global Services|Enterprise Plus
```

### Obtener `GEMINI_API_KEY`

1. Ir a [Google AI Studio](https://aistudio.google.com)
2. Hacer clic en "Create a new API key" → "Create API key in new project"
3. Copiar la clave y pegarla en `.env`
4. Asegurar que `.env` esté en `.gitignore` para no versionarlo

### Validaciones de Entorno

El sistema valida:
- ✅ `GEMINI_API_KEY` no está vacía
- ✅ `COMPANNIES_LIST` tiene al menos una empresa válida
- ⚠️ Si falta `GEMINI_API_KEY`: ImportError al iniciar reader_agent
- ⚠️ Si falta `COMPANNIES_LIST`: Las validaciones de empresa fallarán

---

## 📡 Cómo Hacer Requests

### Endpoint: POST /solicitud

**URL:** `http://localhost:8000/solicitud`

**Headers recomendados:**
```http
Content-Type: application/json
```

### Schema de Entrada

```json
{
  "id": "REQ-001",
  "company": "Acme Corp",
  "description": "Mi producto llegó con fallas y necesito gestión de garantía"
}
```

### Campos Requeridos

| Campo | Tipo | Descripción | Restricciones |
|-------|------|-------------|---------------|
| `id` | string | Identificador de solicitud | Formato: `LETRAS-NÚMEROS` (ej: `REQ-001`, `INC-123`) |
| `company` | string | Nombre de la empresa cliente | Debe estar en `COMPANNIES_LIST` |
| `description` | string | Descripción del problema | No puede estar vacía, máx 2000 caracteres recomendados |

### Ejemplos de Requests

#### cURL
```bash
curl -X POST http://localhost:8000/solicitud \
  -H "Content-Type: application/json" \
  -d '{
    "id": "REQ-001",
    "company": "Acme Corp",
    "description": "Producto llegó defectuoso, necesito cambio o reembolso"
  }'
```

#### Python (requests)
```python
import requests
import json

url = "http://localhost:8000/solicitud"
payload = {
    "id": "REQ-002",
    "company": "Tech Solutions",
    "description": "No puedo acceder a mi cuenta desde ayer"
}

response = requests.post(url, json=payload)
print(json.dumps(response.json(), indent=2))
```

#### JavaScript (fetch)
```javascript
const payload = {
  id: "INC-456",
  company: "Global Services",
  description: "El servicio está lento y afecta nuestras operaciones"
};

fetch('http://localhost:8000/solicitud', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(payload)
})
  .then(response => response.json())
  .then(data => console.log(data));
```

#### Postman
1. Crear nueva request: **POST**
2. URL: `http://localhost:8000/solicitud`
3. Body (raw JSON):
```json
{
  "id": "REQ-001",
  "company": "Acme Corp",
  "description": "Necesito soporte técnico urgente"
}
```
4. Hacer clic en "Send"

---

## 📬 Respuestas y Códigos de Error

### ✅ Respuesta Exitosa (200 OK)

```json
{
  "company": "Acme Corp",
  "request_id": "REQ-001",
  "date_request": "2026-03-22T15:30:45.123456",
  "request_type": "Incidente Técnico",
  "request_priority": "Alta",
  "request_id_type_client": "CC",
  "request_id_client": "1234567890",
  "request_id_external_platform": "550e8400-e29b-41d4-a716-446655440000",
  "next_step": "GESTION_EXTERNA",
  "justification": "El cliente reporta un problema técnico crítico que requiere intervención externa",
  "status": "pending"
}
```

#### Campos de Respuesta

| Campo | Descripción |
|-------|-------------|
| `company` | Empresa del cliente (echo del request) |
| `request_id` | ID de solicitud original |
| `date_request` | Timestamp ISO de procesamiento |
| `request_type` | Categoría clasificada por LLM (Técnico, Facturación, etc) |
| `request_priority` | Prioridad: `Alta`, `Media`, `Baja` |
| `request_id_type_client` | Tipo de ID: `CC` (Cédula), `NIT`, `Pasaporte`, etc |
| `request_id_client` | Número de documento del cliente |
| `request_id_external_platform` | UUID generado para tracking en CRM |
| `next_step` | Decisión: `GESTION_EXTERNA`, `RESPUESTA_DIRECTA`, `CIERRE_POR_INFORMACION_INSUFICIENTE` |
| `justification` | Explicación de la decisión tomada |
| `status` | Estado: `pending` (en CRM), `processed` (respuesta directa), `closed` (sin info) |

### ❌ Errores de Validación (422 Unprocessable Entity)

**Falta el campo `company`:**
```json
{
  "errors": [
    "Variable company faltante en el request"
  ]
}
```

**ID con formato inválido:**
```json
{
  "errors": [
    "Error: valor inválido para id. Esperado formato: LETRAS-NÚMEROS (ej: REQ-001)"
  ]
}
```

**Empresa no válida:**
```json
{
  "errors": [
    "Company debe estar en lista válida: Acme Corp, Tech Solutions, Global Services, Enterprise Plus"
  ]
}
```

**Solicitud vacía o incompleta:**
```json
{
  "errors": [
    "Variable id faltante en el request",
    "Variable company faltante en el request",
    "Error en description: no puede estar vacío"
  ]
}
```

**Campo extra no permitido:**
```json
{
  "errors": [
    "Campo adicional 'extra_field' no permitido en el request"
  ]
}
```

### ❌ Error Interno del Servidor (500 Internal Server Error)

Ocurre por problemas no controlados en:
- Conexión a Google Generative API
- Error del LLM al procesar
- Fallo en escritura de archivos (crm_register.txt, logger.txt)

```json
{
  "error": "Internal server error"
}
```

**Acción:** Revisar `logger.txt` para detalles del error stack trace.

### ❌ Error de Validación General (403 Forbidden)

Indicador de problem a en la lógica de procesamiento:

```json
{
  "error": "Problema procesando la solicitud"
}
```

---

## 🏗️ Arquitectura

### 1. Visión de Alto Nivel

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENTE EXTERNO                          │
│                      (Aplicación Mobile/Web)                     │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           │ HTTP POST /solicitud
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│                      CAPA DE PRESENTACIÓN                         │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  FastAPI Application + Event Management                   │  │
│  │  - Validación de entrada (Pydantic)                       │  │
│  │  - Manejo de excepciones centralizado                     │  │
│  │  - CORS y seguridad                                       │  │
│  └───────────────────────────────────────────────────────────┘  │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           │ RequestProcessSchema
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│                    CAPA DE ORQUESTACIÓN                           │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │       BPO Manager (Orquestador de Alto Nivel)             │  │
│  │  - Construye la cadena de servicios                       │  │
│  │  - Coordina ejecución secuencial                          │  │
│  │  - Maneja data_transfer entre servicios                   │  │
│  └───────────────┬───────────────────────────────────────────┘  │
│        ┌────────┴───────────┬─────────────────┐                  │
│        │ charge_chain()     │ execute graph   │                  │
│        ↓                    ↓                 ↓                   │
│     ┌────────────────┐  ┌──────────────┐  ┌─────────────────┐   │
│     │ Reader Agent   │  │ CRM Service  │  │ Response        │   │
│     │ (Conditional)  │  │ (Conditional)│  │ Service         │   │
│     │ Ejecuta siempre│  │ Solo si      │  │ (Ejecuta siempre│   │
│     │                │  │ GESTION_EXT  │  │ al final)       │   │
│     └────────────────┘  └──────────────┘  └─────────────────┘   │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│                      CAPA DE SERVICIOS                            │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ Reader Agent Service                                       │ │
│  │ └─ Inicializa chat con Gemini                             │ │
│  │ └─ Envía descripción del cliente                          │ │
│  │ └─ Extrae análisis estructurado (tool calling)            │ │
│  │ └─ Retorna: { response: { function_result: {...} } }     │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ CRM Service (Condicional)                                  │ │
│  │ └─ Verifica: next_steps == "GESTION_EXTERNA"              │ │
│  │ └─ Genera UUID único para tracking                         │ │
│  │ └─ Escribe registro en crm_register.txt (CSV)             │ │
│  │ └─ Retorna: { ..., crm_id, crm_result: "pending" }        │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ Response Formatter Service                                │ │
│  │ └─ Agrega timestamp ISO                                   │ │
│  │ └─ Determina status final                                 │ │
│  │ └─ Estructura JSON para cliente                           │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ Logger Service (Transversal)                              │ │
│  │ └─ Registra cada etapa en logger.txt (CSV)                │ │
│  │ └─ Auditoria completa: timestamp, nivel, mensaje          │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│                    CAPA DE PROVEEDORES                            │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  Google Generative AI (Gemini LLM)                        │  │
│  │  - Chat session con contexto persistente                  │  │
│  │  - Tool calling: analize_request()                        │  │
│  │  - Extrae: contexto, requisito, tipo, prioridad, etc      │  │
│  │  - Toma decisión: GESTION_EXTERNA | RESPUESTA_DIRECTA     │  │
│  │    | CIERRE_POR_INFORMACION_INSUFICIENTE                  │  │
│  └───────────────────────────────────────────────────────────┘  │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│                    CAPA DE PERSISTENCIA                           │
│  ┌────────────────────┐          ┌──────────────────────┐       │
│  │ crm_register.txt   │          │    logger.txt        │       │
│  │ ─────────────────  │          │ ────────────────────│       │
│  │ CSV con registos   │          │ CSV con auditoría    │       │
│  │ para CRM externo   │          │ Timestamp, nivel,    │       │
│  │                    │          │ mensaje              │       │
│  └────────────────────┘          └──────────────────────┘       │
└─────────────────────────────────────────────────────────────────┘
```

### 2. Componentes y Responsabilidades

#### **A. FastAPI Application (main.py)**

| Responsabilidad | Detalles |
|-----------------|----------|
| **Punto de entrada** | Crea instancia FastAPI, registra middleware |
| **Startup events** | Inicializa CRM y Logger al levantar servidor |
| **Exception handling** | Maneja validaciones y errores globales |
| **Routing** | Expone endpoints públicos |
| **ASGI** | Integra con uvicorn para servir HTTP |

**Desacoplamiento:** ✅ **Acoplado** - Depende de handlers, routes, models
- Debería tener inyección de dependencias para reducir coupling

#### **B. BPO Manager (services/bpo_manager.py)**

| Responsabilidad | Detalles |
|-----------------|----------|
| **Orquestación de alto nivel** | Coordina flujo general |
| **Composición de servicios** | Instancia reader_agent, crm_service, formatter |
| **Gestión de data_transfer** | Objeto que viaja entre servicios |
| **Control de flujo** | Llama al orchestrator.execute() |

**Desacoplamiento:** ❌ **Acoplado Fuerte**
- Conoce todas las dependencias concretas
- No usa interfaces/abstract classes
- Sin inyección de dependencias

#### **C. Main Orchestrator (common/orchestrator_class.py)**

| Responsabilidad | Detalles |
|-----------------|----------|
| **Chain of Responsibility** | Implementa patrón de cadena |
| **Reduce pattern** | Usa functools.reduce() para encadenar |
| **Conditional execution** | Verifica condition() de cada servicio |
| **Data transformation** | Pasa data_transfer entre servicios |

**Desacoplamiento:** ✅ **Desacoplado**
- Es agnóstico del tipo de servicios
- Solo requiere interfaz: condition() y execute()
- Reutilizable para otras cadenas

**Código:**
```python
def apply(self, data_transfer, instance):
    if instance.condition(data_transfer):
        return instance.execute(data_transfer)
    return data_transfer
```

#### **D. Reader Agent (services/reader_agent/reader_service.py)**

| Responsabilidad | Detalles |
|-----------------|----------|
| **Análisis con LLM** | Inicializa chat con Gemini |
| **Extracción de datos** | Parsea respuesta de tool calling |
| **Clasificación** | Obtiene tipo de incidente, prioridad, etc |
| **Decisión de ruta** | Determina next_steps |

**Desacoplamiento:** ❌ **Acoplado Fuerte a Gemini**
- Importa gemini_model directamente
- Sin adaptador o interfaz de LLM
- Cambiar a otro LLM requiere refactor

**Mejora propuesta:**
```python
class ILLMProvider(ABC):
    @abstractmethod
    def analyze(self, description: str) -> dict: pass

class GeminiLLMProvider(ILLMProvider): pass
class OpenAILLMProvider(ILLMProvider): pass
```

#### **E. CRM Service (services/crm/crm_service.py)**

| Responsabilidad | Detalles |
|-----------------|----------|
| **Registro persistente** | Escribe en crm_register.txt |
| **Generación de IDs** | UUID para tracking externo |
| **Condición selectiva** | Solo ejecuta si GESTION_EXTERNA |
| **Formato CSV** | Estructura datos para sistemas externos |

**Desacoplamiento:** ✅ **Desacoplado**
- No conoce Reader Agent
- No depende de Gemini
- Archivo CSV es independiente

**Mejora potencial:** Usar adaptador para soportar BD en lugar de CSV

#### **F. Response Formatter (services/formatter/response.py)**

| Responsabilidad | Detalles |
|-----------------|----------|
| **Formatting** | Estructura respuesta JSON |
| **Status determination** | Asigna estado basado en decisión |
| **Timestamp** | Añade fecha ISO |
| **API contract** | Garantiza schema de salida |

**Desacoplamiento:** ✅ **Desacoplado**
- Transforma, no orquesta
- No llama otros servicios
- Reutilizable

#### **G. Logger Service (services/logger/logger_service.py)**

| Responsabilidad | Detalles |
|-----------------|----------|
| **Auditoría** | Registra eventos en CSV |
| **Persistencia** | Escritura en logger.txt |
| **Niveles** | INFO, ERROR, WARNING, DEBUG |

**Desacoplamiento:** ✅ **Totalmente Desacoplado**
- Patrón Singleton
- No depende de nada
- Usado por logs transversales

#### **H. Google Generative AI Provider (providers/gemini_llm/api.py)**

| Responsabilidad | Detalles |
|-----------------|----------|
| **Integración externa** | Conecta con API de Google |
| **Session management** | Gestiona chat sessions |
| **Tool calling** | Ejecuta analize_request() |
| **Response parsing** | Extrae datos de function results |

**Desacoplamiento:** ✅ **Desacoplado de lógica**
- Pero Reader Agent tiene acoplamiento fuerte

---

### 3. Matriz de Desacoplamiento

| Componente | Acoplamiento | Recomendación |
|-----------|-------------|--------------|
| FastAPI App | Alto | Usar service locator o DI container |
| BPO Manager | Alto | Inyectar servicios como interfaces |
| Orchestrator | Bajo ✅ | Mantener así |
| Reader Agent | Alto | Crear adapter para ILLMProvider |
| CRM Service | Bajo ✅ | Mantener, considerar BD en futuro |
| Response Formatter | Bajo ✅ | Mantener así |
| Logger Service | Bajo ✅ | Mantener así |
| Gemini Provider | Bajo ✅ | Mantener así |

---

### 4. Flujo de Ejecución Detallado

```python
# 1. Cliente → FastAPI
POST /solicitud
{
  "id": "REQ-001",
  "company": "Acme Corp",
  "description": "Producto defectuoso"
}

# 2. Pydantic Validation
RequestProcessSchema(id="REQ-001", company="Acme Corp", description="...")
✓ Validado


# 3. BPO Manager
manager = bpo_manager()
manager.bpo_process(payload)
  ├─ Crea orchestrator
  ├─ orchestrator.charge_chain(reader_agent())
  ├─ orchestrator.charge_chain(crm_service())
  ├─ orchestrator.charge_chain(response_service())
  └─ orchestrator.execute(data_transfer)


# 4. Reduce Execution
reduce(apply, services, data_transfer):
  
  # Iteración 1: Reader Agent
  ├─ reader_agent.condition(dt) → True
  ├─ reader_agent.execute(dt)
  │  ├─ gemini_model.start_new_chat()
  │  ├─ send: "Analiza esta solicitud..."
  │  ├─ Gemini calls: analize_request()
  │  ├─ extract: { context, requirement, incidence_type, priority, ... }
  │  └─ return: { response: { function_result: {...} } }
  │
  # Iteración 2: CRM Service
  ├─ crm_service.condition(dt) 
  │  └─ Check: dt.response.function_result.next_steps == "GESTION_EXTERNA"
  ├─ if True:
  │  ├─ uuid = generate UUID
  │  ├─ payload = extract fields from function_result
  │  ├─ write to crm_register.txt (CSV)
  │  └─ return: { ..., crm_id: uuid, crm_result: "pending" }
  ├─ if False:
  │  └─ return: dt (sin cambios, pasa al siguiente)
  │
  # Iteración 3: Response Formatter
  └─ response_service.condition(dt) → True
     ├─ response_service.execute(dt)
     ├─ format output:
     │  ├─ company, request_id, date_request
     │  ├─ request_type, request_priority
     │  ├─ next_step, justification
     │  ├─ status = determine_status(dt)
     │  └─ request_id_external_platform = crm_id (if exists)
     └─ return: formatted response


# 5. Logger (Transversal)
logger.log(f"Solicitud {id} procesada: status={status}", level="INFO")


# 6. Response to Client
{
  "company": "Acme Corp",
  "request_id": "REQ-001",
  ...
  "status": "pending"
}
```

---

## 📈 Escalabilidad: Crecimiento y Arquitectura

### Desafíos Actuales de Escalabilidad

**Con enfoque actual (archivo CSV):**

1. ❌ **No soporta concurrencia real**: Múltiples requests simultáneos pueden corromper CSV
2. ❌ **Sin archiving**: logs.txt crece indefinidamente
3. ❌ **Sin índices**: Buscar un registro es O(n)
4. ❌ **Escalabilidad vertical**: Un servidor no es suficiente para miles de clientes
5. ❌ **Sin replicación**: Pérdida de dato si cae el servidor

### Cómo la Arquitectura Actual Soporta Crecimiento (hasta cierto punto)

| Aspecto | Como se Escala | Límite |
|--------|----------------|--------|
| **Nuevos clientes** | COMPANNIES_LIST crece | Validación O(1), sin problema |
| **Nuevas categorías de incidentes** | LLM ajusta automáticamente | Gemini maneja contexto ilimitado |
| **Nuevos tipos de decisiones** | Gemini tool calling se adapta | Flexible |
| **Múltiples requests** | Uvicorn workers (`--workers N`) | Múltiples procesos, algunos datos compartidos |
| **Auditoría** | Archivo logger.txt crece | Sin rotación → evento de disco lleno |
| **CRM registros** | Archivo crm_register.txt crece | Sin índices, búsqueda lineal |

### Propuesta para Escalabilidad Horizontal

#### Arquitectura Mejorada: Multi-Instancia + Datos Centralizados

```
┌─────────────────────────────────────────────────────────────────────┐
│                         CLIENTE (LB)                                 │
└────────────┬────────────────────────┬────────────────┬──────────────┘
             │                        │                │
    ┌────────┴─────────┐    ┌────────┴─────────┐    ┌─┴──────────┐
    │  API Instance 1  │    │  API Instance 2  │    │ API Inst 3 │
    │  (Reader Agent)  │    │ (Reader Agent)   │    │(Reader Ag) │
    │  + CRM Service   │    │ + CRM Service    │    │+CRM Servic │
    │  + Formatter     │    │ + Formatter      │    │+ Formatter │
    └────────┬─────────┘    └────────┬─────────┘    └─┴──────────┘
             │                       │                │
             └───────────────────────┼────────────────┘
                                     │
                    ┌────────────────┼────────────────┐
                    │                │                │
             ┌──────┴──────┐  ┌──────┴──────┐  ┌─────┴──────┐
             │ PostgreSQL  │  │    Redis    │  │   S3/GCS   │
             │   (OLTP)    │  │   (Cache)   │  │(Audit Logs)│
             │             │  │             │  │            │
             │ CRM Records │  │ Session     │  │ logger.txt │
             │ Audit Trail │  │ Gemini chat │  │ archivos   │
             └─────────────┘  └─────────────┘  └────────────┘
```

#### Cambios Propuestos

1. **Reemplazar CSV por PostgreSQL**
   ```python
   # Antes
   with open("crm_register.txt", "a") as f:
       f.write(payload_csv)
   
   # Después
   db.session.add(CRMRecord(
       request_id_crm=uuid,
       company=company,
       ...
   ))
   db.session.commit()
   ```

2. **Usar Redis para sesiones de chat**
   ```python
   # Mantener chat_session en Redis en lugar de memoria
   chat_session = redis.get(f"chat:{user_id}")
   if not chat_session:
       chat_session = gemini_model.start_new_chat()
       redis.set(f"chat:{user_id}", chat_session, ex=3600)
   ```

3. **Pushear logs a cloud (GCS, S3, CloudLogging)**
   ```python
   # Antes
   with open("logger.txt", "a") as f:
       f.write(log_line)
   
   # Después
   cloud_logging.log_text(message, level=level)
   # Rotación automática, búsqueda con Stackdriver
   ```

4. **Load Balancer (Nginx, AWS ALB)**
   ```nginx
   upstream api {
       server api1:8000 weight=1;
       server api2:8000 weight=1;
       server api3:8000 weight=1;
   }
   
   server {
       listen 80;
       location /solicitud {
           proxy_pass http://api;
       }
   }
   ```

5. **Message Queue para procesamiento asincrónico (Celery + RabbitMQ)**
   ```python
   # Procesar LLM de forma async
   @app.post("/solicitud")
   async def request_process(payload):
       task = analyze_with_gemini.delay(payload)
       return {"task_id": task.id, "status": "processing"}
   
   @app.get("/solicitud/{task_id}")
   async def get_result(task_id):
       return {"result": celery_app.AsyncResult(task_id).result}
   ```

#### Beneficios de Esta Arquitectura

| Métrica | Antes | Después |
|--------|-------|---------|
| **Concurrencia** | ~50 req/s (1 servidor) | 1000+ req/s (3 servidores) |
| **Disponibilidad** | 99.9% | 99.99% (redundancia) |
| **Durabilidad** | Pérdida de datos en crash | Transactional, ACID |
| **Búsqueda** | O(n) | O(1) con índices |
| **Escalabilidad** | Vertical (más CPU) | Horizontal (más servidores) |
| **Rotación de logs** | Manual | Automática |

---

## ☁️ Deployment en Cloud

### Propuesta de Arquitectura Cloud (AWS)

```
┌───────────────────────────────────────────────────────────────────┐
│                          INTERNET                                  │
└───────────────────────┬─────────────────────────────────────────┘
                        │ HTTPS
                        ↓
        ┌───────────────────────────────────┐
        │       Route53 (DNS)                │
        │   bpomanager.example.com           │
        └───────────────┬─────────────────────┘
                        │
                        ↓
    ┌───────────────────────────────────────────┐
    │    CloudFront (CDN/Cache)                 │
    │    - Cache respuestas                     │
    │    - DDoS protection                      │
    └───────────────┬───────────────────────────┘
                    │
                    ↓
    ┌──────────────────────────────────────────────┐
    │  Application Load Balancer (Public)          │
    │  - Distribuye tráfico                        │
    │  - SSL/TLS termination                       │
    │  - Health checks                             │
    └──────────────┬───────────────────────────────┘
                   │
       ┌───────────┼───────────┐
       │           │           │
       ↓           ↓           ↓
    ┌──────┐   ┌──────┐   ┌──────┐
    │ ECS  │   │ ECS  │   │ ECS  │
    │Pod 1 │   │Pod 2 │   │Pod 3 │
    └──┬───┘   └──┬───┘   └──┬───┘
       │          │          │
       └──────────┼──────────┘
                  │
          ┌───────┴─────────┐
          │                 │
          ↓                 ↓
    ┌───────────────┐  ┌─────────────────┐
    │  RDS Aurora   │  │  ElastiCache    │
    │  PostgreSQL   │  │  (Redis)        │
    │  - CRM data   │  │  - Sessions     │
    │  - Multi-AZ   │  │  - Cache        │
    │  - Backups    │  │  - Replication  │
    └────┬──────────┘  └──────────────────┘
         │
         ├──────────────────────────┐
         │                          │
         ↓                          ↓
    ┌────────────────┐      ┌──────────────┐
    │ S3 Logs        │      │  Secrets     │
    │ - audit logs   │      │  Manager     │
    │ - logging      │      │ (API Keys)   │
    │ - lifecycle    │      │              │
    └────────────────┘      └──────────────┘
         │
         ↓
    ┌────────────────────────────┐
    │ CloudWatch Logs            │
    │ - Streaming from ECS       │
    │ - Metrics & Dashboards     │
    │ - Alarms & Notifications   │
    └────────────────────────────┘
```

### Componentes Cloud Propuestos

| Componente | Servicio AWS | Razón |
|-----------|-------------|-------|
| **Compute** | ECS Fargate | Serverless, sin gestionar instancias, cost-effective |
| **LB** | Application Load Balancer | Routing avanzado, SSL, health checks |
| **DB** | RDS Aurora PostgreSQL | Multi-AZ, backups automáticos, replicas de lectura |
| **Cache** | ElastiCache Redis | Sesiones, rate limiting, chat caching |
| **Storage** | S3 | Auditoría logs con lifecycle policies |
| **DNS** | Route 53 | Failover automático, geolocalización |
| **Secrets** | Secrets Manager | Gestión de GEMINI_API_KEY |
| **Monitoring** | CloudWatch | Logs centralizados, dashboard, alarmas |
| **CI/CD** | CodePipeline + CodeBuild | Deploy automático desde GitHub |
| **CDN** | CloudFront | Cache global, DDoS protection |
| **API Gateway** | API Gateway | Rate limiting, API keys, WAF |

### Configuración Terraform (IaC)

```hcl
# variables.tf
variable "environment" {
  default = "production"
}

variable "gemini_api_key" {
  type      = string
  sensitive = true
}

variable "companies_list" {
  default = "Acme Corp|Tech Solutions|Global Services"
}

# main.tf
provider "aws" {
  region = "us-east-1"
}

# RDS Aurora PostgreSQL
resource "aws_rds_cluster" "main" {
  cluster_identifier = "bpomanager-${var.environment}"
  master_username    = "admin"
  master_password    = random_password.db_password.result
  database_name      = "bpomanager"
  
  skip_final_snapshot       = false
  final_snapshot_identifier = "bpomanager-snapshot-${timestamp()}"
  
  preferred_backup_window = "03:00-04:00"
  backup_retention_period = 30
  
  tags = {
    Name = "bpomanager-db"
  }
}

# ECS Service
resource "aws_ecs_service" "main" {
  name            = "bpomanager-api"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.main.arn
  desired_count   = 3
  launch_type     = "FARGATE"
  
  network_configuration {
    subnets = [aws_subnet.private_1.id, aws_subnet.private_2.id]
    security_groups = [aws_security_group.api.id]
  }
  
  load_balancer {
    target_group_arn = aws_lb_target_group.main.arn
    container_name   = "api"
    container_port   = 8000
  }
}

# ElastiCache Redis
resource "aws_elasticache_cluster" "main" {
  cluster_id           = "bpomanager-redis"
  engine               = "redis"
  node_type            = "cache.t3.micro"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis7"
  port                 = 6379
  
  tags = {
    Name = "bpomanager-redis"
  }
}

# Secrets Manager
resource "aws_secretsmanager_secret" "gemini_key" {
  name = "bpomanager/gemini-api-key"
}

resource "aws_secretsmanager_secret_version" "gemini_key" {
  secret_id     = aws_secretsmanager_secret.gemini_key.id
  secret_string = var.gemini_api_key
}
```

### Dockerfile Optimizado

```dockerfile
# Stage 1: Base
FROM python:3.11-slim as base

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM base

COPY . .

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/ || exit 1

EXPOSE 8000

# Run with gunicorn for production
CMD ["gunicorn", "main:app", \
     "--workers", "4", \
     "--worker-class", "uvicorn.workers.UvicornWorker", \
     "--bind", "0.0.0.0:8000", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
```

### docker-compose.yml (Local Development)

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - COMPANNIES_LIST=${COMPANNIES_LIST}
      - DATABASE_URL=postgresql://user:password@postgres:5432/bpomanager
      - REDIS_URL=redis://redis:6379
    depends_on:
      - postgres
      - redis
    volumes:
      - .:/app

  postgres:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=bpomanager
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

### Deployment Steps (GitHub Actions)

```yaml
# .github/workflows/deploy.yml
name: Deploy to AWS

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v2
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1
      
      - name: Build Docker image
        run: |
          docker build -t bpomanager:${{ github.sha }} .
          docker tag bpomanager:${{ github.sha }} ${{ secrets.ECR_REGISTRY }}/bpomanager:latest
      
      - name: Push to ECR
        run: |
          aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin ${{ secrets.ECR_REGISTRY }}
          docker push ${{ secrets.ECR_REGISTRY }}/bpomanager:latest
      
      - name: Deploy to ECS
        run: |
          aws ecs update-service \
            --cluster bpomanager-production \
            --service bpomanager-api \
            --force-new-deployment
```

### Costos Estimados (AWS Free Tier + Production)

| Servicio | Tier | Costo Mensual |
|----------|------|--------------|
| **ECS Fargate** | 3x 0.5GB vCPU | $45 |
| **RDS Aurora** | db.t3.small Multi-AZ | $88 |
| **ElastiCache** | cache.t3.micro | $12 |
| **ALB** | 1 LB + data processed | $18 |
| **CloudFront** | 1TB datos | $25 |
| **S3** | 100GB logs | $2 |
| **CloudWatch** | Logs + Dashboard | $15 |
| **Data Transfer** | 10GB external | $0.09 |
| **Total Estimado** | | ~$205/mes |

---

## 🧪 Escenarios de Pruebas

### 1. Pruebas Unitarias (Reader Agent)

```python
# tests/test_reader_agent.py
import pytest
from services.reader_agent import reader_agent

def test_reader_condition_with_description():
    agent = reader_agent()
    data_transfer = {"description": "Producto defectuoso"}
    assert agent.condition(data_transfer) == True

def test_reader_condition_without_description():
    agent = reader_agent()
    data_transfer = {"description": ""}
    assert agent.condition(data_transfer) == False
```

### 2. Pruebas de Validación

```python
# tests/test_schemas.py
import pytest
from models.request_schema import RequestProcessSchema
from pydantic import ValidationError

def test_valid_request():
    payload = {
        "id": "REQ-001",
        "company": "Acme Corp",
        "description": "Solicitud válida"
    }
    schema = RequestProcessSchema(**payload)
    assert schema.id == "REQ-001"

def test_invalid_id_format():
    payload = {
        "id": "INVALID",  # No tiene guión o números
        "company": "Acme Corp",
        "description": "Test"
    }
    with pytest.raises(ValidationError):
        RequestProcessSchema(**payload)

def test_extra_field_rejected():
    payload = {
        "id": "REQ-001",
        "company": "Acme Corp",
        "description": "Test",
        "extra_field": "should fail"  # No permitido
    }
    with pytest.raises(ValidationError):
        RequestProcessSchema(**payload)
```

### 3. Pruebas de Integración

```python
# tests/test_integration.py
import pytest
import httpx
from fastapi.testclient import TestClient
from main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_complete_flow(client):
    response = client.post(
        "/solicitud",
        json={
            "id": "REQ-001",
            "company": "Acme Corp",
            "description": "Producto con fallas"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["request_id"] == "REQ-001"
    assert data["company"] == "Acme Corp"
    assert "request_id_external_platform" in data
    assert data["status"] in ["pending", "processed", "closed"]

def test_validation_error(client):
    response = client.post(
        "/solicitud",
        json={
            "id": "INVALID",  # Formato inválido
            "company": "Acme Corp",
            "description": "Test"
        }
    )
    
    assert response.status_code == 422
    assert "errors" in response.json()

def test_missing_company(client):
    response = client.post(
        "/solicitud",
        json={
            "id": "REQ-001",
            "description": "Test"
        }
    )
    
    assert response.status_code == 422
    errors = response.json()["errors"]
    assert any("company" in err.lower() for err in errors)
```

### 4. Load Test (Locust)

```python
# locustfile.py
from locust import HttpUser, task, between
import random

class BPOManagerUser(HttpUser):
    wait_time = between(1, 5)
    
    @task
    def process_solicitud(self):
        payload = {
            "id": f"REQ-{random.randint(1000, 9999)}",
            "company": random.choice(["Acme Corp", "Tech Solutions"]),
            "description": f"Test solicitud {random.randint(1, 1000)}"
        }
        self.client.post("/solicitud", json=payload)

# Ejecutar:
# locust -f locustfile.py --host=http://localhost:8000 -u 100 -r 10 -t 5m
```

### 5. Escenarios Manuales

#### Escenario A: Solicitud Exitosa

```bash
curl -X POST http://localhost:8000/solicitud \
  -H "Content-Type: application/json" \
  -d '{
    "id": "REQ-001",
    "company": "Acme Corp",
    "description": "He soltado mi laptop y ahora la pantalla no enciende. Necesito soporte técnico urgente."
  }'

# Respuesta esperada: 200 OK
# Status: pending (será gestionado externamente)
```

#### Escenario B: ID con Formato Inválido

```bash
curl -X POST http://localhost:8000/solicitud \
  -H "Content-Type: application/json" \
  -d '{
    "id": "INVALID",
    "company": "Acme Corp",
    "description": "Test"
  }'

# Respuesta esperada: 422 Unprocessable Entity
# Error: "Error: valor inválido para id. Esperado formato: LETRAS-NÚMEROS"
```

#### Escenario C: Empresa No Válida

```bash
curl -X POST http://localhost:8000/solicitud \
  -H "Content-Type: application/json" \
  -d '{
    "id": "REQ-001",
    "company": "Empresa Inexistente",
    "description": "Test"
  }'

# Respuesta esperada: 422
# Error: "Company debe estar en lista válida..."
```

#### Escenario D: Campo Faltante

```bash
curl -X POST http://localhost:8000/solicitud \
  -H "Content-Type: application/json" \
  -d '{
    "id": "REQ-001",
    "description": "Falta el campo company"
  }'

# Respuesta esperada: 422
# Error: "Variable company faltante en el request"
```

---

## 📊 Monitoreo y Observabilidad

### Logs Disponibles

**1. logger.txt (Auditoría general)**
```csv
timestamp,nivel,mensaje
2026-03-22T15:30:45,INFO,Solicitud REQ-001 iniciada
2026-03-22T15:30:47,INFO,Análisis LLM completado
2026-03-22T15:30:48,INFO,Registro en CRM: uuid-123
2026-03-22T15:30:49,INFO,Solicitud procesada: status=pending
```

**2. crm_register.txt (Registros de CRM)**
```csv
request_id_crm,company,priority,id_client,id_type_client,incidence_type,requirement
550e8400-e29b-41d4-a716-446655440000,Acme Corp,Alta,1234567890,CC,Técnico,Laptop con pantalla rota
```

### Métricas Recomendadas

```python
from prometheus_client import Counter, Histogram, Gauge

# Métricas
solicitudes_total = Counter('solicitudes_total', 'Total requests')
solicitudes_exitosas = Counter('solicitudes_exitosas', 'Successful requests')
tiempo_procesamiento = Histogram('tiempo_procesamiento_segundos', 'Processing time')
crm_registros = Gauge('crm_registros_total', 'Total CRM records')

# Uso:
solicitudes_total.inc()
with tiempo_procesamiento.time():
    # procesamiento
```

### Alertas Recomendadas (CloudWatch)

- 🔴 Tasa de error > 5%
- 🟡 Latencia p99 > 2s
- 🔴 Tamaño de logger.txt > 1GB
- 🟡 Hits de API key del Google Generative invalida
- 🔴 Espacio disponible en EBS < 10%

---

## 📝 Convenções de Código

### Naming Conventions

- Classes: PascalCase (`class RequestSchema`)
- Funciones: snake_case (`def process_request()`)
- Constantes: UPPER_SNAKE_CASE (`GEMINI_API_KEY`)
- Privadas: `_leading_underscore()` para métodos privados

### Type Hints (Recomendado mejorar)

```python
from typing import Dict, Optional, List
from pydantic import BaseModel

def execute(self, data_transfer: Dict[str, any]) -> Dict[str, any]:
    """Ejecuta servicio y retorna data_transfer modificado"""
    pass
```

### Docstrings

```python
class CRMService:
    """
    Servicio de registro de incidencias en CRM.
    
    Responsabilidades:
    - Registrar solicitudes autorizadas para gestión externa
    - Generar IDs únicos de tracking
    - Persistir datos en CSV (formato legacy)
    
    Ejemplo:
        service = crm_service()
        result = service.execute(data_transfer)
    """
    pass
```

---

## 🤝 Contribuciones y Mejoras Futuras

### Mejoras High Priority

1. **Migrar CSV a PostgreSQL**
   - Soporte concurrencia real
   - Índices para búsquedas
   - Transacciones ACID

2. **Implementar DI (Dependency Injection)**
   ```python
   from fastapi import Depends
   
   @app.post("/solicitud")
   async def request_process(
       payload: RequestProcessSchema,
       bpo_manager: BPOManager = Depends(get_bpo_manager)
   ):
       pass
   ```

3. **Crear interfaces para LLM**
   ```python
   from abc import ABC, abstractmethod
   
   class ILLMProvider(ABC):
       @abstractmethod
       def analyze(self, description: str) -> dict: pass
   ```

4. **Agregar rate limiting**
   ```python
   from slowapi import Limiter
   from slowapi.util import get_remote_address
   
   limiter = Limiter(key_func=get_remote_address)
   @app.post("/solicitud")
   @limiter.limit("100/minute")
   async def request_process(...): pass
   ```

5. **Implementar async/await completamente**
   ```python
   async def analyze_with_gemini(description: str) -> dict:
       # Usar aiohttp en lugar de requests bloqueante
       async with aiohttp.ClientSession() as session:
           async with session.post(url) as resp:
               return await resp.json()
   ```

### Medium Priority

- [ ] Tests unitarios completos (pytest)
- [ ] Integration tests con mock de Gemini
- [ ] OpenAPI/Swagger documentation mejorada
- [ ] Performance tuning (caching responses)
- [ ] Implementar pagination en CRM records
- [ ] Versionado de API (/api/v1/solicitud)

### Low Priority

- [ ] Dashboard de análisis (Grafana)
- [ ] Webhook notifications (Slack, email)
- [ ] GraphQL endpoint alternativo
- [ ] Exportación de datos (CSV, PDF)
- [ ] WebSocket para updates en tiempo real

---

## 📞 Soporte y Contacto

Para problemas o preguntas:

1. Revisar `logger.txt` para diagnóstico
2. Consultar este README sección de errores
3. Ejecutar tests: `pytest tests/`
4. Validar `.env` está configurado correctamente

**Stack Trace Example:**
```
ERROR: [2026-03-22 15:30:48] GEMINI_API_KEY is empty. Cannot initialize gemini_model
Stack trace:
  File "services/reader_agent/reader_service.py", line 12, in __init__
    self.gemini_llm = gemini_model()
  File "providers/gemini_llm/api.py", line 5, in __init__
    raise ValueError("GEMINI_API_KEY required")
```

---

**Última actualización:** 22 de marzo de 2026  
**Versión:** 1.0.0  
**Maintainer:** Ronaldo Hernandez
