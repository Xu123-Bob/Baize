<div align="center">

<img src="image/logopage03.png" alt="Baize 로고" width="320" />

# 白泽 Baize Agent

**아는 것은 모두 말하고, 비밀은 철저히 지킨다**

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
    <img src="https://img.shields.io/badge/Douyin-스캔하여%20팔로우-FE2C55?style=flat-square&logo=douyin&logoColor=white" alt="Douyin">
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

중국 신수에서 영감을 받은 VibeCoding 보안 어시스턴트.

**오픈 소스 Coding Agent로, 강력한 개인정보 보호 및 프로젝트 감사 기능을 갖추고 있으며, 여러 백엔드(DeepSeek / OpenAI 호환 / 智谱(Zhipu) / 通义(Tongyi) / Kimi / 로컬 Ollama)를 지원하고, 도구 호출, 스킬 로딩, 하위 에이전트 위임, 컨텍스트 압축, 보안 샌드박스, 다국어 상호작용 등 완전한 기능을 제공합니다.**

**현재 제품은 Microsoft Store에 등록되어 있습니다.**

----------

# 온디바이스 프라이버시 보호
- **양방향 가역 프라이버시 보호**：민감 정보가 LLM으로 전송되기 전에 플레이스홀더로 대체되고, 응답 후 자동 복원됩니다. 사용자에게는 투명하게 동작하여 히스토리, 도구 매개변수, 최종 답변은 원문으로 표시되지만 LLM은 `«PZ_PHONE_a3f8b2c1d4e5f6a7»` 같은 **무작위로 추측 불가능한 플레이스홀더**만 봅니다.
- **디스크 기록 시 전면 마스킹**：세션 파일, 압축 트랜스크립트, 감사 로그는 기록 전 자동 마스킹됩니다(기본 활성화). 디스크에 평문 PII가 남지 않습니다.
- **인젝션 저항**：플레이스홀더는 64비트 암호학적 랜덤 토큰을 사용하여 열거, 위조, 재전송이 불가능합니다. 세션 전환 후 이전 플레이스홀더는 즉시 무효화됩니다.
- **다양한 활성화 방법**：명령줄에서 자연어를 입력하거나 더 정확한 `/privacy` 명령을 사용할 수 있습니다.
- **에이전트 로컬화**：원격 데이터베이스가 없고 완전히 로컬에서 실행되며 사용자 정보를 수집하지 않습니다.

# 프로젝트 감사 기능
- **Function Calling 추적**: 데스크톱 버전 Baize Agent는 도구 실행 과정에서 Function Calling의 실행 추적을 표시하여 개발자가 이해하고 학습하며 과정을 추적할 수 있도록 합니다.
- **코드 및 개발 작업 자동 감사**: 코드 생성 및 수정의 모든 `class`, `def`, 함수 로직, 환경 설정 등을 정확하게 찾아 설명합니다. *개발자의 프로젝트 검토, 책임 구분, 향후 유지보수를 지원합니다*.
- **두 가지 감사 보고서 형식**: 감사 후 최종 결과는 `.docx` 및 `.md` 형식으로 작업 디렉터리에 저장됩니다.
- **두 가지 활성화 방법**: 코드 및 개발 작업이 끝난 후 `review.py`를 자동으로 호출하여 코드를 감사합니다. `/review` 명령으로 수동 실행할 수도 있습니다.
- **Agent 행동 추적**: 터미널 세션은 `.baize_session`을 생성하며, 여기에는 Agent 세션 추적과 로그 파일이 포함됩니다. 데스크톱 JSON 형식의 Agent 세션 추적은 `.baize_desktop_sessions` 폴더에 저장됩니다.

