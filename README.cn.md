<div align="center">

<img src="image/logopage03.png" alt="白泽 Baize Logo" width="320" />

# 白泽 Baize Agent

**知无不言，守口如瓶**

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
    <img src="https://img.shields.io/badge/抖音-扫码关注-FE2C55?style=flat-square&logo=douyin&logoColor=white" alt="抖音">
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

中国神兽化身VibeCoding的安全助手。

**一个开源的Coding Agent，具有强大的隐私保护与项目审计的功能，支持多后端（DeepSeek / OpenAI 兼容 / 智谱 / 通义 / Kimi/ Ollama 本地），具备工具调用、技能加载、子代理委派、上下文压缩、安全沙箱、多语种交互等完整能力。**

**目前产品已上架微软商城**

----------

# 端侧隐私保护
- **双向可逆隐私保护**：保护你的敏感信息在发送给 LLM 之前就被替换为占位符，收到响应后再自动还原。整个过程对用户无感——你看到的历史、工具参数、最终答案始终是原文，而 LLM 看到的永远是 `«PZ_PHONE_a3f8b2c1d4e5f6a7»` 这样的**随机不可猜测占位符**。
- **落盘全面脱敏**：会话文件、压缩转录、审计日志在写盘前自动脱敏（默认开启），磁盘上永远不出现明文 PII。
- **抗注入**：占位符使用 64 位密码学随机 token，无法枚举、无法伪造、无法重放；会话切换后旧占位符立即失效。
- **多种方式开启隐私保护**：可以通过命令行输入自然语言，同时支持使用更精准的`/privacy`命令开启隐私保护模式
- **agent本地化**：本产品无远程数据库，完全本地化运行，不会收集用户信息

# 项目审计能力
- **Function Calling的轨迹追踪**：桌面版的Baize Agent在工具执行的过程中会展现Function Calling的执行轨迹，供开发者了解学习和过程跟踪。
- **代码与开发任务自动审计**：准确定位并解释在代码生成与修改中的所有`class`、`def`、函数逻辑和环境配置等内容。*为开发者在项目审查、权责划分、后期维护提供帮助*。
- **两种审计报告呈现形式**：审计后的最终结果会以`.docx`和`.md`的格式存放在任务工作目录
- **两种开启方式**：在代码与开发任务结束之后，自动化调用`review.py`对代码进行审计。还可以通过命令`/review`手动执行
- **Agent行为轨迹追踪**：终端进行会话生成`.baize_session`，其中有Agent会话轨迹和日志文件。桌面版JSON格式的Agent会话轨迹存放在`.baize_desktop_sessions`的文件夹中。

# 特性
- **多后端支持**：终端支持DeepSeek、任意 OpenAI 兼容接口（GLM / Qwen / Kimi/ OpenAI）、本地 Ollama，一键切换。
- **零配置启动**：首次运行自动生成配置文件，用户只需填一次密钥。
- **隐私脱敏**：发送给 LLM 前自动识别并脱敏 **30+ 类**敏感信息（手机号、邮箱、身份证、护照、银行卡、国际号码、API Key、JWT、数据库连接串、MAC 地址……），收到响应后自动还原；**落盘时同样脱敏**，磁盘不留明文；支持标准 / 严格两级模式，可用自然语言或 `/privacy` 命令切换。
- **多语言交互**：中/英/日/韩/西/法/德/俄/阿 九种语言自由切换，说一句 `English` 或 `/lang ja` 即可，AI 全程用对应语言思考与回复。
- **完整工具链**：bash 执行、文件读写编辑、glob/grep 搜索、网页搜索抓取、后台任务、任务与待办管理。
- **技能系统（Skills）**：按需加载领域知识（SKILL.md），让 AI 在特定场景下更专业。
- **子代理（Subagents）**：把复杂任务委派给独立上下文的子代理，避免污染主会话。
- **钩子（Hooks）**：Python 或 Shell 钩子，支持工具调用前后拦截、审计日志、自动格式化、测试门控。
- **MCP 协议**：通过 Model Context Protocol 接入外部工具服务器（GitHub、Filesystem 等）。
- **上下文压缩**：两级压缩（工具结果截断 + LLM 摘要），支持超长对话。
- **安全沙箱**：命令白名单、路径逃逸检测、危险命令拦截、敏感文件保护、脚本注入拦截。
- **黑金主题终端**：中文宽度自适应，代码高亮、Diff 着色、思考折叠。
- **桌面版直接下载**：已于微软商城上架桌面版Baize Agent，可直接下载使用
- **代码开发项目审计**：代码开发项目结束后自动生成项目审计报告，帮助开发者后续维护、权责划分、项目审查。


