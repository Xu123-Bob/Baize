# Baize: Guía de instalación, configuración y extensión

> Este documento resume la instalación de Baize, inicio rápido, configuración de API, comandos integrados, acceso a datos, mecanismos de extensión, estructura de directorios y referencia de variables de entorno.

## Índice

- [1. Instalación](#1-instalación)
- [2. Inicio rápido](#2-inicio-rápido)
- [3. Configuración de API](#3-configuración-de-api)
- [4. Comandos integrados](#4-comandos-integrados)
- [5. Acceso a datos](#5-acceso-a-datos)
- [6. Mecanismos de extensión](#6-mecanismos-de-extensión)
- [7. Estructura de directorios](#7-estructura-de-directorios)
- [8. Referencia de variables de entorno](#8-referencia-de-variables-de-entorno)

---

## 1. Instalación

### 1.1 Requisitos previos

- Python 3.10+ (`tomllib` incluido en 3.11+; en 3.10 instalar `tomli`)
- pip

### 1.2 Instalar desde el código fuente

#### Opción 1: instalar desde el repositorio Git con pip

```bash
pip install https://github.com/Xu123-Bob/Baize.git
```

Después de la instalación, pulse `Win + R`, escriba `cmd` y ejecute:

```bash
baize
```

#### Opción 2: descargar ZIP

En la página del repositorio, haga clic en `<> Code` → `Download ZIP`.

Después de descomprimir, entre en el directorio:

```bash
cd directorio-descomprimido
pip install -r requirements.txt
python -m Baize
```

Luego pulse `Win + R`, escriba `cmd`, abra la CLI e introduzca `baize` para ejecutar.

Alternativamente, después de descargar y descomprimir el ZIP, entre en el directorio y ejecute:

```bash
pip install .
```

Luego pulse `Win + R`, escriba `cmd`, abra la CLI e introduzca `baize` para ejecutar.

### 1.3 Opcional: instalar dependencias de acceso a datos

Si necesita que Baize controle SPSS o bases de datos SQL, instale:

```bash
pip install -r requirements-data.txt
```

`requirements-data.txt` incluye:

- `spss-studio-mcp`: servidor MCP de análisis estadístico SPSS (requiere IBM SPSS Statistics instalado localmente)
- `atengk-mcp-server-rdbms`: servidor MCP de bases de datos relacionales genéricas (PostgreSQL / MySQL / SQL Server / Oracle / DM, etc.)
- `pyodbc`: enlace Python ODBC requerido por SQL Server

O, si el proyecto se instala mediante `pyproject.toml`, use extras:

```bash
pip install -e ".[data]"          # Instalar todas las dependencias de acceso a datos
pip install -e ".[spss]"          # Solo SPSS
pip install -e ".[sql]"           # Solo SQL genérico
pip install -e ".[sql-mssql]"     # Solo SQL Server (incluye pyodbc)
```

> ⚠️ **Usuarios de SQL Server**: `pyodbc` es solo el enlace Python. También necesita Microsoft ODBC Driver 18 for SQL Server a nivel del sistema.
>
> ⚠️ **Usuarios de SPSS**: `spss-studio-mcp` es solo una capa puente MCP. IBM SPSS Statistics (versión 20–31) debe estar instalado y licenciado localmente, y la variable de entorno `SPSS_INSTALL_PATH` debe apuntar al directorio de instalación de SPSS. El análisis completo de SPSS se admite principalmente en Windows. En Linux/macOS, Baize puede degradarse a "modo archivo" (leer archivos `.sav`, inspeccionar metadatos, previsualizar datos, pero sin análisis estadístico).

### 1.4 Opcional: despliegue en línea

#### 1.4.1 Imagen Docker

- Descargue Docker Desktop (Windows / macOS) o Docker Engine (Docker CE) para servidores Linux
- Descarga: <https://docs.docker.com/get-started/get-docker/>
- Instalación rápida en Linux:

```bash
curl -fsSL https://get.docker.com | sh
sudo systemctl start docker
sudo systemctl enable docker
```

Siga las indicaciones de la IA para el uso detallado.

#### 1.4.2 Principios de despliegue

- Cambios de mínima intrusión que aíslan físicamente el CLI local y el entorno Web
- Las API Key y los historiales de chat de CLI y Web están completamente aislados mediante la variable de entorno `BAIZE_HOME` en `config.py`
- Contenedorización Docker y desarrollo full-stack: el backend usa FastAPI; el estado de sesión ejecuta el `agent_loop` síncrono en un hilo en segundo plano mediante `asyncio.to_thread`; la autenticación de seguridad usa REST API y WebSocket
- Si las imágenes base de Docker se descargan lentamente, sustituya por `docker.m.daocloud.io`
- `docker-compose.yml` monta cuatro volúmenes de datos: `baize-config`, `baize-workspace`, `baize-sessions`, `baize-logs`
- Configuración de servidor recomendada: 2 núcleos y 4 GB de RAM o superior (2 núcleos y 2 GB es ajustado; las tareas complejas del Agent pueden causar OOM)

#### 1.4.3 Captura de despliegue

Interfaz de inicio de Baize Web:

<p align="center">
  <img src="image/baize-docker-可部署云端服务器.jpg" alt="Interfaz de inicio de Baize Web" width="800" />
</p>

---

## 2. Inicio rápido

### 2.1 Primera ejecución

```bash
baize
```

En la primera ejecución, Baize genera automáticamente dos archivos de configuración:

```text
~/.baize/config.toml   # Configuración del backend (DeepSeek / OpenAI / Ollama)
~/.baize/.env          # Archivo de claves secretas
```

Ruta en Windows:

```text
C:\Users\tu-usuario\.baize\
```

### 2.2 Inicio correcto

Después de configurar, reinicie:

```bash
baize
```

Si ve el logotipo negro-dorado y el mensaje de bienvenida, el inicio fue correcto.

### 2.3 Ejemplos de uso

En el indicador `>>>降旨：`, describa su solicitud en lenguaje natural:

```text
>>>降旨：用 Python 写一个爬取豆瓣 Top250 的脚本，保存为 CSV

>>>降旨：帮我检查 src/ 下所有 Python 文件的类型错误

>>>降旨：在这个仓库里找一下所有用到 requests 的地方，改成 httpx
```

---

## 3. Configuración de API

### 3.1 Seleccionar backend

Abra `~/.baize/config.toml` y modifique `active_provider` (obligatorio):

```toml
# Archivo de configuración de Baize
# Modifique active_provider para cambiar de backend
# Valores: "deepseek" / "qwen" / "kimi" / "glm" / "openai" / "ollama"

active_provider = "deepseek"

[model_providers.deepseek]
name = "DeepSeek"
base_url = "https://api.deepseek.com"
env_key = "DEEPSEEK_API_KEY"
model = "deepseek-flash"

[model_providers.qwen]
name = "Qwen"
base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
env_key = "DASHSCOPE_API_KEY"
model = "qwen-plus"

[model_providers.kimi]
name = "Kimi"
base_url = "https://api.moonshot.cn/v1"
env_key = "MOONSHOT_API_KEY"
model = "kimi-k2.7-code"

[model_providers.glm]
name = "GLM"
base_url = "https://open.bigmodel.cn/api/paas/v4"
env_key = "ZHIPUAI_API_KEY"
model = "glm-4-plus"

[model_providers.openai]
name = "OpenAI"
base_url = "https://api.openai.com/v1"
env_key = "OPENAI_API_KEY"
model = "gpt-4o"

[model_providers.ollama]
name = "Ollama (local)"
base_url = "http://localhost:11434/v1"
env_key = ""
model = "qwen2.5:7b"
```

### 3.2 Introducir claves

Edite `~/.baize/.env`.

Para usar un LLM concreto, elimine el `#` inicial de ese LLM y añada `#` delante de los demás para bloquear la salida de sus API. Introduzca la API Key y guarde. Solo tendrá efecto después de guardar:

```env
# ============================================================
# Archivo de claves secretas de Baize
# ============================================================
# Rellene solo la clave del backend que desea usar; deje el resto comentado.
# Los nombres de variables deben coincidir con env_key en config.toml.
#
# Ubicación:
#   Linux / macOS: ~/.baize/.env
#   Windows:       C:\Users\tu-usuario\.baize\.env
# ============================================================

# ---------- DeepSeek (backend predeterminado) ----------
# Obtener clave: https://platform.deepseek.com/api_keys
DEEPSEEK_API_KEY=

# ---------- OpenAI o cualquier API compatible con OpenAI (opcional) ----------
# Compatible con Groq, Qwen, Moonshot, Zhipu, OpenAI, etc.
# Nota: base_url se configura en [model_providers.xxx] de config.toml, no aquí
# OPENAI_API_KEY=

# ---------- Qwen (opcional) ----------
# Obtener clave: https://dashscope.console.aliyun.com/
# DASHSCOPE_API_KEY=

# ---------- Kimi / Moonshot (opcional) ----------
# Obtener clave: https://platform.moonshot.cn/console/api-keys
# MOONSHOT_API_KEY=

# ---------- Zhipu GLM (opcional) ----------
# Obtener clave: https://open.bigmodel.cn/usercenter/apikeys
# ZHIPUAI_API_KEY=

# ---------- Gateway personalizado (opcional) ----------
# CUSTOM_API_KEY=

# ---------- Ollama (modelo local, sin clave) ----------
# Solo asegúrese de que Ollama se ejecuta en localhost:11434
```

### 3.3 Reiniciar

```bash
baize
```

Si ve el logotipo negro-dorado y el mensaje de bienvenida, el inicio fue correcto.

### 3.4 Modelo local Ollama (coste cero)

Use Ollama local en lugar de API en la nube:

```bash
# 1. Instalar Ollama: https://ollama.com/download

# 2. Descargar un modelo
ollama pull qwen2.5:7b

# 3. Iniciar el servicio Ollama
ollama serve

# 4. Modificar ~/.baize/config.toml
active_provider = "ollama"

# 5. Iniciar Baize
baize
```

Modelos recomendados: `qwen2.5:7b` (chino potente), `llama3.1:8b`, `deepseek-r1:7b`.

---

## 4. Comandos integrados

- `/exit`, `/quit`: salir de Baize
- `/clear`: borrar historial de chat, tareas pendientes, pensamientos y registros de herramientas
- `/compact`: comprimir manualmente el contexto (usar cuando la conversación es demasiado larga)
- `/commit`: guardar la sesión actual y hacer commit en Git (si está dentro de un repositorio Git)
- `/lang`: mostrar idioma actual; `/lang en` cambia a inglés (admite código o nombre de idioma)
- `/skills`: listar todas las habilidades disponibles
- `/skills reload`: recargar el directorio de habilidades del usuario
- `/unload`: descargar la habilidad activa actual
- `/show thought`: ver registros completos de pensamiento
- `/show tool`: ver registros de llamadas a herramientas
- `/show all`: ver todo el historial de la sesión
- `/nombre-habilidad`: cargar una habilidad concreta (admite coincidencia difusa)
- `/privacy`: control de enmascaramiento de privacidad (`on` / `off` / `strict` / `status` / `rules` / `test` / `clear`)
- `/privacy rule-off <name>`: desactivar una regla de enmascaramiento (p. ej. `/privacy rule-off phone_intl`)
- `/privacy rule-on <name>`: reactivar una regla

---

## 5. Acceso a datos

Baize se conecta al software empresarial de análisis de datos mediante **MCP (Model Context Protocol)**. El programa principal no requiere cambios: basta con registrar un servidor en `MCP/mcp_config.json`.

### 5.1 Ejemplos de uso de acceso a datos

Después de configurar SPSS / SQL, puede controlarlos con lenguaje natural:

```text
>>>降旨：用 SPSS 打开 data.sav，告诉我变量列表和样本量

>>>降旨：对 data.sav 做描述性统计，然后跑一个线性回归

>>>降旨：查一下 sales 表里上个月销售额超过 10 万的订单，按客户分组

>>>降旨：把 SPSS 分析结果导出成 CSV，再用 SQL 关联客户主数据
```

### 5.2 Acceso a SPSS

#### Requisitos previos

- IBM SPSS Statistics instalado localmente (versión 20–31; Windows recomendado)
- SPSS licenciado y capaz de iniciarse normalmente

#### Pasos de configuración

1. **Encontrar el directorio de instalación de SPSS**: la ruta predeterminada suele ser `C:\Program Files\IBM\SPSS Statistics\` seguida del número de versión (p. ej. 31).

2. **Establecer la variable de entorno** (en `.env` o variables de entorno del sistema):

```text
SPSS_INSTALL_PATH=C:\Program Files\IBM\SPSS Statistics\31
```

3. **Verificar estado**:

```bash
spss-studio-mcp status
```

Salida esperada:

```text
=== SPSS MCP Capability Status ===
pyreadstat : OK v1.3.6
pandas     : OK v3.0.2
SPSS batch : OK
```

4. **Registrar en `MCP/mcp_config.json`**:

```json
{
  "mcpServers": [
    {
      "name": "spss",
      "command": "spss-studio-mcp",
      "args": ["serve", "--transport", "stdio"],
      "env": {
        "SPSS_INSTALL_PATH": "C:\\Program Files\\IBM\\SPSS Statistics\\31"
      },
      "enabled": true
    }
  ]
}
```

#### Si aparece `SPSS batch: NOT FOUND`

Significa que `spss-studio-mcp` no encontró el motor SPSS, pero `pyreadstat` + `pandas` funcionan. Baize entra en **modo archivo**:

- Puede leer `.sav`, inspeccionar metadatos, previsualizar datos, convertir CSV ↔ SAV
- No puede ejecutar estadísticas (t-test, regresión, ANOVA, etc.)

Solución: configure correctamente `SPSS_INSTALL_PATH` en `MCP/mcp_config.json`, o acepte la degradación a modo archivo.

### 5.3 Acceso a SQL

#### Bases de datos compatibles

PostgreSQL, MySQL, MariaDB, SQL Server, Oracle, DM, Kingbase, TiDB, OceanBase, etc. (basado en drivers SQLAlchemy 2.0).

#### Pasos de configuración

1. **Preparar una cuenta de base de datos de solo lectura** (muy recomendado):

```sql
CREATE USER baize_ro WITH PASSWORD 'xxx';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO baize_ro;
```

2. **Preparar la cadena de conexión**:

- PostgreSQL → `postgresql+psycopg://user:pwd@host:5432/db`
- MySQL → `mysql+pymysql://user:pwd@host:3306/db`
- SQL Server → `mssql+pyodbc://user:pwd@host:1433/db?driver=ODBC+Driver+18+for+SQL+Server`
- Oracle → `oracle+oracledb://user:pwd@host:1521/?service_name=ORCL`

3. **Registrar en `MCP/mcp_config.json`**:

```json
{
  "mcpServers": [
    {
      "name": "sql",
      "command": "atengk-mcp-server-rdbms",
      "args": ["--transport", "stdio"],
      "env": {
        "DATABASE_URL": "postgresql+psycopg://baize_ro:pwd@localhost:5432/prod"
      },
      "enabled": true
    }
  ]
}
```

#### Protecciones de seguridad integradas

`atengk-mcp-server-rdbms` proporciona varias capas de protección:

- **Guarda SELECT a nivel AST**: usa `sqlglot` para analizar el árbol sintáctico y bloquear físicamente operaciones de escritura como `DELETE/UPDATE/DROP/TRUNCATE`.
- **Inyección automática de LIMIT**: las consultas sin límite de filas añaden obligatoriamente `LIMIT 100`, evitando desbordamientos de memoria por lecturas de tabla completa.
- **Solo lectura por defecto**: las operaciones de escritura deben autorizarse explícitamente con `--allow-dml` / `--allow-ddl`.
- **Bloqueo de inyección SQL**: la capa AST rechaza sentencias maliciosas construidas por concatenación de cadenas.

#### Configurar varias bases de datos a la vez

Para conectar varias bases de datos, registre varios servidores:

```json
{
  "mcpServers": [
    {
      "name": "sql_prod",
      "command": "atengk-mcp-server-rdbms",
      "args": ["--transport", "stdio"],
      "env": { "DATABASE_URL": "${SQL_PROD_DATABASE_URL}" },
      "enabled": true
    },
    {
      "name": "sql_warehouse",
      "command": "atengk-mcp-server-rdbms",
      "args": ["--transport", "stdio"],
      "env": { "DATABASE_URL": "${SQL_DW_DATABASE_URL}" },
      "enabled": true
    }
  ]
}
```

Baize fusiona automáticamente todas sus herramientas en `MATERTOOLS`, y el LLM las selecciona según la tarea.

---

## 6. Mecanismos de extensión

Baize admite cuatro métodos de extensión. Colóquelos en el directorio de trabajo actual para que surtan efecto.

### 6.1 Habilidades (Skills)

Escriba conocimiento de dominio en `./skills/nombre-habilidad/SKILL.md`; la IA lo carga de forma proactiva para tareas complejas.

```markdown
---
name: pandas-eda
description: Buenas prácticas para análisis exploratorio de datos con pandas
tags: data,python
---

# Guía de Pandas EDA

## Pasos principales

1. `df.info()` para inspeccionar tipos de campos y valores faltantes
2. `df.describe()` para estadísticas descriptivas
...
```

También puede cargarla manualmente con `/pandas-eda`.

### 6.2 Subagentes (Subagents)

Defina subagentes especializados en `./subagent/nombre-rol/AGENT.md`; el agente principal puede delegar tareas mediante la herramienta `agent`.

```markdown
---
name: code-reviewer
description: Revisor de código estricto
---

Eres un revisor de código senior. Prioriza:

1. Condiciones límite y manejo de excepciones
2. Fugas de recursos
3. Seguridad de concurrencia
...
```

### 6.3 Hooks

Coloque en `./hooks/`:

- `PreToolUse-*.sh`
- `PostToolUse-*.sh`
- `Stop-*.sh`

Reciben entrada JSON y devuelven decisiones:

```bash
#!/bin/bash
# PreToolUse-guard.sh
read -r input
if echo "$input" | grep -q "rm -rf"; then
  echo '{"hookSpecificOutput":{"permissionDecision":"block","permissionDecisionReason":"Deletion prohibited"}}'
fi
```

Los hooks Python pueden llamar directamente a API integradas (consulte las funciones `hook_*` en `Baize.py`).

### 6.4 Servidores MCP

Configure servidores de herramientas externas en `./MCP/mcp_config.json`:

```json
{
  "mcpServers": [
    {
      "name": "filesystem",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "."],
      "env": {},
      "enabled": true
    }
  ]
}
```

---

## 7. Estructura de directorios

```text
baize-agent/
├── pyproject.toml              # Configuración de empaquetado
├── requirements-data.txt       # Dependencias de acceso a datos (opcional)
├── requirements-data           # Dependencias de acceso a datos
├── README.md
├── tests/                      # Pruebas (no se incluyen en el paquete)
│   ├── __init__.py
│   ├── test_history.py
│   └── test_skill_loader.py
├── .env.example                # Ejemplo de variables de entorno
├── .gitignore
└── agent/                      # Paquete principal
    ├── logo_*                  # Logotipos de la interfaz de inicio de sesión
    ├── LOGO和启动交互界面       # Imágenes de logotipo de la interfaz de inicio
    ├── __init__.py             # Versión
    ├── Baize.py                # Programa principal y Agent Loop
    ├── config.py               # Carga de configuración multi-backend
    ├── ui_theme.py             # Tema de renderizado CLI
    ├── utils.py                # Utilidades generales
    ├── logo.txt
    ├── skills/                 # Habilidades integradas
    ├── subagent/               # Subagentes integrados
    ├── core/                   # Lógica central (sin efectos secundarios, testeable unitariamente)
    │   ├── __init__.py
    │   ├── history.py          # Limpieza de historial / estimación de tokens / compresión
    │   └── privacy.py          # Enmascaramiento de privacidad: detección de PII / reemplazo por marcadores / restauración reversible
    ├── hooks/                  # Hooks integrados
    └── MCP/                    # Cliente y configuración MCP
        ├── __init__.py
        ├── mcp_client.py       # Cliente MCP
        └── mcp_config.json     # Configuración MCP
```

---

## 8. Referencia de variables de entorno

### 8.1 Variables de entorno generales

| Variable | Descripción | Valor predeterminado |
| --- | --- | --- |
| `DEEPSEEK_API_KEY` | Clave API de DeepSeek | — |
| `DEEPSEEK_BASE_URL` | Endpoint de DeepSeek | `https://api.deepseek.com` |
| `OPENAI_API_KEY` | Clave API compatible con OpenAI | — |
| `OPENAI_BASE_URL` | Endpoint compatible con OpenAI | `https://api.openai.com/v1` |
| `OLLAMA_BASE_URL` | URL del servicio Ollama | `http://localhost:11434` |

Escriba estas variables en `~/.baize/.env`; no es necesario modificar el perfil del shell.

### 8.2 Variables de entorno para análisis de datos

| Variable | Descripción | Valor predeterminado |
| --- | --- | --- |
| `SPSS_INSTALL_PATH` | Directorio de instalación de IBM SPSS Statistics | — (si no se define, se degrada a modo archivo) |
| `DATABASE_URL` | Cadena de conexión de base de datos para SQL MCP | — (la lee el servidor MCP) |

Escriba estas variables en `MCP/mcp_config.json`.