<div align="center">

<img src="image/logopage03.png" alt="白澤 Baize ロゴ" width="320" />

# 白泽 Baize Agent

**知ることはすべて語り、秘密は固く守る**

<p align="center">
  <a href="https://atomgit.com/Com_Xu/Baize">
    <img src="https://atomgit.com/Com_Xu/Baize/star/new_badge.svg" alt="AtomGit">
  </a>
  &nbsp;&nbsp;
  <a href="https://trendshift.io/repositories/233391?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-233391" target="_blank" rel="noopener noreferrer">
    <img src="https://trendshift.io/api/badge/trendshift/repositories/233391/daily?language=JavaScript" alt="Xu123-Bob%2FBaize | Trendshift" width="250" height="55"/>
  </a>
  &nbsp;&nbsp;
  <a href="https://get.microsoft.com/installer/download/9PMVVH25R7XN?referrer=appbadge" target="_self" >
	  <img src="https://get.microsoft.com/images/en-us%20dark.svg" width="200"/>
  </a>
</p>

<p align="center">
  <a href="https://github.com/Xu123-Bob/Baize/stargazers">
    <img src="https://img.shields.io/github/stars/Xu123-Bob/Baize?style=flat-square&logo=github" alt="GitHub stars">
  </a>
  <a href="https://github.com/Xu123-Bob/Baize/forks">
    <img src="https://img.shields.io/github/forks/Xu123-Bob/Baize?style=flat-square&logo=github" alt="GitHub forks">
  </a>
  <a href="https://github.com/Xu123-Bob/Baize/blob/main/LICENSE">
    <img src="https://img.shields.io/github/license/Xu123-Bob/Baize?style=flat-square" alt="License">
  </a>
  <a href="https://github.com/Xu123-Bob/Baize/releases">
    <img src="https://img.shields.io/github/v/release/Xu123-Bob/Baize?style=flat-square&logo=github&label=Release&include_prereleases" alt="GitHub release">
  </a>
  <a href="https://www.python.org/downloads/">
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  </a>
  <a href="image/抖音.png">
    <img src="https://img.shields.io/badge/Douyin-スキャンしてフォロー-FE2C55?style=flat-square&logo=douyin&logoColor=white" alt="Douyin">
  </a>
</p>

<p align="center">
  <a href="README.cn.md">简体中文</a> |
  <a href="README.en.md">English</a> |
  <a href="README.ja.md">日本語</a> |
  <a href="README.ko.md">한국어</a> |
  <a href="README.es.md">Español</a> |
  <a href="README.fr.md">Français</a> |
  <a href="README.ru.md">Русский</a>
</p>

</div>

----------

中国の神獣をモチーフにした VibeCoding 向けセキュリティアシスタント。

**オープンソースのCoding Agentであり、強力なプライバシー保護とプロジェクト監査機能を備え、複数のバックエンド（DeepSeek / OpenAI互換 / 智谱（Zhipu） / 通义（Tongyi） / Kimi / ローカルOllama）をサポートし、ツール呼び出し、スキル読み込み、サブエージェントへの委任、コンテキスト圧縮、セキュアサンドボックス、多言語対話などの完全な機能を備えています。**

**現在、製品は Microsoft Store に掲載されています。**

----------

# 端末側プライバシー保護
- **双方向可逆プライバシー保護**：機密情報は LLM に送信される前にプレースホルダーへ置換され、応答後に自動復元されます。ユーザーには透過的で、履歴・ツール引数・最終回答は原文のまま表示されますが、LLM が見るのは `«PZ_PHONE_a3f8b2c1d4e5f6a7»` のような**ランダムで推測不可能なプレースホルダー**だけです。
- **ディスク書き込み時の全面マスキング**：セッションファイル、圧縮トランスクリプト、監査ログは書き込み前に自動マスキングされます（デフォルト有効）。ディスク上に平文 PII は残りません。
- **インジェクション耐性**：プレースホルダーは 64 ビット暗号学的ランダムトークンを使用し、列挙・偽造・リプレイできません。セッション切替後、古いプレースホルダーは即座に無効になります。
- **複数の有効化方法**：コマンドラインで自然言語を入力するか、より正確な `/privacy` コマンドを使用できます。
- **エージェントのローカル化**：リモートデータベースはなく、完全にローカルで動作し、ユーザー情報を収集しません。