# 产品介绍
静态网址：https://baize-agent-website.pages.dev/



# 安装配置与扩展指南
<a href="Baize-安装配置与扩展指南.md">安装配置与扩展指南</a> 



# 交互界面展示
<div align="center">
白泽 桌面版启动界面--01
</div>

<p align="center">
  <img src="image/clipage11.png" alt="桌面版 启动界面" width="800" />
</p>

<div align="center">
白泽 桌面版启动界面--02
</div>

<p align="center">
  <img src="image/clipage12.png" alt="桌面版 启动界面" width="800" />
</p>

<div align="center">
白泽 桌面版运行界面--01
</div>

<p align="center">
  <img src="image/clipage08.jpg" alt="桌面版 运行界面" width="800" />
</p>

<div align="center">
白泽 终端启动界面
</div>

<p align="center">
  <img src="image/clipage01.jpg" alt="白泽 CLI 启动界面" width="800" />
</p>



# Function Calling轨迹追踪
<div align="center">
Function Calling轨迹追踪--01
</div>

<p align="center">
  <img src="image/clipage07.jpg" alt="Function Calling轨迹追踪" width="800" />
</p>


# 多语言交互（终端）
白泽支持**九种语言**：中文、English、日本語、한국어、Español、Français、deutsch、русский、العربية。

有两种切换方式：
## 方式一：直接说话（自动检测）
白泽会自动识别你输入的语言并切换：
```
>>> 降旨：Hello, help me write a Python script
[系统] 已检测到输入语言为 English，白泽已切换为 English 交互。
（白泽用英文回复）

>>> 降旨：日本語で答えてください
[系统] 已检测到输入语言为 日本語，白泽已切换为 日本語 交互。
（白泽用日文回复）
```
## 方式二：手动命令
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
支持**语言名 / 语言代码 / 中文名 / 原文名**四种写法。例如切换英文时，`English`、`en`、`英语`、`英文` 任意一种都可以。


# 安全设计（核心）
白泽默认启用以下安全机制：
- **命令白名单**：仅允许 ls、cat、grep、git、python3 等常用命令。
- **路径逃逸检测**：所有文件操作限制在当前工作目录和 /tmp 内。
- **危险命令拦截**：拦截 rm -rf /、fork bomb、curl | sh、git push --force 等模式。
- **敏感文件保护**：禁止修改 .env、.ssh/、id_rsa、*.pem 等。
- **脚本注入拦截**：检测 python -c "os.system(...)" 类绕过。
- **进程资源限制**：Linux/macOS 下限制 CPU、内存、进程数。
- **隐私脱敏（双向可逆）**：出站时 PII 替换为随机占位符，入站时还原；落盘时独立脱敏。
- **占位符抗注入**：64 位密码学随机 token + 输入侧中和 + 会话隔离。
- **审计日志脱敏**：`hook_audit_log` 写盘前脱敏 + 截断 + 失败拒写。
如果你需要在受信任的项目中放宽限制，可修改 Baize.py 中的 ALLOWED_COMMANDS 和 FORBIDDEN_PATH_PATTERNS。



# 隐私脱敏（核心）
白泽内置**双向可逆 + 落盘脱敏**的隐私保护机制，覆盖从输入到磁盘的完整链路：
- **出站**：发给 LLM 之前，PII 被替换为不可猜测的占位符
- **入站**：LLM 响应里的占位符被还原为原文
- **落盘**：会话文件、压缩转录、审计日志写盘前**独立脱敏**，磁盘不留明文
**默认关闭**，需要时开启。

