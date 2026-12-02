# Baize: руководство по установке, настройке и расширению

> В этом документе собраны сведения об установке Baize, быстром старте, настройке API, встроенных командах, доступе к данным, механизмах расширения, структуре каталогов и справочнике переменных окружения.

## Содержание

- [1. Установка](#1-установка)
- [2. Быстрый старт](#2-быстрый-старт)
- [3. Настройка API](#3-настройка-api)
- [4. Встроенные команды](#4-встроенные-команды)
- [5. Доступ к данным](#5-доступ-к-данным)
- [6. Механизмы расширения](#6-механизмы-расширения)
- [7. Структура каталогов](#7-структура-каталогов)
- [8. Справочник переменных окружения](#8-справочник-переменных-окружения)

---

## 1. Установка

### 1.1 Требования

- Python 3.10+ (`tomllib` встроен в 3.11+; для 3.10 установите `tomli`)
- pip

### 1.2 Установка из исходного кода

#### Вариант 1: установка из Git-репозитория через pip

```bash
pip install https://github.com/Xu123-Bob/Baize.git
```

После установки нажмите `Win + R`, введите `cmd` и выполните:

```bash
baize
```

#### Вариант 2: скачать ZIP

На странице репозитория нажмите `<> Code` → `Download ZIP`.

После распаковки перейдите в каталог:

```bash
cd распакованный-каталог
pip install -r requirements.txt
python -m Baize
```

Затем нажмите `Win + R`, введите `cmd`, откройте CLI и введите `baize` для запуска.

Либо после скачивания и распаковки ZIP перейдите в каталог и выполните:

```bash
pip install .
```

Затем нажмите `Win + R`, введите `cmd`, откройте CLI и введите `baize` для запуска.

### 1.3 Необязательно: установка зависимостей доступа к данным

Если вы хотите, чтобы Baize управлял SPSS или базами данных SQL, установите:

```bash
pip install -r requirements-data.txt
```

`requirements-data.txt` содержит:

- `spss-studio-mcp`: MCP-сервер статистического анализа SPSS (требуется локально установленный IBM SPSS Statistics)
- `atengk-mcp-server-rdbms`: универсальный MCP-сервер реляционных баз данных (PostgreSQL / MySQL / SQL Server / Oracle / DM и др.)
- `pyodbc`: привязка Python ODBC, необходимая для SQL Server

Или, если проект установлен через `pyproject.toml`, используйте extras:

```bash
pip install -e ".[data]"          # Установить все зависимости доступа к данным
pip install -e ".[spss]"          # Только SPSS
pip install -e ".[sql]"           # Только универсальный SQL
pip install -e ".[sql-mssql]"     # Только SQL Server (включая pyodbc)
```

> ⚠️ **Пользователям SQL Server**: `pyodbc` — это только привязка Python. На уровне системы также требуется Microsoft ODBC Driver 18 for SQL Server.
>
> ⚠️ **Пользователям SPSS**: `spss-studio-mcp` — это только мост MCP. Локально должен быть установлен и лицензирован IBM SPSS Statistics (версия 20–31), а переменная окружения `SPSS_INSTALL_PATH` должна указывать на каталог установки SPSS. Полный анализ SPSS в основном поддерживается в Windows. В Linux/macOS Baize может перейти в «файловый режим» (чтение файлов `.sav`, просмотр метаданных, предварительный просмотр данных, но без статистического анализа).

### 1.4 Необязательно: онлайн-развёртывание

#### 1.4.1 Docker-образ

- Скачайте Docker Desktop (Windows / macOS) или Docker Engine (Docker CE) для Linux-сервера
- Скачать: <https://docs.docker.com/get-started/get-docker/>
- Быстрая установка в Linux:

```bash
curl -fsSL https://get.docker.com | sh
sudo systemctl start docker
sudo systemctl enable docker
```

Подробные инструкции см. в рекомендациях ИИ.

#### 1.4.2 Принципы развёртывания

- Минимально инвазивные изменения физически изолируют локальный CLI и веб-среду
- API-ключи и история чатов CLI и Web полностью изолированы с помощью переменной окружения `BAIZE_HOME` в `config.py`
- Контейнеризация Docker и full-stack разработка: бэкенд использует FastAPI; состояние сессии выполняет синхронный `agent_loop` в фоновом потоке через `asyncio.to_thread`; аутентификация безопасности использует REST API и WebSocket
- Если базовые образы Docker скачиваются медленно, замените на `docker.m.daocloud.io`
- `docker-compose.yml` монтирует четыре тома данных: `baize-config`, `baize-workspace`, `baize-sessions`, `baize-logs`
- Рекомендуемая конфигурация сервера: 2 ядра и 4 ГБ ОЗУ или выше (2 ядра и 2 ГБ — на пределе; сложные задачи Agent могут вызвать OOM)

#### 1.4.3 Скриншот развёртывания

Интерфейс запуска Baize Web:

<p align="center">
  <img src="image/baize-docker-可部署云端服务器.jpg" alt="Интерфейс запуска Baize Web" width="800" />
</p>

---

## 2. Быстрый старт

### 2.1 Первый запуск

```bash
baize
```

При первом запуске Baize автоматически создаёт два файла конфигурации:

```text
~/.baize/config.toml   # Конфигурация бэкенда (DeepSeek / OpenAI / Ollama)
~/.baize/.env          # Файл секретных ключей
```

Путь в Windows:

```text
C:\Users\ваше-имя-пользователя\.baize\
```

### 2.2 Успешный запуск

После настройки перезапустите:

```bash
baize
```

Если вы видите чёрно-золотой логотип и приветственное сообщение, запуск успешен.

### 2.3 Примеры использования

В приглашении `>>>降旨：` опишите запрос на естественном языке:

```text
>>>降旨：用 Python 写一个爬取豆瓣 Top250 的脚本，保存为 CSV

>>>降旨：帮我检查 src/ 下所有 Python 文件的类型错误

>>>降旨：在这个仓库里找一下所有用到 requests 的地方，改成 httpx
```

---

## 3. Настройка API

### 3.1 Выбор бэкенда

Откройте `~/.baize/config.toml` и измените `active_provider` (обязательно):

```toml
# Файл конфигурации Baize
# Измените active_provider для переключения бэкенда
# Значения: "deepseek" / "qwen" / "kimi" / "glm" / "openai" / "ollama"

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
name = "Ollama (локально)"
base_url = "http://localhost:11434/v1"
env_key = ""
model = "qwen2.5:7b"
```

### 3.2 Ввод ключей

Отредактируйте `~/.baize/.env`.

Чтобы использовать определённый LLM, удалите ведущий `#` у него и добавьте `#` перед остальными, чтобы заблокировать вывод их API. Введите API Key и сохраните. Он вступит в силу только после сохранения:

```env
# ============================================================
# Файл секретных ключей Baize
# ============================================================
# Заполните только ключ нужного бэкенда; остальные оставьте закомментированными.
# Имена переменных должны совпадать с env_key в config.toml.
#
# Расположение:
#   Linux / macOS: ~/.baize/.env
#   Windows:       C:\Users\ваше-имя-пользователя\.baize\.env
# ============================================================

# ---------- DeepSeek (бэкенд по умолчанию) ----------
# Получить ключ: https://platform.deepseek.com/api_keys
DEEPSEEK_API_KEY=

# ---------- OpenAI или любой OpenAI-совместимый API (необязательно) ----------
# Подходит для Groq, Qwen, Moonshot, Zhipu, OpenAI и др.
# Примечание: base_url настраивается в [model_providers.xxx] в config.toml, не здесь
# OPENAI_API_KEY=

# ---------- Qwen (необязательно) ----------
# Получить ключ: https://dashscope.console.aliyun.com/
# DASHSCOPE_API_KEY=

# ---------- Kimi / Moonshot (необязательно) ----------
# Получить ключ: https://platform.moonshot.cn/console/api-keys
# MOONSHOT_API_KEY=

# ---------- Zhipu GLM (необязательно) ----------
# Получить ключ: https://open.bigmodel.cn/usercenter/apikeys
# ZHIPUAI_API_KEY=

# ---------- Пользовательский шлюз (необязательно) ----------
# CUSTOM_API_KEY=

# ---------- Ollama (локальная модель, ключ не требуется) ----------
# Достаточно, чтобы Ollama работал на localhost:11434
```

### 3.3 Перезапуск

```bash
baize
```

Если вы видите чёрно-золотой логотип и приветственное сообщение, запуск успешен.

### 3.4 Локальная модель Ollama (без затрат)

Используйте локальный Ollama вместо облачных API:

```bash
# 1. Установить Ollama: https://ollama.com/download

# 2. Загрузить модель
ollama pull qwen2.5:7b

# 3. Запустить сервис Ollama
ollama serve

# 4. Изменить ~/.baize/config.toml
active_provider = "ollama"

# 5. Запустить Baize
baize
```

Рекомендуемые модели: `qwen2.5:7b` (сильный китайский), `llama3.1:8b`, `deepseek-r1:7b`.

---

## 4. Встроенные команды

- `/exit`, `/quit`: выйти из Baize
- `/clear`: очистить историю чата, задачи, мысли и записи инструментов
- `/compact`: вручную сжать контекст (используйте, когда разговор слишком длинный)
- `/commit`: сохранить текущую сессию и закоммитить в Git (если внутри Git-репозитория)
- `/lang`: показать текущий язык; `/lang en` переключает на английский (поддерживается код или название языка)
- `/skills`: список всех доступных навыков
- `/skills reload`: перезагрузить каталог пользовательских навыков
- `/unload`: выгрузить текущий активный навык
- `/show thought`: показать полные записи мыслей
- `/show tool`: показать записи вызовов инструментов
- `/show all`: показать всю историю сессии
- `/имя-навыка`: загрузить указанный навык (поддерживается нечёткое сопоставление)
- `/privacy`: управление маскированием приватности (`on` / `off` / `strict` / `status` / `rules` / `test` / `clear`)
- `/privacy rule-off <name>`: отключить правило маскирования (например, `/privacy rule-off phone_intl`)
- `/privacy rule-on <name>`: снова включить правило

---

## 5. Доступ к данным

Baize подключается к корпоративному программному обеспечению для анализа данных через **MCP (Model Context Protocol)**. Основная программа не требует изменений — достаточно зарегистрировать сервер в `MCP/mcp_config.json`.

### 5.1 Примеры использования доступа к данным

После настройки SPSS / SQL ими можно управлять на естественном языке:

```text
>>>降旨：用 SPSS 打开 data.sav，告诉我变量列表和样本量

>>>降旨：对 data.sav 做描述性统计，然后跑一个线性回归

>>>降旨：查一下 sales 表里上个月销售额超过 10 万的订单，按客户分组

>>>降旨：把 SPSS 分析结果导出成 CSV，再用 SQL 关联客户主数据
```

### 5.2 Подключение SPSS

#### Предварительные условия

- Локально установлен IBM SPSS Statistics (версия 20–31; рекомендуется Windows)
- SPSS лицензирован и нормально запускается

#### Шаги настройки

1. **Найдите каталог установки SPSS**: путь по умолчанию обычно `C:\Program Files\IBM\SPSS Statistics\` с номером версии (например, 31).

2. **Задайте переменную окружения** (в `.env` или системных переменных):

```text
SPSS_INSTALL_PATH=C:\Program Files\IBM\SPSS Statistics\31
```

3. **Проверьте состояние**:

```bash
spss-studio-mcp status
```

Ожидаемый вывод:

```text
=== SPSS MCP Capability Status ===
pyreadstat : OK v1.3.6
pandas     : OK v3.0.2
SPSS batch : OK
```

4. **Зарегистрируйте в `MCP/mcp_config.json`**:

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

#### Если появилось `SPSS batch: NOT FOUND`

Это означает, что `spss-studio-mcp` не нашёл движок SPSS, но `pyreadstat` + `pandas` работают. Baize переходит в **файловый режим**:

- Можно читать `.sav`, просматривать метаданные, предварительно просматривать данные, конвертировать CSV ↔ SAV
- Нельзя выполнять статистику (t-тест, регрессия, ANOVA и т. д.)

Решение: правильно задайте `SPSS_INSTALL_PATH` в `MCP/mcp_config.json` или примите переход в файловый режим.

### 5.3 Подключение SQL

#### Поддерживаемые базы данных

PostgreSQL, MySQL, MariaDB, SQL Server, Oracle, DM, Kingbase, TiDB, OceanBase и др. (на основе драйверов SQLAlchemy 2.0).

#### Шаги настройки

1. **Подготовьте учётную запись базы данных только для чтения** (настоятельно рекомендуется):

```sql
CREATE USER baize_ro WITH PASSWORD 'xxx';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO baize_ro;
```

2. **Подготовьте строку подключения**:

- PostgreSQL → `postgresql+psycopg://user:pwd@host:5432/db`
- MySQL → `mysql+pymysql://user:pwd@host:3306/db`
- SQL Server → `mssql+pyodbc://user:pwd@host:1433/db?driver=ODBC+Driver+18+for+SQL+Server`
- Oracle → `oracle+oracledb://user:pwd@host:1521/?service_name=ORCL`

3. **Зарегистрируйте в `MCP/mcp_config.json`**:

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

#### Встроенные средства защиты

`atengk-mcp-server-rdbms` обеспечивает несколько уровней защиты:

- **Защита SELECT на уровне AST**: использует `sqlglot` для разбора синтаксического дерева и физически блокирует операции записи `DELETE/UPDATE/DROP/TRUNCATE`.
- **Автоматическое добавление LIMIT**: запросы без ограничения строк принудительно получают `LIMIT 100`, предотвращая переполнение памяти при полном чтении таблицы.
- **Только чтение по умолчанию**: операции записи должны быть явно разрешены через `--allow-dml` / `--allow-ddl`.
- **Блокировка SQL-инъекций**: уровень AST отклоняет вредоносные инструкции, построенные конкатенацией строк.

#### Настройка нескольких баз данных одновременно

Чтобы подключить несколько баз данных, зарегистрируйте несколько серверов:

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

Baize автоматически объединяет все их инструменты в `MATERTOOLS`, и LLM выбирает их в зависимости от задачи.

---

## 6. Механизмы расширения

Baize поддерживает четыре способа расширения. Разместите их в текущем рабочем каталоге, чтобы они вступили в силу.

### 6.1 Навыки (Skills)

Опишите предметные знания в `./skills/имя-навыка/SKILL.md`; ИИ будет проактивно загружать их для сложных задач.

```markdown
---
name: pandas-eda
description: Лучшие практики исследовательского анализа данных с pandas
tags: data,python
---

# Руководство по Pandas EDA

## Основные шаги

1. `df.info()` для просмотра типов полей и пропусков
2. `df.describe()` для описательной статистики
...
```

Также можно загрузить вручную командой `/pandas-eda`.

### 6.2 Субагенты (Subagents)

Определите специализированных субагентов в `./subagent/имя-роли/AGENT.md`; главный агент может делегировать задачи через инструмент `agent`.

```markdown
---
name: code-reviewer
description: Строгий ревьюер кода
---

Вы — старший ревьюер кода. При ревью в первую очередь обращайте внимание на:

1. Граничные условия и обработку исключений
2. Утечки ресурсов
3. Безопасность при конкурентности
...
```

### 6.3 Хуки (Hooks)

Разместите в `./hooks/`:

- `PreToolUse-*.sh`
- `PostToolUse-*.sh`
- `Stop-*.sh`

Они получают JSON на входе и возвращают решение:

```bash
#!/bin/bash
# PreToolUse-guard.sh
read -r input
if echo "$input" | grep -q "rm -rf"; then
  echo '{"hookSpecificOutput":{"permissionDecision":"block","permissionDecisionReason":"Deletion prohibited"}}'
fi
```

Python-хуки могут напрямую вызывать встроенные API (см. функции `hook_*` в `Baize.py`).

### 6.4 MCP-серверы

Настройте внешние серверы инструментов в `./MCP/mcp_config.json`:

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

## 7. Структура каталогов

```text
baize-agent/
├── pyproject.toml              # Конфигурация упаковки
├── requirements-data.txt       # Зависимости доступа к данным (необязательно)
├── requirements-data           # Зависимости доступа к данным
├── README.md
├── tests/                      # Тесты (не входят в пакет)
│   ├── __init__.py
│   ├── test_history.py
│   └── test_skill_loader.py
├── .env.example                # Пример переменных окружения
├── .gitignore
└── agent/                      # Основной пакет
    ├── logo_*                  # Логотипы интерфейса входа
    ├── LOGO和启动交互界面       # Изображения логотипа интерфейса запуска
    ├── __init__.py             # Версия
    ├── Baize.py                # Основная программа и Agent Loop
    ├── config.py               # Загрузка конфигурации нескольких бэкендов
    ├── ui_theme.py             # Тема отрисовки CLI
    ├── utils.py                # Общие утилиты
    ├── logo.txt
    ├── skills/                 # Встроенные навыки
    ├── subagent/               # Встроенные субагенты
    ├── core/                   # Основная логика (без побочных эффектов, покрывается юнит-тестами)
    │   ├── __init__.py
    │   ├── history.py          # Очистка истории / оценка токенов / сжатие
    │   └── privacy.py          # Маскирование приватности: обнаружение PII / замена плейсхолдерами / обратимое восстановление
    ├── hooks/                  # Встроенные хуки
    └── MCP/                    # MCP-клиент и конфигурация
        ├── __init__.py
        ├── mcp_client.py       # MCP-клиент
        └── mcp_config.json     # Конфигурация MCP
```

---

## 8. Справочник переменных окружения

### 8.1 Общие переменные окружения

| Переменная | Описание | По умолчанию |
| --- | --- | --- |
| `DEEPSEEK_API_KEY` | API-ключ DeepSeek | — |
| `DEEPSEEK_BASE_URL` | Эндпоинт DeepSeek | `https://api.deepseek.com` |
| `OPENAI_API_KEY` | API-ключ OpenAI-совместимого сервиса | — |
| `OPENAI_BASE_URL` | OpenAI-совместимый эндпоинт | `https://api.openai.com/v1` |
| `OLLAMA_BASE_URL` | URL сервиса Ollama | `http://localhost:11434` |

Запишите эти переменные в `~/.baize/.env`; изменять профиль shell не нужно.

### 8.2 Переменные окружения для анализа данных

| Переменная | Описание | По умолчанию |
| --- | --- | --- |
| `SPSS_INSTALL_PATH` | Каталог установки IBM SPSS Statistics | — (если не задано, файловый режим) |
| `DATABASE_URL` | Строка подключения к базе данных для SQL MCP | — (читается MCP-сервером) |

Запишите эти переменные в `MCP/mcp_config.json`.