# プロジェクト監査機能
- **Function Callingのトレース追跡**：デスクトップ版のBaize Agentは、ツール実行中にFunction Callingの実行トレースを表示し、開発者が理解・学習・プロセス追跡を行えるようにします。
- **コードと開発タスクの自動監査**：コード生成と修正におけるすべての`class`、`def`、関数ロジック、環境設定などを正確に特定して説明します。*開発者のプロジェクトレビュー、責任範囲の明確化、後期メンテナンスを支援します*。
- **監査レポートの2つの提示形式**：監査後の最終結果は`.docx`と`.md`形式でタスク作業ディレクトリに保存されます。
- **2つの有効化方法**：コードと開発タスクの終了後、自動的に`review.py`を呼び出してコードを監査します。また、コマンド`/review`で手動実行することもできます。
- **Agent行動トレース追跡**：ターミナルセッションは`.baize_session`を生成し、そこにAgentセッショントレースとログファイルが含まれます。デスクトップ版のJSON形式のAgentセッショントレースは`.baize_desktop_sessions`フォルダに保存されます。

# 特徴
- **複数バックエンド対応**：DeepSeek、任意の OpenAI 互換 API（GLM / Qwen / Kimi / OpenAI）、ローカル Ollama をワンクリックで切替。
- **ゼロ設定起動**：初回実行時に設定ファイルを自動生成。ユーザーはキーを一度入力するだけ。
- **プライバシーマスキング**：LLM 送信前に **30+ 種類**の機密情報（電話番号、メール、身分証、パスポート、銀行カード、国際番号、API Key、JWT、DB 接続文字列、MAC アドレスなど）を自動識別・マスキングし、応答後に復元。**ディスク書き込み時も同様にマスキング**し、平文を残しません。標準 / 厳格の 2 モードを自然言語または `/privacy` で切替可能。
- **多言語インタラクション**：中/英/日/韓/西/仏/独/露/アラビア語の 9 言語。`English` や `/lang ja` と言うだけで、AI はその言語で思考・応答します。
- **完全なツールチェーン**：bash 実行、ファイル読み書き編集、glob/grep 検索、Web 検索・取得、バックグラウンドタスク、タスク・ToDo 管理。
- **スキルシステム（Skills）**：必要に応じて領域知識（SKILL.md）を読み込み、特定シーンで AI をより専門的にします。
- **サブエージェント（Subagents）**：複雑なタスクを独立コンテキストのサブエージェントへ委任し、メインセッションの汚染を回避。
- **フック（Hooks）**：Python または Shell フック。ツール呼び出し前後のインターセプト、監査ログ、自動フォーマット、テストゲートをサポート。
- **MCP プロトコル**：Model Context Protocol 経由で外部ツールサーバー（GitHub、Filesystem など）に接続。
- **コンテキスト圧縮**：2 段階圧縮（ツール結果の切り詰め + LLM 要約）で超長会話をサポート。
- **安全サンドボックス**：コマンドホワイトリスト、パス脱出検出、危険コマンド遮断、機密ファイル保護、スクリプトインジェクション遮断。
- **黒金テーマ端末**：中国語幅に自動適応、コードハイライト、Diff 着色、思考折りたたみ。
- **デスクトップ版を直接ダウンロード**：Baize Agent デスクトップ版は Microsoft Store に掲載され、直接ダウンロード可能。
- **コード開発プロジェクト監査**：コード開発プロジェクトの終了後にプロジェクト監査レポートを自動生成し、開発者の後期メンテナンス、責任範囲の明確化、プロジェクトレビューを支援します。

# 製品紹介
静的サイト：https://baize-agent-website.pages.dev/