## 两种开启方式
### 方式一：自然语言
直接在对话中说：
```
>>>降旨：开启隐私脱敏
[系统] 隐私脱敏已开启（标准模式）。

>>>降旨：开启严格脱敏
[系统] 隐私脱敏已开启（严格模式）。

>>>降旨：关闭隐私保护
[系统] 隐私脱敏已关闭。
```
### 方式二：斜杠命令
- `/privacy on` 开启标准模式
- `/privacy strict` 开启严格模式
- `/privacy off` 关闭
- `/privacy status` 查看状态、会话 ID、规则数、LRU/TTL 统计
- `/privacy rules` 列出全部规则（含启用状态）
- `/privacy rule-off <name>` 禁用某条规则
- `/privacy rule-on  <name>` 重新启用
- `/privacy test <文本>` 测试脱敏效果
- `/privacy clear` 清空占位符映射并**轮换会话 ID**


## 两级模式
**标准** ：中国大陆手机号、身份证号、银行卡号（Luhn 校验）、邮箱、IPv4/IPv6、OpenAI/Anthropic/GitHub/AWS API Key、Bearer Token、私钥块、密码字段、URL 凭证 

**严格** ： 标准模式全部 + 中文姓名、QQ 号、微信号、中国大陆车牌号 
## 工作原理
```
用户输入（含真实 PII）→ messages 存原文

    ↓  sanitize_messages()

发给 LLM 的是 [[PHONE_1]]、[[EMAIL_1]]

    ↓  LLM 响应

返回的占位符 → restore_message()
```
还原为原文 → 落盘 / 显示 / 工具执行
- **隐私脱敏（双向可逆）**：出站时 PII 替换为随机占位符，入站时还原；落盘时独立脱敏。
- **占位符抗注入**：64 位密码学随机 token + 输入侧中和 + 会话隔离。
- **审计日志脱敏**：`hook_audit_log` 写盘前脱敏 + 截断 + 失败拒写。


## 工具参数智能分级
**会被脱敏**（纯文本参数，不参与实际执行）：
- `todo`、`ask_user_question`、`task_create`、`task_update`
**不脱敏**（路径/命令/URL 会被实际使用）：
- `run_read` / `run_write` / `run_edit` / `run_glob` / `run_grep`（路径要用于 IO）
- `run_bash` / `background_run`（命令要被执行）
- `run_webfetch` / `web_search`（URL 要真的发到网络）
- `set_workspace`（路径要 `chdir`）
- `load_skills`（技能名是枚举）
- `agent`（子代理上下文独立脱敏）
- `mcp_*`（未知语义，保守处理）
**落盘时全部脱敏**（因为落盘内容不会被重新执行，安全性优先）。


## 落盘脱敏
**默认开启**，独立于内存脱敏。即使 `/privacy off`（内存不脱敏），落盘仍至少走标准规则。
**关键特性**：
- 落盘脱敏使用**独立的、一次性的映射表**——落盘后的占位符**无法被还原**，因为映射表已丢弃
- 落盘脱敏**失败时拒绝写出明文**（不降级、不静默跳过）
- 若旧版 session 文件含明文，首次保存时自动脱敏重写
**关闭方式**（不推荐）：修改 `Baize.py` 里的 `PERSIST_REDACT_ENABLED = False`。


## 示例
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

### 测试实例
<div align="center">
桌面版开启与设置隐私功能 -- 01
</div>

<p align="center">
  <img src="image/privary04.png" alt="桌面版开启与设置隐私功能" width="800" />
</p>

<div align="center">
桌面版开启与设置隐私功能 -- 02
</div>

<p align="center">
  <img src="image/privary05.png" alt="桌面版开启与设置隐私功能" width="800" />
</p>

<div align="center">
终端隐私保护测试
</div>

<p align="center">
  <img src="image/privary06.jpg" alt="隐私保护测试界面" width="800" />
</p>


# ❓ 常见问题
- **Q：终端我不会使用怎么办？**
**A：可以到微软商城下载桌面版进行使用，搜索Baize Agent下载获取即可**

- Q：密钥应该填在哪里？
A：~/.baize/.env，不是项目根目录的 .env。

- Q：换了后端要重装吗？
A：不用。改 ~/.baize/config.toml 里的 active_provider 即可。