# 특징
- **다중 백엔드 지원**：DeepSeek, 모든 OpenAI 호환 API(GLM / Qwen / Kimi / OpenAI), 로컬 Ollama를 원클릭 전환.
- **제로 구성 시작**：첫 실행 시 설정 파일 자동 생성. 사용자는 키를 한 번만 입력하면 됩니다.
- **프라이버시 마스킹**：LLM 전송 전 **30+ 유형**의 민감 정보(휴대폰 번호, 이메일, 신분증, 여권, 은행 카드, 국제 번호, API Key, JWT, DB 연결 문자열, MAC 주소 등)를 자동 식별·마스킹하고 응답 후 복원합니다. **디스크 기록 시에도 동일하게 마스킹**하여 평문을 남기지 않습니다. 표준/엄격 2단계 모드를 자연어 또는 `/privacy`로 전환 가능.
- **다국어 상호작용**：중/영/일/한/서/프/독/러/아랍어 9개 언어. `English` 또는 `/lang ja`라고 말하면 AI가 해당 언어로 사고하고 답변합니다.
- **완전한 도구 체인**：bash 실행, 파일 읽기/쓰기/편집, glob/grep 검색, 웹 검색·가져오기, 백그라운드 작업, 작업 및 할 일 관리.
- **스킬 시스템(Skills)**：필요 시 도메인 지식(SKILL.md)을 로드하여 특정 시나리오에서 AI를 더 전문적으로 만듭니다.
- **서브에이전트(Subagents)**：복잡한 작업을 독립 컨텍스트의 서브에이전트에 위임하여 메인 세션 오염을 방지.
- **훅(Hooks)**：Python 또는 Shell 훅. 도구 호출 전후 가로채기, 감사 로그, 자동 포맷, 테스트 게이트 지원.
- **MCP 프로토콜**：Model Context Protocol을 통해 외부 도구 서버(GitHub, Filesystem 등)에 연결.
- **컨텍스트 압축**：2단계 압축(도구 결과 절단 + LLM 요약)으로 초장문 대화 지원.
- **보안 샌드박스**：명령 화이트리스트, 경로 탈출 탐지, 위험 명령 차단, 민감 파일 보호, 스크립트 인젝션 차단.
- **블랙골드 테마 터미널**：중국어 폭 자동 적응, 코드 하이라이트, Diff 색상, 사고 접기.
- **데스크톱 버전 직접 다운로드**：Baize Agent 데스크톱 버전은 Microsoft Store에 등록되어 바로 다운로드 가능.
- **코드 개발 프로젝트 감사**: 코드 개발 프로젝트 종료 후 프로젝트 감사 보고서를 자동으로 생성하여 개발자의 향후 유지보수, 책임 구분, 프로젝트 검토를 지원합니다.

# 제품 소개
정적 웹사이트：https://baize-agent-website.pages.dev/

# 설치·설정·확장 가이드
<a href="Baize-Installation-Configuration-and-Extension-Guide.ko.md">설치·설정·확장 가이드</a>

# 인터페이스디스플레이
<div align="center">
백택 데스크톱 버전 시작 화면--01
</div>

<p align="center">
  <img src="image/clipage11.png" alt="백택 데스크톱 버전 시작 화면" width="800" />
</p>

<div align="center">
백택 데스크톱 버전 시작 화면--02
</div>

<p align="center">
  <img src="image/clipage12.png" alt="백택 데스크톱 버전 시작 화면" width="800" />
</p>

<div align="center">
백저 데스크톱 버전 실행 화면--01
</div>

<p align="center">
  <img src="image/clipage08.jpg" alt="백저 데스크톱 버전 실행 화면" width="800" />
</p>

<div align="center">
바이저 터미널 시작 화면
</div>

<p align="center">
  <img src="image/clipage01.jpg" alt="바이저 터미널 시작 화면" width="800" />
</p>

# Function Calling 추적
<div align="center">
Function Calling 추적--01
</div>

<p align="center">
  <img src="image/clipage07.jpg" alt="Function Calling 추적" width="800" />
</p>

# 다국어 상호작용(터미널)
Baize는 **9개 언어**를 지원합니다：中文, English, 日本語, 한국어, Español, Français, deutsch, русский, العربية.

전환 방법은 두 가지입니다.

## 방법 1：직접 말하기(자동 감지)
Baize는 입력 언어를 자동 인식하여 전환합니다:
```
>>> 降旨：Hello, help me write a Python script
[系统] 已检测到输入语言为 English，白泽已切换为 English 交互。
（白泽用英文回复）

>>> 降旨：日本語で答えてください
[系统] 已检测到输入语言为 日本語，白泽已切换为 日本語 交互。
（白泽用日文回复）
```

## 방법 2：수동 명령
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
**언어 이름 / 언어 코드 / 중국어 이름 / 원어 이름** 네 가지를 지원합니다. 영어로 전환할 때 `English`, `en`, `英语`, `英文` 중 아무거나 사용 가능합니다.

