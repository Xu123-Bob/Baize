# Baize: Installation, Configuration and Extension Guide

> This document summarizes Baize installation, quick start, API configuration, built-in commands, data access, extension mechanisms, directory structure, and environment variable reference.

## Table of Contents

- [1. Installation](#1-installation)
- [2. Quick Start](#2-quick-start)
- [3. API Configuration](#3-api-configuration)
- [4. Built-in Commands](#4-built-in-commands)
- [5. Data Access](#5-data-access)
- [6. Extension Mechanisms](#6-extension-mechanisms)
- [7. Directory Structure](#7-directory-structure)
- [8. Environment Variable Reference](#8-environment-variable-reference)

---

## 1. Installation

### 1.1 Prerequisites

- Python 3.10+ (`tomllib` is built in on 3.11+; on 3.10 install `tomli`)
- pip

### 1.2 Install from Source

#### Option 1: Install from the Git repository via pip

```bash
pip install https://github.com/Xu123-Bob/Baize.git
```

After installation, press `Win + R`, type `cmd`, and run:

```bash
baize
```

#### Option 2: Download ZIP

On the repository page, click `<> Code` → `Download ZIP`.

After extracting, enter the directory:

```bash
cd extracted-directory
pip install -r requirements.txt
python -m Baize
```

Then press `Win + R`, type `cmd`, open the CLI, and enter `baize` to run.

Alternatively, after downloading and extracting the ZIP, enter the directory and run:

```bash
pip install .
```

Then press `Win + R`, type `cmd`, open the CLI, and enter `baize` to run.

### 1.3 Optional: Install Data Access Dependencies

If you need Baize to drive SPSS or SQL databases, install:

```bash
pip install -r requirements-data.txt
```

`requirements-data.txt` includes:

- `spss-studio-mcp`: SPSS statistical analysis MCP server (requires IBM SPSS Statistics installed locally)
- `atengk-mcp-server-rdbms`: general relational database MCP server (PostgreSQL / MySQL / SQL Server / Oracle / DM, etc.)
- `pyodbc`: ODBC Python binding required by SQL Server

Or, if the project is installed via `pyproject.toml`, use extras:

```bash
pip install -e ".[data]"          # Install all data access dependencies
pip install -e ".[spss]"          # SPSS only
pip install -e ".[sql]"           # General SQL only
pip install -e ".[sql-mssql]"     # SQL Server only (includes pyodbc)
```

> ⚠️ **SQL Server users**: `pyodbc` is only the Python binding. You also need Microsoft ODBC Driver 18 for SQL Server at the system level.
>
> ⚠️ **SPSS users**: `spss-studio-mcp` is only an MCP bridge. IBM SPSS Statistics (version 20–31) must be installed and licensed locally, and the `SPSS_INSTALL_PATH` environment variable must point to the SPSS installation directory. Full SPSS analysis is mainly supported on Windows. On Linux/macOS, Baize can fall back to "file mode" (read `.sav` files, inspect metadata, preview data, but no statistical analysis).

### 1.4 Optional: Online Deployment

#### 1.4.1 Docker Image

- Download Docker Desktop (Windows / macOS) or Docker Engine (Docker CE) for Linux servers
- Download: <https://docs.docker.com/get-started/get-docker/>
- Quick installation on Linux:

```bash
curl -fsSL https://get.docker.com | sh
sudo systemctl start docker
sudo systemctl enable docker
```

Follow AI guidance for detailed usage.

#### 1.4.2 Deployment Principles

- Minimal-intrusion changes physically isolate the local CLI and Web environments
- CLI and Web API keys and chat histories are fully isolated via the `BAIZE_HOME` environment variable in `config.py`
- Docker containerization and full-stack development: the backend uses FastAPI; session state runs the synchronous `agent_loop` in a background thread via `asyncio.to_thread`; security authentication uses REST API and WebSocket
- If Docker base images are slow to pull, replace with `docker.m.daocloud.io`
- `docker-compose.yml` mounts four data volumes: `baize-config`, `baize-workspace`, `baize-sessions`, `baize-logs`
- Recommended server configuration: 2 cores and 4 GB RAM or above (2 cores and 2 GB is tight; complex Agent tasks may cause OOM)

#### 1.4.3 Deployment Screenshot

Baize Web startup interface:

<p align="center">
  <img src="image/baize-docker-可部署云端服务器.jpg" alt="Baize Web startup interface" width="800" />
</p>

---

## 2. Quick Start

### 2.1 First Run

```bash
baize
```

On first run, Baize automatically generates two configuration files:

```text
~/.baize/config.toml   # Backend configuration (DeepSeek / OpenAI / Ollama)
~/.baize/.env          # Secret key file
```

Windows path:

```text
C:\Users\your-username\.baize\
```

### 2.2 Start Successfully

After configuration, restart:

```bash
baize
```

If you see the black-gold logo and welcome message, startup succeeded.

### 2.3 Usage Examples

At the `>>>降旨：` prompt, describe your request in natural language:

```text
>>>降旨：用 Python 写一个爬取豆瓣 Top250 的脚本，保存为 CSV

>>>降旨：帮我检查 src/ 下所有 Python 文件的类型错误

>>>降旨：在这个仓库里找一下所有用到 requests 的地方，改成 httpx
```

---

## 3. API Configuration

### 3.1 Select a Backend

Open `~/.baize/config.toml` and modify `active_provider` (required):

```toml
# Baize configuration file
# Modify active_provider to switch backends
# Options: "deepseek" / "qwen" / "kimi" / "glm" / "openai" / "ollama"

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

### 3.2 Fill in Secrets

Edit `~/.baize/.env`.

To use a specific LLM, remove the leading `#` for it and add `#` before other LLMs to lock their API output. Enter the API key and save. It only takes effect after saving:

```env
# ============================================================
# Baize secret file
# ============================================================
# Fill in only the backend you want to use; keep the rest commented out.
# Variable names must match env_key in config.toml.
#
# Location:
#   Linux / macOS: ~/.baize/.env
#   Windows:       C:\Users\your-username\.baize\.env
# ============================================================

# ---------- DeepSeek (default backend) ----------
# Get key: https://platform.deepseek.com/api_keys
DEEPSEEK_API_KEY=

# ---------- OpenAI or any OpenAI-compatible API (optional) ----------
# Works with Groq, Qwen, Moonshot, Zhipu, OpenAI, etc.
# Note: base_url is configured in [model_providers.xxx] in config.toml, not here
# OPENAI_API_KEY=

# ---------- Qwen (optional) ----------
# Get key: https://dashscope.console.aliyun.com/
# DASHSCOPE_API_KEY=

# ---------- Kimi / Moonshot (optional) ----------
# Get key: https://platform.moonshot.cn/console/api-keys
# MOONSHOT_API_KEY=

# ---------- Zhipu GLM (optional) ----------
# Get key: https://open.bigmodel.cn/usercenter/apikeys
# ZHIPUAI_API_KEY=

# ---------- Custom gateway (optional) ----------
# CUSTOM_API_KEY=

# ---------- Ollama (local model, no key required) ----------
# Just ensure Ollama is running at localhost:11434
```

### 3.3 Restart

```bash
baize
```

If you see the black-gold logo and welcome message, startup succeeded.

### 3.4 Ollama Local Model (Zero Cost)

Use local Ollama instead of cloud APIs:

```bash
# 1. Install Ollama: https://ollama.com/download

# 2. Pull a model
ollama pull qwen2.5:7b

# 3. Start Ollama service
ollama serve

# 4. Modify ~/.baize/config.toml
active_provider = "ollama"

# 5. Start Baize
baize
```

Recommended models: `qwen2.5:7b` (strong Chinese), `llama3.1:8b`, `deepseek-r1:7b`.

---

## 4. Built-in Commands

- `/exit`, `/quit`: Exit Baize
- `/clear`: Clear chat history, todos, thoughts, and tool records
- `/compact`: Manually compress context (use when conversation is too long)
- `/commit`: Save the current session and commit to Git (if inside a Git repository)
- `/lang`: Show current language; `/lang en` switches to English (supports language code or name)
- `/skills`: List all available skills
- `/skills reload`: Reload the user skills directory
- `/unload`: Unload the currently active skill
- `/show thought`: Show full thought records
- `/show tool`: Show tool call records
- `/show all`: Show full session history
- `/skill-name`: Load a specific skill (fuzzy matching supported)
- `/privacy`: Privacy redaction control (`on` / `off` / `strict` / `status` / `rules` / `test` / `clear`)
- `/privacy rule-off <name>`: Disable a redaction rule (e.g. `/privacy rule-off phone_intl`)
- `/privacy rule-on <name>`: Re-enable a rule

---

## 5. Data Access

Baize connects to enterprise data analysis software via **MCP (Model Context Protocol)**. The main program requires no changes—just register a server in `MCP/mcp_config.json`.

### 5.1 Data Access Usage Examples

After configuring SPSS / SQL, you can drive them with natural language:

```text
>>>降旨：用 SPSS 打开 data.sav，告诉我变量列表和样本量

>>>降旨：对 data.sav 做描述性统计，然后跑一个线性回归

>>>降旨：查一下 sales 表里上个月销售额超过 10 万的订单，按客户分组

>>>降旨：把 SPSS 分析结果导出成 CSV，再用 SQL 关联客户主数据
```

### 5.2 SPSS Access

#### Prerequisites

- IBM SPSS Statistics installed locally (version 20–31; Windows recommended)
- SPSS licensed and able to start normally

#### Configuration Steps

1. **Find the SPSS installation directory**: The default path is usually `C:\Program Files\IBM\SPSS Statistics\` followed by the version number (e.g. 31).

2. **Set the environment variable** (in `.env` or system environment variables):

```text
SPSS_INSTALL_PATH=C:\Program Files\IBM\SPSS Statistics\31
```

3. **Verify status**:

```bash
spss-studio-mcp status
```

Expected output:

```text
=== SPSS MCP Capability Status ===
pyreadstat : OK v1.3.6
pandas     : OK v3.0.2
SPSS batch : OK
```

4. **Register in `MCP/mcp_config.json`**:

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

#### If `SPSS batch: NOT FOUND`

This means `spss-studio-mcp` did not find the SPSS engine, but `pyreadstat` + `pandas` are working. Baize then enters **file mode**:

- Can read `.sav`, inspect metadata, preview data, convert CSV ↔ SAV
- Cannot run statistics (t-test, regression, ANOVA, etc.)

Solution: correctly set `SPSS_INSTALL_PATH` in `MCP/mcp_config.json`, or accept file mode fallback.

### 5.3 SQL Access

#### Supported Databases

PostgreSQL, MySQL, MariaDB, SQL Server, Oracle, DM, Kingbase, TiDB, OceanBase, etc. (based on SQLAlchemy 2.0 drivers).

#### Configuration Steps

1. **Prepare a read-only database account** (strongly recommended):

```sql
CREATE USER baize_ro WITH PASSWORD 'xxx';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO baize_ro;
```

2. **Prepare the connection string**:

- PostgreSQL → `postgresql+psycopg://user:pwd@host:5432/db`
- MySQL → `mysql+pymysql://user:pwd@host:3306/db`
- SQL Server → `mssql+pyodbc://user:pwd@host:1433/db?driver=ODBC+Driver+18+for+SQL+Server`
- Oracle → `oracle+oracledb://user:pwd@host:1521/?service_name=ORCL`

3. **Register in `MCP/mcp_config.json`**:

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

#### Built-in Safety Guards

`atengk-mcp-server-rdbms` provides multiple layers of protection:

- **AST-level SELECT guard**: uses `sqlglot` to parse the syntax tree and physically block write operations such as `DELETE/UPDATE/DROP/TRUNCATE`.
- **Automatic LIMIT injection**: queries without a row limit are forced to append `LIMIT 100`, preventing full-table scans from causing memory overflow.
- **Read-only by default**: write operations must be explicitly authorized via `--allow-dml` / `--allow-ddl`.
- **SQL injection blocking**: the AST layer rejects malicious statements built by string concatenation.

#### Configure Multiple Databases at Once

To connect to multiple databases, register multiple servers:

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

Baize automatically merges all their tools into `MATERTOOLS`, and the LLM selects them based on the task.

---

## 6. Extension Mechanisms

Baize supports four extension methods. Place them in the current working directory to take effect.

### 6.1 Skills

Write domain knowledge in `./skills/skill-name/SKILL.md`; AI loads it proactively for complex tasks.

```markdown
---
name: pandas-eda
description: Best practices for exploratory data analysis with pandas
tags: data,python
---

# Pandas EDA Guide

## Core Steps

1. `df.info()` to inspect field types and missing values
2. `df.describe()` for descriptive statistics
...
```

You can also load it manually with `/pandas-eda`.

### 6.2 Subagents

Define specialized subagents in `./subagent/role-name/AGENT.md`; the main agent can delegate tasks via the `agent` tool.

```markdown
---
name: code-reviewer
description: Strict code reviewer
---

You are a senior code reviewer. Prioritize:

1. Boundary conditions and exception handling
2. Resource leaks
3. Concurrency safety
...
```

### 6.3 Hooks

Place under `./hooks/`:

- `PreToolUse-*.sh`
- `PostToolUse-*.sh`
- `Stop-*.sh`

Receive JSON input and return decisions:

```bash
#!/bin/bash
# PreToolUse-guard.sh
read -r input
if echo "$input" | grep -q "rm -rf"; then
  echo '{"hookSpecificOutput":{"permissionDecision":"block","permissionDecisionReason":"Deletion prohibited"}}'
fi
```

Python hooks can call built-in APIs directly (see `hook_*` functions in `Baize.py`).

### 6.4 MCP Servers

Configure external tool servers in `./MCP/mcp_config.json`:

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

## 7. Directory Structure

```text
baize-agent/
├── pyproject.toml              # Packaging configuration
├── requirements-data.txt       # Data access dependencies (optional)
├── requirements-data           # Data access dependencies
├── README.md
├── tests/                      # Tests (not shipped with package)
│   ├── __init__.py
│   ├── test_history.py
│   └── test_skill_loader.py
├── .env.example                # Environment variable example
├── .gitignore
└── agent/                      # Main package
    ├── logo_*                  # Login UI logos
    ├── LOGO和启动交互界面       # Login UI logo images
    ├── __init__.py             # Version
    ├── Baize.py                # Main program and Agent Loop
    ├── config.py               # Multi-backend configuration loading
    ├── ui_theme.py             # CLI rendering theme
    ├── utils.py                # General utilities
    ├── logo.txt
    ├── skills/                 # Built-in skills
    ├── subagent/               # Built-in subagents
    ├── core/                   # Core logic (side-effect free, unit-testable)
    │   ├── __init__.py
    │   ├── history.py          # Session history cleaning / token estimation / compression
    │   └── privacy.py          # Privacy redaction: PII detection / placeholder replacement / reversible restore
    ├── hooks/                  # Built-in hooks
    └── MCP/                    # MCP client and configuration
        ├── __init__.py
        ├── mcp_client.py       # MCP client
        └── mcp_config.json     # MCP configuration
```

---

## 8. Environment Variable Reference

### 8.1 General Environment Variables

| Variable | Description | Default |
| --- | --- | --- |
| `DEEPSEEK_API_KEY` | DeepSeek API key | — |
| `DEEPSEEK_BASE_URL` | DeepSeek endpoint | `https://api.deepseek.com` |
| `OPENAI_API_KEY` | OpenAI-compatible API key | — |
| `OPENAI_BASE_URL` | OpenAI-compatible endpoint | `https://api.openai.com/v1` |
| `OLLAMA_BASE_URL` | Ollama service URL | `http://localhost:11434` |

Write these variables to `~/.baize/.env`; no shell profile changes are needed.

### 8.2 Data Analysis Environment Variables

| Variable | Description | Default |
| --- | --- | --- |
| `SPSS_INSTALL_PATH` | IBM SPSS Statistics installation directory | — (falls back to file mode if unset) |
| `DATABASE_URL` | Database connection string for SQL MCP | — (read by the MCP server) |

Write these variables to `MCP/mcp_config.json`.