- Q：本地 Ollama 需要填密钥吗？
A：不需要。选 active_provider = "ollama" 即可，env_key 留空。

- Q：如何切换工作目录？
A：在对话中直接说"切换到 /path/to/project"，白泽会调用 set_workspace 工具。

- Q：上下文太长会怎样？
A：白泽会自动两级压缩：先截断旧工具结果，再请求 LLM 生成摘要。也可手动 /compact。

- Q：会误删我的文件吗？
A：默认命令白名单会拦截 rm -rf / 等危险操作；写文件前会显示 Diff 并请求确认。

- Q：如何让白泽连接 SPSS？
A：1、安装`pip install -r requirements-data.txt`；2、设置环境变量`SPSS_INSTALL_PATH`指向 SPSS 安装目录；3、在`MCP/mcp_config.json`里启用spss server。详见"数据接入（SPSS / SQL）"章节。

- Q：`SPSS batch: NOT FOUND`怎么办？
A：这表示没找到SPSS引擎。检查`SPSS_INSTALL_PATH`是否正确指向包含`stats.exe`的目录；若你只是处理`.sav`文件，也可以忽略此警告（会降级为文件模式）。

- Q：连接 SQL 数据库需要装什么额外的东西？
A：Python 层装`atengk-mcp-server-rdbms`（`pip install` 自动完成）。**SQL Server 用户还需在系统层安装 Microsoft ODBC Driver 18**，这个不能用 pip 装。

- Q：白泽会误删我的数据库数据吗？
A：不会。SQL MCP 默认只允许 SELECT，AST 语法树级拦截所有写操作。仍强烈建议为白泽单独创建**只读数据库账号**做双保险。

- Q：SPSS 分析结果里的数据会不会泄露给 LLM？
A：如果开启了隐私脱敏（`/privacy on`），工具返回结果在发往 LLM 前会自动脱敏手机号、邮箱、身份证等 PII。**但建议同时用只读数据库账号 + 数据采样**（只查必要字段）来降低风险。

- Q：为什么加了 SPSS/SQL 后，白泽每次对话都变慢了、token 也变多了？
A：因为 MCP server 暴露的工具定义会跟着每一轮对话发给 LLM。SPSS 有 60+ 工具，约增加 6000–12000 token 固定开销。如果常用工作流不涉及 SPSS，可以把它的`enabled`设为`false`，需要时再打开。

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

# 🤝 贡献
欢迎提交 Issue 和 PR。建议先阅读CONTRIBUTOR.md中的内容再提交PR。

**Thank you for every Contributor to Submit PR**
- Github Contributor：
[@wangyipeng0724](https://github.com/wangyipeng0724)

[![Contributors](https://contrib.rocks/image?repo=Xu123-Bob/Baize&v=2)](https://github.com/Xu123-Bob/Baize/graphs/contributors)



# 许可证
MIT License


# 致谢
- 本项目在国内AtomGit托管，项目链接：https://atomgit.com/Com_Xu/Baize
- 感谢AtomGit将本项目已纳入G-star孵化项目
- 感谢PR的贡献者、抖音的粉丝、关注我的学生们
- 灵感来自 Claude Code、Codex 等优秀 AI Coding 工具
- 基于 DeepSeek、OpenAI SDK、MCP 构建
- 感谢所有在 Vibe Coding 路上同行的开发者



# ☕ 赞助支持
如果白泽对你有用，欢迎赞助打赏。独立开发也花费很多时间，赞助不会改变产品更新的排期，谢谢支持！
<p align="center">
  <img src="image/support.jpg" alt="微信二维码" width="200" />
</p>



# 联系我
- **如果你对白泽感兴趣，或者想参与开源合作，可以通过以下方式联系我**
- **目前，本人在求职状态，如果我的能力符合您的需求，也希望与您共事**

<p align="center">
  <img src="image/weixin.jpg" alt="微信二维码" width="200" />
</p>

<p align="center">微信扫码，请注明Baize开源合作或者企业招聘</p>

<p align="center">
  <img src="image/抖音.png" alt="抖音二维码" width="200" />
</p>

<p align="center">抖音扫码关注</p>