# 보안 설계(핵심)
Baize는 기본적으로 다음 보안 메커니즘을 활성화합니다:
- **명령 화이트리스트**：ls, cat, grep, git, python3 등 일반 명령만 허용.
- **경로 탈출 탐지**：모든 파일 작업을 현재 작업 디렉터리와 /tmp 내로 제한.
- **위험 명령 차단**：rm -rf /, fork bomb, curl | sh, git push --force 등 패턴 차단.
- **민감 파일 보호**：.env, .ssh/, id_rsa, *.pem 등 수정 금지.
- **스크립트 인젝션 차단**：python -c "os.system(...)" 같은 우회 탐지.
- **프로세스 자원 제한**：Linux/macOS에서 CPU, 메모리, 프로세스 수 제한.
- **프라이버시 마스킹(양방향 가역)**：전송 시 PII를 랜덤 플레이스홀더로 대체하고 수신 시 복원. 디스크 기록 시 독립 마스킹.
- **플레이스홀더 인젝션 저항**：64비트 암호학적 랜덤 토큰 + 입력 측 중화 + 세션 격리.
- **감사 로그 마스킹**：`hook_audit_log`는 기록 전 마스킹 + 절단 + 실패 시 기록 거부.
신뢰된 프로젝트에서 제한을 완화하려면 Baize.py의 ALLOWED_COMMANDS와 FORBIDDEN_PATH_PATTERNS를 수정하세요.

# 프라이버시 마스킹(핵심)
Baize는 **양방향 가역 + 디스크 기록 마스킹** 프라이버시 보호를 내장하여 입력부터 디스크까지 전체 경로를 커버합니다:
- **전송**：LLM으로 보내기 전 PII를 추측 불가능한 플레이스홀더로 대체.
- **수신**：LLM 응답의 플레이스홀더를 원문으로 복원.
- **디스크 기록**：세션 파일, 압축 트랜스크립트, 감사 로그는 기록 전 **독립 마스킹**되어 평문이 남지 않음.
**기본 비활성화**. 필요 시 활성화.

## 활성화 방법 2가지
### 방법 1：자연어
```
>>>降旨：开启隐私脱敏
[系统] 隐私脱敏已开启（标准模式）。

>>>降旨：开启严格脱敏
[系统] 隐私脱敏已开启（严格模式）。

>>>降旨：关闭隐私保护
[系统] 隐私脱敏已关闭。
```

### 방법 2：슬래시 명령
- `/privacy on` 표준 모드 활성화
- `/privacy strict` 엄격 모드 활성화
- `/privacy off` 비활성화
- `/privacy status` 상태, 세션 ID, 규칙 수, LRU/TTL 통계 확인
- `/privacy rules` 모든 규칙(활성 상태 포함) 나열
- `/privacy rule-off <name>` 규칙 비활성화
- `/privacy rule-on  <name>` 규칙 재활성화
- `/privacy test <text>` 마스킹 효과 테스트
- `/privacy clear` 플레이스홀더 매핑 비우고 **세션 ID 회전**

## 2단계 모드
**표준**：중국 본토 휴대폰 번호, 신분증 번호, 은행 카드 번호(Luhn 검사), 이메일, IPv4/IPv6, OpenAI/Anthropic/GitHub/AWS API Key, Bearer Token, 개인 키 블록, 비밀번호 필드, URL 자격 증명.

**엄격**：표준 모드 전체 + 중국어 이름, QQ 번호, WeChat ID, 중국 본토 차량 번호판.

## 동작 원리
```
사용자 입력(실제 PII 포함) → messages는 원문 저장

    ↓  sanitize_messages()

LLM에는 [[PHONE_1]], [[EMAIL_1]] 전송

    ↓  LLM 응답

반환된 플레이스홀더 → restore_message()
```
원문으로 복원 → 디스크 기록 / 표시 / 도구 실행.
- **프라이버시 마스킹(양방향 가역)**：전송 시 PII를 랜덤 플레이스홀더로 대체하고 수신 시 복원. 디스크 기록 시 독립 마스킹.
- **플레이스홀더 인젝션 저항**：64비트 암호학적 랜덤 토큰 + 입력 측 중화 + 세션 격리.
- **감사 로그 마스킹**：`hook_audit_log`는 기록 전 마스킹 + 절단 + 실패 시 기록 거부.