# インストール・設定・拡張ガイド
<a href="Baize-Installation-Configuration-and-Extension-Guide.ja.md">インストール・設定・拡張ガイド</a>

# インタラクティブなインタフェースを示します
<div align="center">
白澤 デスクトップ版起動画面--01
</div>

<p align="center">
  <img src="image/clipage11.png" alt="白澤 デスクトップ版起動画面" width="800" />
</p>

<div align="center">
白澤 デスクトップ版起動画面--02
</div>

<p align="center">
  <img src="image/clipage12.png" alt="白澤 デスクトップ版起動画面" width="800" />
</p>

<div align="center">
白澤 デスクトップ版の実行画面--01
</div>

<p align="center">
  <img src="image/clipage08.jpg" alt="白澤 デスクトップ版の実行画面" width="800" />
</p>

<div align="center">
白澤 端末起動画面
</div>

<p align="center">
  <img src="image/clipage01.jpg" alt="白澤 端末起動画面" width="800" />
</p>

# Function Callingの軌跡追跡
<div align="center">
Function Callingの軌跡追跡--01
</div>

<p align="center">
  <img src="image/clipage07.jpg" alt="Function Callingの軌跡追跡" width="800" />
</p>


# 多言語インタラクション（ターミナル）
白澤は**9 言語**をサポートします：中文、English、日本語、한국어、Español、Français、deutsch、русский、العربية。

切替方法は 2 つあります。

## 方法 1：直接話す（自動検出）
白澤は入力言語を自動認識して切替します：
```
>>> 降旨：Hello, help me write a Python script
[系统] 已检测到输入语言为 English，白泽已切换为 English 交互。
（白泽用英文回复）

>>> 降旨：日本語で答えてください
[系统] 已检测到输入语言为 日本語，白泽已切换为 日本語 交互。
（白泽用日文回复）
```

## 方法 2：手動コマンド
```
>>> 降旨：/lang                # 查看当前语言和可用列表
[系统] 当前语言：中文 (zh)
[系统] 可用语言：
    zh    中文 ←
    en    English
    ja    日本語
    ko    한국어
    es    Español
    fr    Français

>>> 降旨：/lang English        # 用语言名切换
>>> 降旨：/lang ja             # 用语言代码切换
>>> 降旨：/lang 西班牙语        # 中文名也可以
```
**言語名 / 言語コード / 中国語名 / 原語名**の 4 通りをサポート。英語へ切替える場合、`English`、`en`、`英语`、`英文` のいずれでも可能です。

# セキュリティ設計（核心）
白澤はデフォルトで以下のセキュリティ機構を有効にします：
- **コマンドホワイトリスト**：ls、cat、grep、git、python3 など一般的なコマンドのみ許可。
- **パス脱出検出**：すべてのファイル操作を現在の作業ディレクトリと /tmp 内に制限。
- **危険コマンド遮断**：rm -rf /、fork bomb、curl | sh、git push --force などを遮断。
- **機密ファイル保護**：.env、.ssh/、id_rsa、*.pem などの変更を禁止。
- **スクリプトインジェクション遮断**：python -c "os.system(...)" のようなバイパスを検出。
- **プロセス資源制限**：Linux/macOS で CPU、メモリ、プロセス数を制限。
- **プライバシーマスキング（双方向可逆）**：送信時に PII をランダムプレースホルダーへ置換し、受信時に復元。ディスク書き込み時は独立してマスキング。
- **プレースホルダー注入耐性**：64 ビット暗号学的ランダムトークン + 入力側中和 + セッション分離。
- **監査ログマスキング**：`hook_audit_log` は書き込み前にマスキング + 切り詰め + 失敗時は書き込み拒否。
信頼済みプロジェクトで制限を緩和する場合、Baize.py の ALLOWED_COMMANDS と FORBIDDEN_PATH_PATTERNS を変更してください。

