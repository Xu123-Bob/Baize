# 白澤 Baize：インストール・設定・拡張ガイド

> 本書は、白澤 Baize のインストール、クイックスタート、API 設定、組み込みコマンド、データアクセス、拡張メカニズム、ディレクトリ構造、環境変数リファレンスをまとめたものです。

## 目次

- [1. インストール](#1-インストール)
- [2. クイックスタート](#2-クイックスタート)
- [3. API 設定](#3-api-設定)
- [4. 組み込みコマンド](#4-組み込みコマンド)
- [5. データアクセス](#5-データアクセス)
- [6. 拡張メカニズム](#6-拡張メカニズム)
- [7. ディレクトリ構造](#7-ディレクトリ構造)
- [8. 環境変数リファレンス](#8-環境変数リファレンス)

---

## 1. インストール

### 1.1 前提条件

- Python 3.10+（`tomllib` は 3.11+ で標準搭載。3.10 では `tomli` をインストール）
- pip

### 1.2 ソースからインストール

#### 方法 1：pip で Git リポジトリからインストール

```bash
pip install https://github.com/Xu123-Bob/Baize.git
```

インストール後、`Win + R` を押して `cmd` と入力し、以下を実行します。

```bash
baize
```

#### 方法 2：ZIP をダウンロード

リポジトリページで `<> Code` → `Download ZIP` をクリックします。

解凍後、ディレクトリに移動します。

```bash
cd 解凍後のディレクトリ
pip install -r requirements.txt
python -m Baize
```

その後、`Win + R` を押して `cmd` と入力し、CLI を開いて `baize` と入力すると実行できます。

または、ZIP をダウンロード・解凍後にディレクトリへ移動し、以下を実行します。

```bash
pip install .
```

その後、`Win + R` を押して `cmd` と入力し、CLI を開いて `baize` と入力すると実行できます。

### 1.3 任意：データアクセス依存関係のインストール

白澤に SPSS や SQL データベースを操作させたい場合、以下を追加インストールします。

```bash
pip install -r requirements-data.txt
```

`requirements-data.txt` には以下が含まれます。

- `spss-studio-mcp`：SPSS 統計分析 MCP サーバー（ローカルに IBM SPSS Statistics が必要）
- `atengk-mcp-server-rdbms`：汎用リレーショナルデータベース MCP サーバー（PostgreSQL / MySQL / SQL Server / Oracle / 達夢など）
- `pyodbc`：SQL Server に必要な ODBC Python バインディング

または、`pyproject.toml` でインストール済みの場合、extras を利用できます。

```bash
pip install -e ".[data]"          # データアクセス依存関係を一括インストール
pip install -e ".[spss]"          # SPSS のみ
pip install -e ".[sql]"           # 汎用 SQL のみ
pip install -e ".[sql-mssql]"     # SQL Server 専用（pyodbc を含む）
```

> ⚠️ **SQL Server ユーザーへ**：`pyodbc` は Python バインディングのみです。システム側に Microsoft ODBC Driver 18 for SQL Server も必要です。
>
> ⚠️ **SPSS ユーザーへ**：`spss-studio-mcp` は MCP ブリッジ層のみです。ローカルに IBM SPSS Statistics（バージョン 20–31）がインストールされ、ライセンス認証済みである必要があります。また、環境変数 `SPSS_INSTALL_PATH` を SPSS インストールディレクトリに設定してください。完全な SPSS 分析機能は主に Windows でサポートされます。Linux/macOS では「ファイルモード」に降格し、`.sav` ファイルの読み取り、メタデータ確認、データプレビューは可能ですが、統計分析はできません。

### 1.4 任意：オンライン展開

#### 1.4.1 Docker イメージ

- Docker Desktop（Windows / macOS）または Docker Engine（Docker CE）— Linux サーバーをダウンロード
- ダウンロード：<https://docs.docker.com/get-started/get-docker/>
- Linux での簡単インストール：

```bash
curl -fsSL https://get.docker.com | sh
sudo systemctl start docker
sudo systemctl enable docker
```

詳細な使用方法は AI の案内に従ってください。

#### 1.4.2 展開原則

- 最小侵襲の変更で、ローカル CLI と Web 環境を物理的に分離
- CLI と Web の API Key、チャット履歴を完全分離。`config.py` に `BAIZE_HOME` 環境変数を導入
- ローカル Docker コンテナ化とフルスタック開発。バックエンドは FastAPI を採用。セッション状態は `asyncio.to_thread` により同期 `agent_loop` をバックグラウンドスレッドで実行。セキュリティ認証は REST API と WebSocket を採用
- Docker ベースイメージの取得が遅い場合、`docker.m.daocloud.io` に置き換え可能
- `docker-compose.yml` で `baize-config`、`baize-workspace`、`baize-sessions`、`baize-logs` の 4 データボリュームをマウントし、データを永続化
- 推奨サーバー構成：2 コア 4GB 以上（2 コア 2GB はギリギリ。Agent の複雑タスクで OOM になりやすい）

#### 1.4.3 展開画面

白澤 Web 起動画面：

<p align="center">
  <img src="image/baize-docker-可部署云端服务器.jpg" alt="白澤 Web 起動画面" width="800" />
</p>

---

## 2. クイックスタート

### 2.1 初回実行

```bash
baize
```

初回実行時、白澤は 2 つの設定ファイルを自動生成します。

```text
~/.baize/config.toml   # バックエンド設定（DeepSeek / OpenAI / Ollama）
~/.baize/.env          # 秘密鍵ファイル
```

Windows のパス：

```text
C:\Users\ユーザー名\.baize\
```

### 2.2 起動成功

設定後、再起動します。

```bash
baize
```

黒金のロゴとウェルカムメッセージが表示されれば起動成功です。

### 2.3 使用例

`>>>降旨：` プロンプトで自然言語で要求を記述します。

```text
>>>降旨：用 Python 写一个爬取豆瓣 Top250 的脚本，保存为 CSV

>>>降旨：帮我检查 src/ 下所有 Python 文件的类型错误

>>>降旨：在这个仓库里找一下所有用到 requests 的地方，改成 httpx
```

---

## 3. API 設定

### 3.1 バックエンドの選択

`~/.baize/config.toml` を開き、`active_provider` を変更します（必須）。

```toml
# 白澤設定ファイル
# active_provider を変更してバックエンドを切り替え
# 選択肢："deepseek" / "qwen" / "kimi" / "glm" / "openai" / "ollama"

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
name = "Ollama (ローカル)"
base_url = "http://localhost:11434/v1"
env_key = ""
model = "qwen2.5:7b"
```

### 3.2 キーの入力

`~/.baize/.env` を編集します。

使用する LLM の先頭の `#` を削除し、他の LLM の先頭に `#` を追加して、他の LLM API 出力をロックします。API Key を入力したら必ず保存してください。保存後にのみ有効になります。

```env
# ============================================================
# 白澤秘密鍵ファイル
# ============================================================
# 使用するバックエンドのキーのみ入力し、他はコメントのままにしてください。
# 変数名は config.toml の env_key フィールドと一致させる必要があります。
#
# 場所：
#   Linux / macOS: ~/.baize/.env
#   Windows:       C:\Users\ユーザー名\.baize\.env
# ============================================================

# ---------- DeepSeek（デフォルトバックエンド） ----------
# 取得先：https://platform.deepseek.com/api_keys
DEEPSEEK_API_KEY=

# ---------- OpenAI または任意の OpenAI 互換 API（任意） ----------
# Groq、Qwen、Moonshot、Zhipu、OpenAI などに適用
# 注意：base_url は config.toml の [model_providers.xxx] で設定します。ここではありません
# OPENAI_API_KEY=

# ---------- Qwen（任意） ----------
# 取得先：https://dashscope.console.aliyun.com/
# DASHSCOPE_API_KEY=

# ---------- Kimi / Moonshot（任意） ----------
# 取得先：https://platform.moonshot.cn/console/api-keys
# MOONSHOT_API_KEY=

# ---------- Zhipu GLM（任意） ----------
# 取得先：https://open.bigmodel.cn/usercenter/apikeys
# ZHIPUAI_API_KEY=

# ---------- カスタムゲートウェイ（任意） ----------
# CUSTOM_API_KEY=

# ---------- Ollama（ローカルモデル、キー不要） ----------
# Ollama が localhost:11434 で実行中であれば OK
```

### 3.3 再起動

```bash
baize
```

黒金のロゴとウェルカムメッセージが表示されれば起動成功です。

### 3.4 Ollama ローカルモデル（ゼロコスト）

クラウド API を使わず、ローカル Ollama を利用します。

```bash
# 1. Ollama をインストール：https://ollama.com/download

# 2. モデルを取得
ollama pull qwen2.5:7b

# 3. Ollama サービスを起動
ollama serve

# 4. ~/.baize/config.toml を変更
active_provider = "ollama"

# 5. 白澤を起動
baize
```

推奨モデル：`qwen2.5:7b`（中国語に強い）、`llama3.1:8b`、`deepseek-r1:7b`。

---

## 4. 組み込みコマンド

- `/exit`、`/quit`：白澤を終了
- `/clear`：会話履歴、ToDo、思考記録、ツール記録をクリア
- `/compact`：手動でコンテキストを圧縮（会話が長すぎる場合）
- `/commit`：現在のセッションを保存し Git にコミット（Git リポジトリ内の場合）
- `/lang`：現在の言語を表示。`/lang en` で英語に切り替え（言語コードまたは言語名をサポート）
- `/skills`：利用可能なすべてのスキルを一覧表示
- `/skills reload`：ユーザースキルディレクトリを再読み込み
- `/unload`：現在アクティブなスキルをアンロード
- `/show thought`：完全な思考記録を表示
- `/show tool`：ツール呼び出し記録を表示
- `/show all`：すべてのセッション履歴を表示
- `/スキル名`：指定スキルを読み込み（あいまい一致対応）
- `/privacy`：プライバシー秘匿化制御（`on` / `off` / `strict` / `status` / `rules` / `test` / `clear`）
- `/privacy rule-off <name>`：秘匿化ルールを無効化（例：`/privacy rule-off phone_intl`）
- `/privacy rule-on <name>`：ルールを再度有効化

---

## 5. データアクセス

白澤は **MCP（Model Context Protocol）** を介して企業データ分析ソフトウェアと接続します。メインプログラムの変更は不要で、`MCP/mcp_config.json` に server を登録するだけです。

### 5.1 データアクセス使用例

SPSS / SQL を設定した後、自然言語で直接操作できます。

```text
>>>降旨：用 SPSS 打开 data.sav，告诉我变量列表和样本量

>>>降旨：对 data.sav 做描述性统计，然后跑一个线性回归

>>>降旨：查一下 sales 表里上个月销售额超过 10 万的订单，按客户分组

>>>降旨：把 SPSS 分析结果导出成 CSV，再用 SQL 关联客户主数据
```

### 5.2 SPSS 接続

#### 前提条件

- ローカルに IBM SPSS Statistics がインストール済み（バージョン 20–31、Windows 推奨）
- SPSS がライセンス認証済みで正常起動できること

#### 設定手順

1. **SPSS インストールディレクトリを確認**：既定では `C:\Program Files\IBM\SPSS Statistics\` の後にバージョン番号（例：31）が付きます。

2. **環境変数を設定**（`.env` またはシステム環境変数）：

```text
SPSS_INSTALL_PATH=C:\Program Files\IBM\SPSS Statistics\31
```

3. **状態を確認**：

```bash
spss-studio-mcp status
```

期待される出力：

```text
=== SPSS MCP Capability Status ===
pyreadstat : OK v1.3.6
pandas     : OK v3.0.2
SPSS batch : OK
```

4. **`MCP/mcp_config.json` に登録**：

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

#### `SPSS batch: NOT FOUND` の場合

`spss-studio-mcp` が SPSS エンジンを見つけられませんが、`pyreadstat` + `pandas` は正常です。この場合 **ファイルモード** になります。

- `.sav` の読み取り、メタデータ確認、データプレビュー、CSV ↔ SAV 変換が可能
- 統計分析（t 検定、回帰、ANOVA など）は不可

解決策：`MCP/mcp_config.json` の `SPSS_INSTALL_PATH` を正しく設定するか、ファイルモードへの降格を受け入れます。

### 5.3 SQL 接続

#### 対応データベース

PostgreSQL、MySQL、MariaDB、SQL Server、Oracle、達夢、人大金倉、TiDB、OceanBase など（SQLAlchemy 2.0 ドライバーベース）。

#### 設定手順

1. **読み取り専用データベースアカウントを準備**（強く推奨）：

```sql
CREATE USER baize_ro WITH PASSWORD 'xxx';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO baize_ro;
```

2. **接続文字列を準備**：

- PostgreSQL → `postgresql+psycopg://user:pwd@host:5432/db`
- MySQL → `mysql+pymysql://user:pwd@host:3306/db`
- SQL Server → `mssql+pyodbc://user:pwd@host:1433/db?driver=ODBC+Driver+18+for+SQL+Server`
- Oracle → `oracle+oracledb://user:pwd@host:1521/?service_name=ORCL`

3. **`MCP/mcp_config.json` に登録**：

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

#### 安全ガード（内蔵）

`atengk-mcp-server-rdbms` は多層防御を提供します。

- **AST レベルの SELECT ガード**：`sqlglot` で構文木を解析し、`DELETE/UPDATE/DROP/TRUNCATE` などの書き込み操作を物理的にブロック。
- **自動 LIMIT 注入**：行数未指定のクエリに `LIMIT 100` を強制追加し、全表取得によるメモリ不足を防止。
- **デフォルト読み取り専用**：書き込み操作は `--allow-dml` / `--allow-ddl` で明示的に許可が必要。
- **SQL インジェクション遮断**：AST 層で文字列連結による悪意ある文を拒否。

#### 複数データベースを一度に設定

複数のデータベースに接続するには、複数の server を登録します。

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
}
```

白澤はすべてのツールを `MATERTOOLS` に自動統合し、LLM がタスクに応じて自動選択します。

---

## 6. 拡張メカニズム

白澤は 4 つの拡張方法をサポートします。現在の作業ディレクトリに配置すると有効になります。

### 6.1 スキル（Skills）

`./skills/スキル名/SKILL.md` にドメイン知識を記述します。AI は複雑なタスクで主動的に読み込みます。

```markdown
---
name: pandas-eda
description: pandas による探索的データ分析のベストプラクティス
tags: data,python
---

# Pandas EDA ガイド

## 主要ステップ

1. `df.info()` でフィールド型と欠損を確認
2. `df.describe()` で記述統計
...
```

会話中に `/pandas-eda` で手動読み込みもできます。

### 6.2 サブエージェント（Subagents）

`./subagent/ロール名/AGENT.md` で専用サブエージェントを定義します。メインエージェントは `agent` ツールでタスクを委任できます。

```markdown
---
name: code-reviewer
description: 厳格なコードレビュアー
---

あなたはシニアコードレビュアーです。レビューでは以下を優先してください。

1. 境界条件と例外処理
2. リソースリーク
3. 並行安全性
...
```

### 6.3 フック（Hooks）

`./hooks/` に配置します。

- `PreToolUse-*.sh`
- `PostToolUse-*.sh`
- `Stop-*.sh`

JSON 入力を受け取り、判断を返します。

```bash
#!/bin/bash
# PreToolUse-guard.sh
read -r input
if echo "$input" | grep -q "rm -rf"; then
  echo '{"hookSpecificOutput":{"permissionDecision":"block","permissionDecisionReason":"Deletion prohibited"}}'
fi
```

Python フックは組み込み API を直接呼び出せます（`Baize.py` の `hook_*` 関数を参照）。

### 6.4 MCP サーバー

`./MCP/mcp_config.json` で外部ツールサーバーを設定します。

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

## 7. ディレクトリ構造

```text
baize-agent/
├── pyproject.toml              # パッケージ設定
├── requirements-data.txt       # データアクセス依存関係（任意）
├── requirements-data           # データアクセス依存関係
├── README.md
├── tests/                      # テスト（パッケージには含まれない）
│   ├── __init__.py
│   ├── test_history.py
│   └── test_skill_loader.py
├── .env.example                # 環境変数例
├── .gitignore
└── agent/                      # メインパッケージ
    ├── logo_*                  # ログイン画面ロゴ
    ├── LOGO和启动交互界面       # ログイン画面ロゴ画像
    ├── __init__.py             # バージョン
    ├── Baize.py                # メインプログラムと Agent Loop
    ├── config.py               # マルチバックエンド設定読み込み
    ├── ui_theme.py             # CLI レンダリングテーマ
    ├── utils.py                # 汎用ユーティリティ
    ├── logo.txt
    ├── skills/                 # 組み込みスキル
    ├── subagent/               # 組み込みサブエージェント
    ├── core/                   # コアロジック（副作用なし、単体テスト可能）
    │   ├── __init__.py
    │   ├── history.py          # セッション履歴クリーニング / token 推定 / 圧縮
    │   └── privacy.py          # プライバシー秘匿化：PII 識別 / プレースホルダー置換 / 可逆復元
    ├── hooks/                  # 組み込みフック
    └── MCP/                    # MCP クライアントと設定
        ├── __init__.py
        ├── mcp_client.py       # MCP クライアント
        └── mcp_config.json     # MCP 設定
```

---

## 8. 環境変数リファレンス

### 8.1 一般環境変数

| 変数 | 説明 | デフォルト |
| --- | --- | --- |
| `DEEPSEEK_API_KEY` | DeepSeek API キー | — |
| `DEEPSEEK_BASE_URL` | DeepSeek エンドポイント | `https://api.deepseek.com` |
| `OPENAI_API_KEY` | OpenAI 互換 API キー | — |
| `OPENAI_BASE_URL` | OpenAI 互換エンドポイント | `https://api.openai.com/v1` |
| `OLLAMA_BASE_URL` | Ollama サービス URL | `http://localhost:11434` |

これらの変数は `~/.baize/.env` に記述します。シェル設定ファイルの変更は不要です。

### 8.2 データ分析環境変数

| 変数 | 説明 | デフォルト |
| --- | --- | --- |
| `SPSS_INSTALL_PATH` | IBM SPSS Statistics インストールディレクトリ | —（未設定時はファイルモードに降格） |
| `DATABASE_URL` | SQL MCP のデータベース接続文字列 | —（MCP サーバーが読み取る） |

これらの変数は `MCP/mcp_config.json` に記述します。