## 도구 매개변수 스마트 분류
**마스킹됨**(순수 텍스트 매개변수, 실제 실행에 참여하지 않음):
- `todo`, `ask_user_question`, `task_create`, `task_update`

**마스킹되지 않음**(경로/명령/URL이 실제 사용됨):
- `run_read` / `run_write` / `run_edit` / `run_glob` / `run_grep`(경로를 IO에 사용)
- `run_bash` / `background_run`(명령 실행)
- `run_webfetch` / `web_search`(URL을 실제 네트워크로 전송)
- `set_workspace`(경로를 `chdir`에 사용)
- `load_skills`(스킬 이름은 열거)
- `agent`(서브에이전트 컨텍스트는 독립 마스킹)
- `mcp_*`(의미 불명, 보수적 처리)

**디스크 기록 시 모두 마스킹**(디스크 내용은 재실행되지 않으므로 안전성 우선).

## 디스크 기록 마스킹
**기본 활성화**, 메모리 내 마스킹과 독립. `/privacy off`(메모리 내 마스킹 없음)여도 디스크 기록은 최소 표준 규칙으로 마스킹.

**주요 특징**：
- 디스크 기록 마스킹은 **독립적 일회성 매핑 테이블** 사용. 디스크의 플레이스홀더는 **복원 불가**(매핑 테이블 폐기).
- 디스크 기록 마스킹 실패 시 **평문 기록 거부**(다운그레이드·조용한 건너뛰기 없음).
- 구버전 세션 파일에 평문이 있으면 첫 저장 시 자동 마스킹 후 재작성.

**비활성화 방법**(권장하지 않음)：`Baize.py`의 `PERSIST_REDACT_ENABLED = False` 수정.

## 예시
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

### 테스트 예시
<div align="center">
데스크톱 버전에서 개인정보 보호 기능 켜기 및 설정 -- 01
</div>

<p align="center">
  <img src="image/privary04.png" alt="데스크톱 버전에서 개인정보 보호 기능 켜기 및 설정" width="800" />
</p>

<div align="center">
데스크톱 버전에서 개인정보 보호 기능 켜기 및 설정 -- 02
</div>

<p align="center">
  <img src="image/privary05.png" alt="데스크톱 버전에서 개인정보 보호 기능 켜기 및 설정" width="800" />
</p>

<div align="center">
단말기 프라이버시 보호 테스트
</div>

<p align="center">
  <img src="image/privary06.jpg" alt="단말기 프라이버시 보호 테스트" width="800" />
</p>

# ❓ 자주 묻는 질문
- **Q：터미널 사용법을 모르겠습니다.**
**A：Microsoft Store에서 데스크톱 버전을 다운로드할 수 있습니다. Baize Agent를 검색해 설치하세요.**

- Q：키는 어디에 입력하나요?
A：`~/.baize/.env`입니다. 프로젝트 루트의 `.env`가 아닙니다.

- Q：백엔드를 바꾸면 재설치해야 하나요?
A：아니요. `~/.baize/config.toml`의 `active_provider`만 변경하면 됩니다.

- Q：로컬 Ollama에 키가 필요한가요?
A：필요 없습니다. `active_provider = "ollama"`로 설정하고 `env_key`는 비워두세요.

- Q：작업 디렉터리를 어떻게 전환하나요?
A：대화 중 "switch to /path/to/project"라고 말하면 Baize가 `set_workspace` 도구를 호출합니다.

- Q：컨텍스트가 너무 길면 어떻게 되나요?
A：Baize는 자동으로 2단계 압축합니다. 먼저 오래된 도구 결과를 자르고, 다음 LLM에 요약을 요청합니다. 수동으로 `/compact`도 가능합니다.

- Q：파일을 실수로 삭제하지 않나요?
A：기본 명령 화이트리스트가 `rm -rf /` 같은 위험 작업을 차단합니다. 파일 쓰기 전 Diff를 표시하고 확인을 요청합니다.

- Q：Baize를 SPSS에 연결하려면?
A：1. `pip install -r requirements-data.txt` 실행；2. 환경 변수 `SPSS_INSTALL_PATH`를 SPSS 설치 디렉터리로 설정；3. `MCP/mcp_config.json`에서 spss server 활성화. 자세한 내용은 "데이터 연결(SPSS / SQL)" 장 참고.