# プライバシーマスキング（核心）
白澤は**双方向可逆 + ディスク書き込みマスキング**のプライバシー保護を内蔵し、入力からディスクまでの全経路をカバーします：
- **送信**：LLM へ送る前に PII を推測不可能なプレースホルダーへ置換。
- **受信**：LLM 応答内のプレースホルダーを原文へ復元。
- **ディスク書き込み**：セッションファイル、圧縮トランスクリプト、監査ログは書き込み前に**独立してマスキング**され、平文を残しません。
**デフォルト無効**。必要時に有効化します。

## 有効化方法 2 つ
### 方法 1：自然言語
```
>>>降旨：开启隐私脱敏
[系统] 隐私脱敏已开启（标准模式）。

>>>降旨：开启严格脱敏
[系统] 隐私脱敏已开启（严格模式）。

>>>降旨：关闭隐私保护
[系统] 隐私脱敏已关闭。
```

### 方法 2：スラッシュコマンド
- `/privacy on` 標準モードを有効化
- `/privacy strict` 厳格モードを有効化
- `/privacy off` 無効化
- `/privacy status` 状態、セッション ID、ルール数、LRU/TTL 統計を表示
- `/privacy rules` 全ルール（有効状態含む）を一覧表示
- `/privacy rule-off <name>` ルールを無効化
- `/privacy rule-on  <name>` ルールを再有効化
- `/privacy test <text>` マスキング効果をテスト
- `/privacy clear` プレースホルダーマッピングを消去し、**セッション ID をローテーション**

## 2 段階モード
**標準**：中国大陸携帯番号、身分証番号、銀行カード番号（Luhn チェック）、メール、IPv4/IPv6、OpenAI/Anthropic/GitHub/AWS API Key、Bearer Token、秘密鍵ブロック、パスワードフィールド、URL 認証情報。

**厳格**：標準モード全部 + 中国語氏名、QQ 番号、WeChat ID、中国大陸ナンバープレート。

## 動作原理
```
ユーザー入力（実 PII を含む）→ messages は原文を保存

    ↓  sanitize_messages()

LLM へ送るのは [[PHONE_1]]、[[EMAIL_1]]

    ↓  LLM 応答

返却されたプレースホルダー → restore_message()
```
原文へ復元 → ディスク書き込み / 表示 / ツール実行。
- **プライバシーマスキング（双方向可逆）**：送信時に PII をランダムプレースホルダーへ置換し、受信時に復元。ディスク書き込み時は独立してマスキング。
- **プレースホルダー注入耐性**：64 ビット暗号学的ランダムトークン + 入力側中和 + セッション分離。
- **監査ログマスキング**：`hook_audit_log` は書き込み前にマスキング + 切り詰め + 失敗時は書き込み拒否。

## ツール引数のスマート分類
**マスキングされる**（純テキスト引数で、実際の実行に参加しない）：
- `todo`、`ask_user_question`、`task_create`、`task_update`

**マスキングされない**（パス/コマンド/URL が実際に使用される）：
- `run_read` / `run_write` / `run_edit` / `run_glob` / `run_grep`（パスを IO に使用）
- `run_bash` / `background_run`（コマンドを実行）
- `run_webfetch` / `web_search`（URL を実際にネットワークへ送信）
- `set_workspace`（パスを `chdir` に使用）
- `load_skills`（スキル名は列挙）
- `agent`（サブエージェントコンテキストは独立してマスキング）
- `mcp_*`（意味不明のため保守的に処理）

**ディスク書き込み時はすべてマスキング**（ディスク内容は再実行されないため、安全性優先）。

## ディスク書き込みマスキング
**デフォルト有効**で、メモリ内マスキングとは独立。`/privacy off`（メモリ内マスキングなし）でも、ディスク書き込みは少なくとも標準ルールでマスキングされます。

**主な特徴**：
- ディスク書き込みマスキングは**独立した一回限りのマッピングテーブル**を使用。ディスク上のプレースホルダーは**復元不可**（マッピングテーブルは破棄）。
- ディスク書き込みマスキング失敗時は**平文書き込みを拒否**（ダウングレード・サイレントスキップなし）。
- 旧版セッションファイルに平文がある場合、初回保存時に自動マスキングして書き換え。

