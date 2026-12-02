# 백택 Baize: 설치, 구성 및 확장 가이드

> 이 문서는 백택 Baize의 설치, 빠른 시작, API 구성, 내장 명령, 데이터 액세스, 확장 메커니즘, 디렉터리 구조 및 환경 변수 참조를 정리한 것입니다.

## 목차

- [1. 설치](#1-설치)
- [2. 빠른 시작](#2-빠른-시작)
- [3. API 구성](#3-api-구성)
- [4. 내장 명령](#4-내장-명령)
- [5. 데이터 액세스](#5-데이터-액세스)
- [6. 확장 메커니즘](#6-확장-메커니즘)
- [7. 디렉터리 구조](#7-디렉터리-구조)
- [8. 환경 변수 참조](#8-환경-변수-참조)

---

## 1. 설치

### 1.1 사전 요구 사항

- Python 3.10+ (`tomllib`은 3.11+에 내장; 3.10에서는 `tomli` 설치 필요)
- pip

### 1.2 소스에서 설치

#### 방법 1: pip로 Git 저장소에서 설치

```bash
pip install https://github.com/Xu123-Bob/Baize.git
```

설치 후 `Win + R`을 누르고 `cmd`를 입력한 뒤 실행합니다.

```bash
baize
```

#### 방법 2: ZIP 다운로드

저장소 페이지에서 `<> Code` → `Download ZIP`을 클릭합니다.

압축을 푼 후 해당 디렉터리로 이동합니다.

```bash
cd 압축-해제-디렉터리
pip install -r requirements.txt
python -m Baize
```

그런 다음 `Win + R`을 누르고 `cmd`를 입력하여 CLI를 열고 `baize`를 입력하면 실행됩니다.

또는 ZIP을 다운로드하고 압축을 푼 후 디렉터리로 이동하여 실행합니다.

```bash
pip install .
```

그런 다음 `Win + R`을 누르고 `cmd`를 입력하여 CLI를 열고 `baize`를 입력하면 실행됩니다.

### 1.3 선택 사항: 데이터 액세스 종속성 설치

백택이 SPSS 또는 SQL 데이터베이스를 구동하도록 하려면 추가로 설치합니다.

```bash
pip install -r requirements-data.txt
```

`requirements-data.txt`에는 다음이 포함됩니다.

- `spss-studio-mcp`: SPSS 통계 분석 MCP 서버 (로컬에 IBM SPSS Statistics 필요)
- `atengk-mcp-server-rdbms`: 범용 관계형 데이터베이스 MCP 서버 (PostgreSQL / MySQL / SQL Server / Oracle / 다몽 등)
- `pyodbc`: SQL Server에 필요한 ODBC Python 바인딩

또는 프로젝트가 `pyproject.toml`로 설치된 경우 extras를 사용할 수 있습니다.

```bash
pip install -e ".[data]"          # 모든 데이터 액세스 종속성 설치
pip install -e ".[spss]"          # SPSS만
pip install -e ".[sql]"           # 범용 SQL만
pip install -e ".[sql-mssql]"     # SQL Server 전용 (pyodbc 포함)
```

> ⚠️ **SQL Server 사용자**: `pyodbc`는 Python 바인딩일 뿐입니다. 시스템 수준에서 Microsoft ODBC Driver 18 for SQL Server도 설치해야 합니다.
>
> ⚠️ **SPSS 사용자**: `spss-studio-mcp`는 MCP 브리지 계층일 뿐입니다. 로컬에 IBM SPSS Statistics(버전 20–31)가 설치되어 있고 라이선스가 활성화되어 있어야 하며, 환경 변수 `SPSS_INSTALL_PATH`가 SPSS 설치 디렉터리를 가리켜야 합니다. 전체 SPSS 분석 기능은 주로 Windows에서 지원됩니다. Linux/macOS에서는 "파일 모드"로 전환되어 `.sav` 파일 읽기, 메타데이터 확인, 데이터 미리보기는 가능하지만 통계 분석은 지원하지 않습니다.

### 1.4 선택 사항: 온라인 배포

#### 1.4.1 Docker 이미지

- Docker Desktop(Windows / macOS) 또는 Docker Engine(Docker CE) — Linux 서버 다운로드
- 다운로드: <https://docs.docker.com/get-started/get-docker/>
- Linux 빠른 설치:

```bash
curl -fsSL https://get.docker.com | sh
sudo systemctl start docker
sudo systemctl enable docker
```

자세한 사용법은 AI 안내에 따르세요.

#### 1.4.2 배포 원칙

- 최소 침습 변경으로 로컬 CLI와 Web 환경을 물리적으로 격리
- CLI와 Web의 API Key, 채팅 기록을 완전히 격리하기 위해 `config.py`에 `BAIZE_HOME` 환경 변수를 도입
- 로컬 Docker 컨테이너화 및 풀스택 개발. 백엔드는 FastAPI 사용. 세션 상태는 `asyncio.to_thread`를 통해 동기 `agent_loop`를 백그라운드 스레드에서 실행. 보안 인증은 REST API와 WebSocket 사용
- Docker 기본 이미지 풀 속도가 느리면 `docker.m.daocloud.io`로 교체 가능
- `docker-compose.yml`로 `baize-config`, `baize-workspace`, `baize-sessions`, `baize-logs` 네 개 데이터 볼륨을 마운트하여 데이터 영속화
- 권장 서버 사양: 2코어 4GB 이상 (2코어 2GB는 빠듯하며 복잡한 Agent 작업 시 OOM 발생 가능)

#### 1.4.3 배포 화면

백택 Web 시작 화면:

<p align="center">
  <img src="image/baize-docker-可部署云端服务器.jpg" alt="백택 Web 시작 화면" width="800" />
</p>

---

## 2. 빠른 시작

### 2.1 최초 실행

```bash
baize
```

최초 실행 시 백택은 두 개의 구성 파일을 자동 생성합니다.

```text
~/.baize/config.toml   # 백엔드 구성 (DeepSeek / OpenAI / Ollama)
~/.baize/.env          # 비밀 키 파일
```

Windows 경로:

```text
C:\Users\사용자이름\.baize\
```

### 2.2 시작 성공

구성 후 다시 시작합니다.

```bash
baize
```

검은색-금색 로고와 환영 메시지가 보이면 시작 성공입니다.

### 2.3 사용 예시

`>>>降旨：` 프롬프트에서 자연어로 요구 사항을 설명합니다.

```text
>>>降旨：用 Python 写一个爬取豆瓣 Top250 的脚本，保存为 CSV

>>>降旨：帮我检查 src/ 下所有 Python 文件的类型错误

>>>降旨：在这个仓库里找一下所有用到 requests 的地方，改成 httpx
```

---

## 3. API 구성

### 3.1 백엔드 선택

`~/.baize/config.toml`을 열고 `active_provider`를 수정합니다(필수).

```toml
# 백택 구성 파일
# active_provider를 수정하여 백엔드 전환
# 선택 값: "deepseek" / "qwen" / "kimi" / "glm" / "openai" / "ollama"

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
name = "Ollama (로컬)"
base_url = "http://localhost:11434/v1"
env_key = ""
model = "qwen2.5:7b"
```

### 3.2 키 입력

`~/.baize/.env`를 편집합니다.

사용할 LLM 앞의 `#`을 제거하고 다른 LLM 앞에 `#`을 추가하여 다른 LLM API 출력을 잠급니다. API Key를 입력한 후 반드시 저장하세요. 저장 후에만 유효합니다.

```env
# ============================================================
# 백택 비밀 키 파일
# ============================================================
# 사용할 백엔드의 키만 입력하고 나머지는 주석으로 유지하세요.
# 변수 이름은 config.toml의 env_key 필드와 일치해야 합니다.
#
# 위치:
#   Linux / macOS: ~/.baize/.env
#   Windows:       C:\Users\사용자이름\.baize\.env
# ============================================================

# ---------- DeepSeek (기본 백엔드) ----------
# 발급: https://platform.deepseek.com/api_keys
DEEPSEEK_API_KEY=

# ---------- OpenAI 또는 임의의 OpenAI 호환 API (선택) ----------
# Groq, Qwen, Moonshot, Zhipu, OpenAI 등에 적용
# 참고: base_url은 config.toml의 [model_providers.xxx]에서 구성합니다. 여기가 아닙니다
# OPENAI_API_KEY=

# ---------- Qwen (선택) ----------
# 발급: https://dashscope.console.aliyun.com/
# DASHSCOPE_API_KEY=

# ---------- Kimi / Moonshot (선택) ----------
# 발급: https://platform.moonshot.cn/console/api-keys
# MOONSHOT_API_KEY=

# ---------- Zhipu GLM (선택) ----------
# 발급: https://open.bigmodel.cn/usercenter/apikeys
# ZHIPUAI_API_KEY=

# ---------- 사용자 정의 게이트웨이 (선택) ----------
# CUSTOM_API_KEY=

# ---------- Ollama (로컬 모델, 키 불필요) ----------
# Ollama가 localhost:11434에서 실행 중이면 됩니다
```

### 3.3 재시작

```bash
baize
```

검은색-금색 로고와 환영 메시지가 보이면 시작 성공입니다.

### 3.4 Ollama 로컬 모델 (제로 비용)

클라우드 API 대신 로컬 Ollama를 사용합니다.

```bash
# 1. Ollama 설치: https://ollama.com/download

# 2. 모델 가져오기
ollama pull qwen2.5:7b

# 3. Ollama 서비스 시작
ollama serve

# 4. ~/.baize/config.toml 수정
active_provider = "ollama"

# 5. 백택 시작
baize
```

권장 모델: `qwen2.5:7b`(중국어 강함), `llama3.1:8b`, `deepseek-r1:7b`.

---

## 4. 내장 명령

- `/exit`, `/quit`: 백택 종료
- `/clear`: 대화 기록, 할 일, 사고 기록, 도구 기록 지우기
- `/compact`: 수동으로 컨텍스트 압축 (대화가 너무 길 때 사용)
- `/commit`: 현재 세션을 저장하고 Git에 커밋 (Git 저장소 내인 경우)
- `/lang`: 현재 언어 표시. `/lang en`으로 영어 전환 (언어 코드 또는 언어 이름 지원)
- `/skills`: 사용 가능한 모든 스킬 나열
- `/skills reload`: 사용자 스킬 디렉터리 다시 로드
- `/unload`: 현재 활성 스킬 언로드
- `/show thought`: 전체 사고 기록 보기
- `/show tool`: 도구 호출 기록 보기
- `/show all`: 전체 세션 기록 보기
- `/스킬명`: 지정 스킬 로드 (퍼지 매칭 지원)
- `/privacy`: 프라이버시 마스킹 제어 (`on` / `off` / `strict` / `status` / `rules` / `test` / `clear`)
- `/privacy rule-off <name>`: 마스킹 규칙 비활성화 (예: `/privacy rule-off phone_intl`)
- `/privacy rule-on <name>`: 규칙 다시 활성화

---

## 5. 데이터 액세스

백택은 **MCP(Model Context Protocol)** 를 통해 기업 데이터 분석 소프트웨어와 연결됩니다. 메인 프로그램은 수정할 필요가 없으며 `MCP/mcp_config.json`에 server를 등록하면 됩니다.

### 5.1 데이터 액세스 사용 예시

SPSS / SQL을 구성한 후 자연어로 직접 구동할 수 있습니다.

```text
>>>降旨：用 SPSS 打开 data.sav，告诉我变量列表和样本量

>>>降旨：对 data.sav 做描述性统计，然后跑一个线性回归

>>>降旨：查一下 sales 表里上个月销售额超过 10 万的订单，按客户分组

>>>降旨：把 SPSS 分析结果导出成 CSV，再用 SQL 关联客户主数据
```

### 5.2 SPSS 연결

#### 사전 조건

- 로컬에 IBM SPSS Statistics 설치됨 (버전 20–31, Windows 권장)
- SPSS 라이선스가 활성화되어 정상 시작 가능

#### 구성 단계

1. **SPSS 설치 디렉터리 찾기**: 기본 경로는 보통 `C:\Program Files\IBM\SPSS Statistics\` 뒤에 버전 번호(예: 31)가 붙습니다.

2. **환경 변수 설정** (`.env` 또는 시스템 환경 변수):

```text
SPSS_INSTALL_PATH=C:\Program Files\IBM\SPSS Statistics\31
```

3. **상태 확인**:

```bash
spss-studio-mcp status
```

예상 출력:

```text
=== SPSS MCP Capability Status ===
pyreadstat : OK v1.3.6
pandas     : OK v3.0.2
SPSS batch : OK
```

4. **`MCP/mcp_config.json`에 등록**:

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

#### `SPSS batch: NOT FOUND`인 경우

`spss-studio-mcp`가 SPSS 엔진을 찾지 못했지만 `pyreadstat` + `pandas`는 정상입니다. 이 경우 **파일 모드**로 전환됩니다.

- `.sav` 읽기, 메타데이터 확인, 데이터 미리보기, CSV ↔ SAV 변환 가능
- 통계 분석(t-test, 회귀, ANOVA 등) 불가

해결 방법: `MCP/mcp_config.json`의 `SPSS_INSTALL_PATH`를 올바르게 설정하거나 파일 모드 전환을 수용합니다.

### 5.3 SQL 연결

#### 지원 데이터베이스

PostgreSQL, MySQL, MariaDB, SQL Server, Oracle, 다몽, 인대금창, TiDB, OceanBase 등 (SQLAlchemy 2.0 드라이버 기반).

#### 구성 단계

1. **읽기 전용 데이터베이스 계정 준비** (강력 권장):

```sql
CREATE USER baize_ro WITH PASSWORD 'xxx';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO baize_ro;
```

2. **연결 문자열 준비**:

- PostgreSQL → `postgresql+psycopg://user:pwd@host:5432/db`
- MySQL → `mysql+pymysql://user:pwd@host:3306/db`
- SQL Server → `mssql+pyodbc://user:pwd@host:1433/db?driver=ODBC+Driver+18+for+SQL+Server`
- Oracle → `oracle+oracledb://user:pwd@host:1521/?service_name=ORCL`

3. **`MCP/mcp_config.json`에 등록**:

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

#### 내장 안전 가드

`atengk-mcp-server-rdbms`는 다층 보호를 제공합니다.

- **AST 수준 SELECT 가드**: `sqlglot`로 구문 트리를 분석하여 `DELETE/UPDATE/DROP/TRUNCATE` 등 쓰기 작업을 물리적으로 차단.
- **자동 LIMIT 주입**: 행 수가 지정되지 않은 쿼리에 `LIMIT 100`을 강제 추가하여 전체 테이블 조회로 인한 메모리 오버플로 방지.
- **기본 읽기 전용**: 쓰기 작업은 `--allow-dml` / `--allow-ddl`로 명시적 허용 필요.
- **SQL 인젝션 차단**: AST 계층에서 문자열 연결로 구성된 악성 문을 거부.

#### 여러 데이터베이스 한 번에 구성

여러 데이터베이스에 연결하려면 여러 server를 등록합니다.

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

백택은 모든 도구를 `MATERTOOLS`에 자동 병합하며, LLM이 작업에 따라 자동 선택합니다.

---

## 6. 확장 메커니즘

백택은 네 가지 확장 방법을 지원합니다. 모두 현재 작업 디렉터리에 두면 적용됩니다.

### 6.1 스킬 (Skills)

`./skills/스킬명/SKILL.md`에 도메인 지식을 작성합니다. AI는 복잡한 작업에서 적극적으로 로드합니다.

```markdown
---
name: pandas-eda
description: pandas를 사용한 탐색적 데이터 분석 모범 사례
tags: data,python
---

# Pandas EDA 가이드

## 핵심 단계

1. `df.info()`로 필드 유형과 결측 확인
2. `df.describe()`로 기술 통계
...
```

대화 중 `/pandas-eda`로 수동 로드할 수도 있습니다.

### 6.2 서브에이전트 (Subagents)

`./subagent/역할명/AGENT.md`에서 전용 서브에이전트를 정의합니다. 메인 에이전트는 `agent` 도구로 작업을 위임할 수 있습니다.

```markdown
---
name: code-reviewer
description: 엄격한 코드 리뷰어
---

당신은 시니어 코드 리뷰어입니다. 리뷰 시 우선순위:

1. 경계 조건과 예외 처리
2. 리소스 누수
3. 동시성 안전
...
```

### 6.3 훅 (Hooks)

`./hooks/` 아래에 배치합니다.

- `PreToolUse-*.sh`
- `PostToolUse-*.sh`
- `Stop-*.sh`

JSON 입력을 받고 결정을 반환합니다.

```bash
#!/bin/bash
# PreToolUse-guard.sh
read -r input
if echo "$input" | grep -q "rm -rf"; then
  echo '{"hookSpecificOutput":{"permissionDecision":"block","permissionDecisionReason":"Deletion prohibited"}}'
fi
```

Python 훅은 내장 API를 직접 호출할 수 있습니다(`Baize.py`의 `hook_*` 함수 참조).

### 6.4 MCP 서버

`./MCP/mcp_config.json`에서 외부 도구 서버를 구성합니다.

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

## 7. 디렉터리 구조

```text
baize-agent/
├── pyproject.toml              # 패키징 구성
├── requirements-data.txt       # 데이터 액세스 종속성 (선택)
├── requirements-data           # 데이터 액세스 종속성
├── README.md
├── tests/                      # 테스트 (패키지에 포함되지 않음)
│   ├── __init__.py
│   ├── test_history.py
│   └── test_skill_loader.py
├── .env.example                # 환경 변수 예시
├── .gitignore
└── agent/                      # 메인 패키지
    ├── logo_*                  # 로그인 화면 로고
    ├── LOGO和启动交互界面       # 로그인 화면 로고 이미지
    ├── __init__.py             # 버전
    ├── Baize.py                # 메인 프로그램 및 Agent Loop
    ├── config.py               # 멀티 백엔드 구성 로딩
    ├── ui_theme.py             # CLI 렌더링 테마
    ├── utils.py                # 범용 유틸리티
    ├── logo.txt
    ├── skills/                 # 내장 스킬
    ├── subagent/               # 내장 서브에이전트
    ├── core/                   # 핵심 로직 (부작용 없음, 단위 테스트 가능)
    │   ├── __init__.py
    │   ├── history.py          # 세션 기록 정리 / token 추정 / 압축
    │   └── privacy.py          # 프라이버시 마스킹: PII 식별 / 플레이스홀더 치환 / 가역 복원
    ├── hooks/                  # 내장 훅
    └── MCP/                    # MCP 클라이언트 및 구성
        ├── __init__.py
        ├── mcp_client.py       # MCP 클라이언트
        └── mcp_config.json     # MCP 구성
```

---

## 8. 환경 변수 참조

### 8.1 일반 환경 변수

| 변수 | 설명 | 기본값 |
| --- | --- | --- |
| `DEEPSEEK_API_KEY` | DeepSeek API 키 | — |
| `DEEPSEEK_BASE_URL` | DeepSeek 엔드포인트 | `https://api.deepseek.com` |
| `OPENAI_API_KEY` | OpenAI 호환 API 키 | — |
| `OPENAI_BASE_URL` | OpenAI 호환 엔드포인트 | `https://api.openai.com/v1` |
| `OLLAMA_BASE_URL` | Ollama 서비스 URL | `http://localhost:11434` |

이 변수들은 `~/.baize/.env`에 작성합니다. 셸 프로필 수정은 필요 없습니다.

### 8.2 데이터 분석 환경 변수

| 변수 | 설명 | 기본값 |
| --- | --- | --- |
| `SPSS_INSTALL_PATH` | IBM SPSS Statistics 설치 디렉터리 | — (미설정 시 파일 모드로 전환) |
| `DATABASE_URL` | SQL MCP의 데이터베이스 연결 문자열 | — (MCP 서버가 읽음) |

이 변수들은 `MCP/mcp_config.json`에 작성합니다.