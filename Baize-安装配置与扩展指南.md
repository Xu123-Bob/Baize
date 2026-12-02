# 白泽 Baize：安装配置与扩展指南

> 本文档汇总白泽 Baize 的安装、快速开始、API 配置、内置命令、数据接入、扩展机制、目录结构与环境变量参考。

## 目录

- [1. 安装](#1-安装)
- [2. 快速开始](#2-快速开始)
- [3. API 配置](#3-api-配置)
- [4. 内置命令](#4-内置命令)
- [5. 数据接入](#5-数据接入)
- [6. 扩展机制](#6-扩展机制)
- [7. 目录结构](#7-目录结构)
- [8. 环境变量参考](#8-环境变量参考)

---

## 1. 安装

### 1.1 前置要求

- Python 3.10+（需要 `tomllib`，3.11+ 内置；3.10 需安装 `tomli`）
- pip

### 1.2 从源码安装

#### 下载方式一：通过 pip 安装 Git 仓库

```bash
pip install https://github.com/Xu123-Bob/Baize.git
```

下载完成后，按 `Win + R` 输入 `cmd` 打开命令行，输入：

```bash
baize
```

#### 下载方式二：下载 ZIP

在仓库页面点击 `<> Code` → `Download ZIP`。

解压后进入本文件目录：

```bash
cd 解压后的目录
pip install -r requirements.txt
python -m Baize
```

下载完成后，按 `Win + R` 输入 `cmd`，打开 CLI 界面，输入 `baize`，即可运行。

或者下载 ZIP 后本地安装，解压后进入目录，执行：

```bash
pip install .
```

下载完成后，按 `Win + R` 输入 `cmd`，打开 CLI 界面，输入 `baize`，即可运行。

### 1.3 可选：安装数据接入依赖

如果你需要让白泽驱动 SPSS 或 SQL 数据库，额外安装：

```bash
pip install -r requirements-data.txt
```

`requirements-data.txt` 包含：

- `spss-studio-mcp`：SPSS 统计分析 MCP server（需要本机已安装 IBM SPSS Statistics）
- `atengk-mcp-server-rdbms`：通用关系型数据库 MCP server（PostgreSQL / MySQL / SQL Server / Oracle / 达梦等）
- `pyodbc`：SQL Server 所需的 ODBC Python 绑定

或者，如果项目已通过 `pyproject.toml` 安装，也可以使用 extras：

```bash
pip install -e ".[data]"          # 一键安装全部数据接入依赖
pip install -e ".[spss]"          # 只装 SPSS
pip install -e ".[sql]"           # 只装通用 SQL
pip install -e ".[sql-mssql]"     # SQL Server 专用（含 pyodbc）
```

> ⚠️ **SQL Server 用户注意**：`pyodbc` 只是 Python 绑定，系统层还需安装 Microsoft ODBC Driver 18 for SQL Server。
>
> ⚠️ **SPSS 用户注意**：`spss-studio-mcp` 只是 MCP 桥接层，必须本机已安装 IBM SPSS Statistics（版本 20–31）并处于已授权状态，并且设置环境变量 `SPSS_INSTALL_PATH` 指向 SPSS 安装目录。目前 SPSS 引擎主要在 Windows 上支持完整分析功能；Linux/macOS 下可以降级为“文件模式”（读取 `.sav` 文件、查看元数据、预览数据，但不支持统计分析）。

### 1.4 可选：线上部署

#### 1.4.1 Docker 镜像搭载

- 下载 Docker Desktop（Windows / macOS）或 Docker Engine（Docker CE）——Linux 服务器
- 下载网址：<https://docs.docker.com/get-started/get-docker/>
- Linux 快速安装可使用通用脚本：

```bash
curl -fsSL https://get.docker.com | sh
sudo systemctl start docker
sudo systemctl enable docker
```

具体使用可在 AI 指导下完成。

#### 1.4.2 部署原则

- 最小侵入改造，实现本地 CLI 与 Web 环境的物理隔离
- 让 CLI 和 Web 的 API Key、聊天记录完全隔离，在 `config.py` 中引入了 `BAIZE_HOME` 环境变量
- 本地 Docker 容器化与全栈开发，后端采用 FastAPI 框架，会话状态通过 `asyncio.to_thread` 将同步的 `agent_loop` 放入后台线程，安全鉴权采用 REST API 和 WebSocket
- Docker 基础镜像若拉取缓慢，可替换为 `docker.m.daocloud.io`
- 通过 `docker-compose.yml` 挂载 `baize-config`、`baize-workspace`、`baize-sessions`、`baize-logs` 四个数据卷，实现数据持久化
- 服务器推荐配置：2 核 4G 及以上（2 核 2G 属于紧平衡，Agent 执行复杂任务易 OOM）

#### 1.4.3 部署展示

白泽 Web 启动界面：

<p align="center">
  <img src="image/baize-docker-可部署云端服务器.jpg" alt="白泽 Web 启动界面" width="800" />
</p>

---

## 2. 快速开始

### 2.1 首次运行

```bash
baize
```

首次运行时，白泽会自动生成两个配置文件：

```text
~/.baize/config.toml   # 后端配置（选 DeepSeek / OpenAI / Ollama）
~/.baize/.env          # 密钥文件
```

Windows 用户路径为：

```text
C:\Users\你的用户名\.baize\
```

### 2.2 启动成功

完成配置后，重新启动：

```bash
baize
```

看到黑金 Logo 和欢迎信息即启动成功。

### 2.3 使用示例

启动后在 `>>> 降旨：` 提示符下用自然语言描述需求即可：

```text
>>>降旨：用 Python 写一个爬取豆瓣 Top250 的脚本，保存为 CSV

>>>降旨：帮我检查 src/ 下所有 Python 文件的类型错误

>>>降旨：在这个仓库里找一下所有用到 requests 的地方，改成 httpx
```

---

## 3. API 配置

### 3.1 选择后端

打开 `~/.baize/config.toml`，修改 `active_provider`（一定要修改）：

```toml
# 白泽配置文件
# 修改 active_provider 切换后端
# 可选值："deepseek" / "qwen" / "kimi" / "glm" / "openai" / "ollama"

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
name = "Ollama (本地)"
base_url = "http://localhost:11434/v1"
env_key = ""
model = "qwen2.5:7b"
```

### 3.2 填入密钥

编辑 `~/.baize/.env`。

如果需要使用哪个 LLM，即可把前面的 `#` 删除，并在其它 LLM 前面加上 `#`，锁住其它 LLM API 的输出。输入 API Key 之后，一定记得保存，只有保存之后才有效：

```env
# ============================================================
# 白泽密钥文件
# ============================================================
# 只填你要用的后端的密钥，其余保持注释即可。
# 变量名必须与 config.toml 中的 env_key 字段一致。
#
# 位置：
#   Linux / macOS: ~/.baize/.env
#   Windows:       C:\Users\你的用户名\.baize\.env
# ============================================================

# ---------- DeepSeek（默认后端） ----------
# 获取地址：https://platform.deepseek.com/api_keys
DEEPSEEK_API_KEY=

# ---------- OpenAI 或任意 OpenAI 兼容接口（可选） ----------
# 适用于 Groq、通义、Moonshot、智谱、OpenAI 等
# 注意：base_url 在 config.toml 的 [model_providers.xxx] 里配置，不在此处
# OPENAI_API_KEY=

# ---------- 通义千问（可选） ----------
# 获取地址：https://dashscope.console.aliyun.com/
# DASHSCOPE_API_KEY=

# ---------- Kimi / Moonshot（可选） ----------
# 获取地址：https://platform.moonshot.cn/console/api-keys
# MOONSHOT_API_KEY=

# ---------- 智谱 GLM（可选） ----------
# 获取地址：https://open.bigmodel.cn/usercenter/apikeys
# ZHIPUAI_API_KEY=

# ---------- 自定义网关（可选） ----------
# CUSTOM_API_KEY=

# ---------- Ollama（本地模型，无需密钥） ----------
# 只需确保 Ollama 已在 localhost:11434 运行即可，无需在此配置
```

### 3.3 重新启动

```bash
baize
```

看到黑金 Logo 和欢迎信息即启动成功。

### 3.4 Ollama 本地模型（零成本）

不想用云 API？用本地 Ollama：

```bash
# 1. 安装 Ollama：https://ollama.com/download

# 2. 拉取模型
ollama pull qwen2.5:7b

# 3. 启动 Ollama 服务
ollama serve

# 4. 修改 ~/.baize/config.toml
active_provider = "ollama"

# 5. 启动白泽
baize
```

推荐模型：`qwen2.5:7b`（中文强）、`llama3.1:8b`、`deepseek-r1:7b`。

---

## 4. 内置命令

- `/exit`、`/quit`：退出白泽
- `/clear`：清空对话历史、待办、思考记录和工具记录
- `/compact`：手动压缩上下文（对话过长时使用）
- `/commit`：保存当前会话并提交到 Git（若在 Git 仓库内）
- `/lang`：查看当前语言；`/lang en` 切换为英文（支持语言代码或语言名）
- `/skills`：列出所有可用技能
- `/skills reload`：重新加载用户技能目录
- `/unload`：卸载当前激活的技能
- `/show thought`：查看完整思考记录
- `/show tool`：查看工具调用记录
- `/show all`：查看全部会话历史
- `/技能名`：加载指定技能（支持模糊匹配）
- `/privacy`：隐私脱敏控制（`on` / `off` / `strict` / `status` / `rules` / `test` / `clear`）
- `/privacy rule-off <name>`：禁用某条脱敏规则（如 `/privacy rule-off phone_intl`）
- `/privacy rule-on <name>`：重新启用某条规则

---

## 5. 数据接入

白泽通过 **MCP（Model Context Protocol）** 与企业数据分析软件对接，主程序无需任何修改——只要在 `MCP/mcp_config.json` 里登记 server 即可。

### 5.1 数据接入使用示例

配置好 SPSS / SQL 后，可以直接用自然语言驱动：

```text
>>>降旨：用 SPSS 打开 data.sav，告诉我变量列表和样本量

>>>降旨：对 data.sav 做描述性统计，然后跑一个线性回归

>>>降旨：查一下 sales 表里上个月销售额超过 10 万的订单，按客户分组

>>>降旨：把 SPSS 分析结果导出成 CSV，再用 SQL 关联客户主数据
```

### 5.2 SPSS 接入

#### 前置条件

- 本机已安装 IBM SPSS Statistics（版本 20–31，Windows 推荐）
- SPSS 已授权可正常启动

#### 配置步骤

1. **找到 SPSS 安装目录**：默认路径通常是 `C:\Program Files\IBM\SPSS Statistics\` 后面跟版本号（如 31）。

2. **设置环境变量**（可在 `.env` 或系统环境变量中）：

```text
SPSS_INSTALL_PATH=C:\Program Files\IBM\SPSS Statistics\31
```

3. **验证状态**：

```bash
spss-studio-mcp status
```

期望输出：

```text
=== SPSS MCP Capability Status ===
pyreadstat : OK v1.3.6
pandas     : OK v3.0.2
SPSS batch : OK
```

4. **在 `MCP/mcp_config.json` 中登记**：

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

#### 如果 `SPSS batch: NOT FOUND`

说明 `spss-studio-mcp` 没找到 SPSS 引擎，但 `pyreadstat` + `pandas` 正常，此时进入**文件模式**：

- 可读 `.sav`、查看元数据、预览数据、CSV ↔ SAV 转换
- 不能跑统计（t 检验、回归、ANOVA 等）

解决办法：正确设置 `MCP/mcp_config.json` 中的 `SPSS_INSTALL_PATH`，或接受文件模式降级。

### 5.3 SQL 接入

#### 支持的数据库

PostgreSQL、MySQL、MariaDB、SQL Server、Oracle、达梦、人大金仓、TiDB、OceanBase 等（基于 SQLAlchemy 2.0 驱动）。

#### 配置步骤

1. **准备只读数据库账号**（强烈建议）：

```sql
CREATE USER baize_ro WITH PASSWORD 'xxx';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO baize_ro;
```

2. **准备连接字符串**：

- PostgreSQL → `postgresql+psycopg://user:pwd@host:5432/db`
- MySQL → `mysql+pymysql://user:pwd@host:3306/db`
- SQL Server → `mssql+pyodbc://user:pwd@host:1433/db?driver=ODBC+Driver+18+for+SQL+Server`
- Oracle → `oracle+oracledb://user:pwd@host:1521/?service_name=ORCL`

3. **在 `MCP/mcp_config.json` 中登记**：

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

#### 安全护栏（内置）

`atengk-mcp-server-rdbms` 提供多层防护：

- **AST 级 SELECT 守卫**：基于 `sqlglot` 解析语法树，物理拦截 `DELETE/UPDATE/DROP/TRUNCATE` 等写操作。
- **自动 LIMIT 注入**：未指定行数的查询强制追加 `LIMIT 100`，防止全表拉取导致内存溢出。
- **只读默认**：写操作必须通过 `--allow-dml` / `--allow-ddl` 显式授权。
- **SQL 注入拦截**：AST 层拒绝字符串拼接构造的恶意语句。

#### 一次配置多个数据库

如果想同时连多个库，可以注册多个 server：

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

白泽会自动把它们的所有工具合并进 `MATERTOOLS`，LLM 会根据任务自动选择。

---

## 6. 扩展机制

白泽支持四种扩展方式，全部放在当前工作目录下即可生效。

### 6.1 技能（Skills）

在 `./skills/技能名/SKILL.md` 中编写领域知识，AI 遇到复杂任务时会主动加载。

```markdown
---
name: pandas-eda
description: 使用 pandas 进行探索性数据分析的最佳实践
tags: data,python
---

# Pandas EDA 指南

## 核心步骤

1. `df.info()` 查看字段类型和缺失
2. `df.describe()` 统计描述
...
```

也可以在对话中用 `/pandas-eda` 手动加载。

### 6.2 子代理（Subagents）

在 `./subagent/角色名/AGENT.md` 中定义专用子代理，主代理可通过 `agent` 工具委派任务。

```markdown
---
name: code-reviewer
description: 严格的代码审查员
---

你是资深代码审查员。审查时优先关注：

1. 边界条件与异常处理
2. 资源泄漏
3. 并发安全
...
```

### 6.3 钩子（Hooks）

在 `./hooks/` 下放置：

- `PreToolUse-*.sh`
- `PostToolUse-*.sh`
- `Stop-*.sh`

接收 JSON 输入，返回决策：

```bash
#!/bin/bash
# PreToolUse-guard.sh
read -r input
if echo "$input" | grep -q "rm -rf"; then
  echo '{"hookSpecificOutput":{"permissionDecision":"block","permissionDecisionReason":"Deletion prohibited"}}'
fi
```

Python 钩子可直接调用内置 API（见 `Baize.py` 中的 `hook_*` 函数）。

### 6.4 MCP 服务器

在 `./MCP/mcp_config.json` 中配置外部工具服务器：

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

## 7. 目录结构

```text
baize-agent/
├── pyproject.toml              # 打包配置
├── requirements-data.txt       # 数据接入依赖（可选）
├── requirements-data           # 接入依赖
├── README.md
├── tests/                      # 测试（不随包发布）
│   ├── __init__.py
│   ├── test_history.py
│   └── test_skill_loader.py
├── .env.example                # 环境变量示例
├── .gitignore
└── agent/                      # 主包
    ├── logo_*                  # 登录界面 logo
    ├── LOGO和启动交互界面       # 登录界面 logo 图
    ├── __init__.py             # 版本
    ├── Baize.py                # 主程序与 Agent Loop
    ├── config.py               # 多后端配置加载
    ├── ui_theme.py             # CLI 渲染主题
    ├── utils.py                # 通用工具
    ├── logo.txt
    ├── skills/                 # 内置技能
    ├── subagent/               # 内置子代理
    ├── core/                   # 核心逻辑（无副作用，可单测）
    │   ├── __init__.py
    │   ├── history.py          # 会话历史清洗 / token 估算 / 压缩
    │   └── privacy.py          # 隐私脱敏：PII 识别 / 占位符替换 / 可逆还原
    ├── hooks/                  # 内置钩子
    └── MCP/                    # MCP 客户端与配置
        ├── __init__.py
        ├── mcp_client.py       # MCP 客户端
        └── mcp_config.json     # MCP 配置
```

---

## 8. 环境变量参考

### 8.1 通用环境变量

| 变量 | 说明 | 默认值 |
| --- | --- | --- |
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥 | — |
| `DEEPSEEK_BASE_URL` | DeepSeek 接口地址 | `https://api.deepseek.com` |
| `OPENAI_API_KEY` | OpenAI 兼容接口密钥 | — |
| `OPENAI_BASE_URL` | OpenAI 兼容接口地址 | `https://api.openai.com/v1` |
| `OLLAMA_BASE_URL` | Ollama 服务地址 | `http://localhost:11434` |

上述变量写入 `~/.baize/.env` 即可，无需修改 shell 配置文件。

### 8.2 数据分析环境变量

| 变量 | 说明 | 默认值 |
| --- | --- | --- |
| `SPSS_INSTALL_PATH` | IBM SPSS Statistics 安装目录 | —（未设置则降级为文件模式） |
| `DATABASE_URL` | SQL MCP 的数据库连接串 | —（由 MCP server 读取） |

上述变量写入 `MCP/mcp_config.json` 即可。