**無効化方法**（非推奨）：`Baize.py` の `PERSIST_REDACT_ENABLED = False` を変更。

## 例
```
>>>降旨：/privacy test 我的手机号 13812345678，邮箱 a@b.com
原文：我的手机号 13812345678，邮箱 a@b.com
脱敏：我的手机号 [[PHONE_1]]，邮箱 [[EMAIL_1]]
还原：我的手机号 13812345678，邮箱 a@b.com

>>>降旨：/privacy status
[隐私脱敏]
当前模式 : 标准模式 (standard)
会话 ID : 7d2f5e91
启用规则数 : 34 / 41
活跃占位符 : 2
映射容量 : 2 / 2000
TTL : 86400 秒
LRU 淘汰 : 0
TTL 淘汰 : 0
脱敏调用次数: 3
还原调用次数: 3

>>>降旨：/privacy rules
[隐私脱敏规则清单] 共 41 条
【标准+严格】
[✓] phone_cn 中国大陆手机号 (standard,strict)
[✓] id_card_cn 中国大陆身份证号 (standard,strict)
[✓] jwt JWT Token (standard,strict)
...
【仅严格】
[✓] name_cn 中文姓名 (strict)
[✓] address_cn 中文详细地址 (strict)
...
用法：
/privacy rule-off <name> 禁用某条规则
/privacy rule-on <name> 重新启用
```

### テスト例
<div align="center">
デスクトップ版のプライバシー機能の有効化と設定 -- 01
</div>

<p align="center">
  <img src="image/privary04.png" alt="デスクトップ版のプライバシー機能の有効化と設定" width="800" />
</p>

<div align="center">
デスクトップ版のプライバシー機能の有効化と設定 -- 02
</div>

<p align="center">
  <img src="image/privary05.png" alt="デスクトップ版のプライバシー機能の有効化と設定" width="800" />
</p>

<div align="center">
终端隐私保护测试
</div>

<p align="center">
  <img src="image/privary06.jpg" alt="端末プライバシー保護テスト" width="800" />
</p>

# ❓ よくある質問
- **Q：ターミナルの使い方が分かりません。**
**A：Microsoft Store からデスクトップ版をダウンロードできます。Baize Agent を検索して入手してください。**

- Q：API キーはどこに設定しますか？
A：`~/.baize/.env` です。プロジェクトルートの `.env` ではありません。

- Q：バックエンドを変更したら再インストールが必要ですか？
A：不要です。`~/.baize/config.toml` の `active_provider` を変更してください。

- Q：ローカル Ollama にキーは必要ですか？
A：不要です。`active_provider = "ollama"` を選び、`env_key` を空にしてください。

- Q：作業ディレクトリを切り替えるには？
A：会話中で「/path/to/project に切り替えて」と言うと、白澤が `set_workspace` ツールを呼び出します。

- Q：コンテキストが長すぎるとどうなりますか？
A：白澤は自動で 2 段階圧縮します。まず古いツール結果を切り詰め、次に LLM に要約を依頼します。手動で `/compact` も可能です。

- Q：ファイルを誤削除しませんか？
A：デフォルトのコマンドホワイトリストが `rm -rf /` などの危険操作を遮断します。ファイル書き込み前には Diff を表示し確認を求めます。

- Q：白澤を SPSS に接続するには？
A：1. `pip install -r requirements-data.txt` を実行；2. 環境変数 `SPSS_INSTALL_PATH` を SPSS インストールディレクトリに設定；3. `MCP/mcp_config.json` で spss server を有効化。詳細は「データ接続（SPSS / SQL）」章を参照。

- Q：`SPSS batch: NOT FOUND` はどうすれば？
A：SPSS エンジンが見つからない意味です。`SPSS_INSTALL_PATH` が `stats.exe` を含むディレクトリを正しく指しているか確認してください。`.sav` ファイルのみ処理する場合はこの警告を無視できます（ファイルモードに降格）。