- Q：`SPSS batch: NOT FOUND`가 나오면?
A：SPSS 엔진을 찾지 못했다는 뜻입니다. `SPSS_INSTALL_PATH`가 `stats.exe`가 있는 디렉터리를 올바르게 가리키는지 확인하세요. `.sav` 파일만 처리한다면 이 경고를 무시해도 됩니다(파일 모드로 폴백).

- Q：SQL 데이터베이스 연결에 추가로 필요한 것은?
A：Python 계층에서는 `atengk-mcp-server-rdbms` 설치(`pip install`로 자동 완료). **SQL Server 사용자는 시스템 계층에 Microsoft ODBC Driver 18도 필요**하며 pip로 설치할 수 없습니다.

- Q：Baize가 데이터베이스 데이터를 실수로 삭제하지 않나요?
A：아니요. SQL MCP는 기본적으로 SELECT만 허용하고 AST 구문 트리 수준에서 모든 쓰기 작업을 차단합니다. 그래도 Baize 전용 **읽기 전용 데이터베이스 계정**을 만드는 것을 강력히 권장합니다.

- Q：SPSS 분석 결과의 데이터가 LLM에 유출되지 않나요?
A：프라이버시 마스킹(`/privacy on`)을 켜면 도구 반환 결과가 LLM 전송 전 휴대폰 번호, 이메일, 신분증 등 PII가 자동 마스킹됩니다. **다만 읽기 전용 DB 계정 + 데이터 샘플링**(필요 필드만 조회)도 함께 사용해 위험을 낮추는 것을 권장합니다.

- Q：SPSS/SQL 추가 후 매 대화가 느려지고 token도 늘어나는 이유?
A：MCP server가 노출하는 도구 정의가 매 라운드 LLM에 전송되기 때문입니다. SPSS는 60+ 도구로 약 6000–12000 token의 고정 오버헤드가 증가합니다. 일반 워크플로우에 SPSS가 필요 없다면 `enabled`를 `false`로 두고 필요 시 켜세요.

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

# 🤝 기여
Issue와 PR을 환영합니다. PR 제출 전 CONTRIBUTOR.md를 읽어 주세요.

**Thank you for every Contributor to Submit PR**
- Github Contributor：
[@wangyipeng0724](https://github.com/wangyipeng0724)

[![Contributors](https://contrib.rocks/image?repo=Xu123-Bob/Baize&v=2)](https://github.com/Xu123-Bob/Baize/graphs/contributors)

# 라이선스
MIT License

# 감사의 말
- 본 프로젝트는 중국 AtomGit에서 호스팅됩니다：https://atomgit.com/Com_Xu/Baize
- AtomGit이 본 프로젝트를 G-star 인큐베이션 프로젝트에 포함한 것에 감사합니다.
- PR 기여자, Douyin 팔로워, 저를 팔로우하는 학생들에게 감사합니다.
- Claude Code, Codex 등 우수한 AI Coding 도구에서 영감을 받았습니다.
- DeepSeek, OpenAI SDK, MCP를 기반으로 구축되었습니다.
- Vibe Coding의 길을 함께 걷는 모든 개발자에게 감사합니다.

# ☕ 후원
Baize가 유용하다면 후원을 환영합니다. 개인 개발에도 많은 시간이 듭니다. 후원은 제품 업데이트 일정을 바꾸지 않습니다. 지원해 주셔서 감사합니다!
<p align="center">
  <img src="image/support.jpg" alt="WeChat QR 코드" width="200" />
</p>

# 연락처
- **Baize에 관심이 있거나 오픈소스 협력에 참여하고 싶다면 아래 방법으로 연락해 주세요.**
- **현재 구직 중입니다. 제 능력이 귀사의 요구에 맞는다면 함께 일하고 싶습니다.**

<p align="center">
  <img src="image/weixin.jpg" alt="WeChat QR 코드" width="200" />
</p>

<p align="center">WeChat QR 코드를 스캔하고 Baize 오픈소스 협력 또는 기업 채용을 명시해 주세요</p>

<p align="center">
  <img src="image/抖音.png" alt="Douyin QR 코드" width="200" />
</p>

<p align="center">Douyin QR 코드를 스캔하여 팔로우</p>