- Q：SQL データベース接続に追加で必要なものは？
A：Python 層では `atengk-mcp-server-rdbms` をインストール（`pip install` で自動完了）。**SQL Server ユーザーはシステム層で Microsoft ODBC Driver 18 も必要**で、これは pip ではインストールできません。

- Q：白澤がデータベースデータを誤削除しませんか？
A：しません。SQL MCP はデフォルトで SELECT のみ許可し、AST 構文木レベルですべての書き込み操作を遮断します。さらに白澤専用の**読み取り専用データベースアカウント**を作成することを強く推奨します。

- Q：SPSS 分析結果のデータが LLM に漏れませんか？
A：プライバシーマスキング（`/privacy on`）を有効にすると、ツール返却結果は LLM 送信前に電話番号、メール、身分証などの PII が自動マスキングされます。**ただし、読み取り専用 DB アカウント + データサンプリング**（必要フィールドのみ照会）も併用してリスクを下げることを推奨します。

- Q：SPSS/SQL 追加後、毎回の会話が遅くなり token も増えるのはなぜ？
A：MCP server が公開するツール定義が毎ラウンド LLM に送信されるためです。SPSS は 60+ ツールで約 6000–12000 token の固定オーバーヘッドが増えます。常用ワークフローで SPSS を使わない場合、`enabled` を `false` にして必要時のみ有効化してください。

<pre>
██████╗  █████╗ ██╗███████╗███████╗
██████║ ██╔══██╗██║╚══███╔╝██╔════╝
██╔══██╗███████║██║  ███╔╝ █████╗  
██╔══██║██╔══██║██║ ███╔╝  ██╔══╝  
██████╔╝██║  ██║██║███████╗███████╗
██████╔╝██║  ██║██║███████╗███████║
╚═════╝ ╚═╝  ╚═╝╚═╝╚══════╝╚══════╝
╚═════╝ ╚═╝  ╚═╝╚═╝╚══════╝╚══════╝
</pre>

# 🤝 コントリビューション
Issue と PR を歓迎します。PR 提出前に CONTRIBUTOR.md を読んでください。

**Thank you for every Contributor to Submit PR**
- Github Contributor：
[@wangyipeng0724](https://github.com/wangyipeng0724)

[![Contributors](https://contrib.rocks/image?repo=Xu123-Bob/Baize&v=2)](https://github.com/Xu123-Bob/Baize/graphs/contributors)

# ライセンス
MIT License

# 謝辞
- 本プロジェクトは中国の AtomGit でホストされています：https://atomgit.com/Com_Xu/Baize
- AtomGit が本プロジェクトを G-star インキュベーションプロジェクトに含めたことに感謝します。
- PR 貢献者、Douyin フォロワー、フォローしてくれる学生の皆さんに感謝します。
- Claude Code、Codex など優れた AI Coding ツールに着想を得ました。
- DeepSeek、OpenAI SDK、MCP を基盤に構築されています。
- Vibe Coding の道を共に歩むすべての開発者に感謝します。

# ☕ スポンサー
白澤が役に立つなら、スポンサーを歓迎します。個人開発には多くの時間がかかります。スポンサーは製品更新スケジュールを変更しません。ご支援ありがとうございます！
<p align="center">
  <img src="image/support.jpg" alt="WeChat QR コード" width="200" />
</p>

# お問い合わせ
- **白澤に興味がある方、オープンソース協力に参加したい方は、以下の方法でご連絡ください。**
- **現在、求職中です。私の能力がニーズに合う場合、ぜひ一緒に働きたいです。**

<p align="center">
  <img src="image/weixin.jpg" alt="WeChat QR コード" width="200" />
</p>

<p align="center">WeChat QR コードをスキャンし、Baize オープンソース協力または企業採用と明記してください</p>

<p align="center">
  <img src="image/抖音.png" alt="Douyin QR コード" width="200" />
</p>

<p align="center">Douyin QR コードをスキャンしてフォロー</p>

