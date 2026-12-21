#环境配置
import json
import os
if os.name == 'posix':   # Linux/macOS
    import resource
else:
    resource = None      # Windows 下置空
import time
import subprocess
import shutil
from agent.utils import lined_print, framed_print
import sys
import re
import signal
from pathlib import Path
# agent/ 目录就是资源根（skills、subagent、hooks、logo.txt、MCP 都在这里）
from importlib.resources import files
# 获取 agent 包的实际安装路径（兼容 pip install 和源码直接运行）
try:
    project_root = Path(files("agent"))
except Exception:
    # 回退：源码直接运行时，__file__ 所在目录就是包目录
    project_root = Path(__file__).parent

import shlex
import threading
import queue
import uuid
import importlib.util
import tempfile
from duckduckgo_search import DDGS
from datetime import datetime
import requests
import socket
import ipaddress
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
import atexit
import difflib
from agent.config import build_client_and_model
from agent.MCP.mcp_client import init_mcp_client, get_mcp_tools, call_mcp_tool, reload_mcp_user_config
from agent import utils
from agent.core.history import (
    sanitize_history,
    estimate_tokens,
    micro_compact,
    auto_compact as _auto_compact_impl,
)
from agent.core.privacy import (
    PrivacySanitizer,
    detect_privacy_intent,
    MODE_OFF,
    MODE_STANDARD,
    MODE_STRICT,
)
import wcwidth  # 引入 wcwidth 库用于计算中文显示宽度
from agent.ui_theme import (llm_status,render_thinking, render_answer, render_tool_call,render_tool_result, render_final, render_system)
from tenacity import (retry,stop_after_attempt,wait_exponential,retry_if_exception_type,before_sleep_log)
import logging
from typing import Optional
from agent.core.review import (
    is_coding_task,
    count_write_ops,
    extract_task_summary,
    generate_project_review as _generate_review_impl,
    REVIEW_TOOL_NAMES,
)


# ==================== Windows 终端编码兜底 ====================
# 作用：把 sys.stdout / sys.stderr 强制为 UTF-8，避免在 GBK 控制台下
#       print("→"/"✦"/"•") 这类 UTF-8 才有的字符时抛 UnicodeEncodeError。
# 边界：此兜底仅影响 print / sys.stdout.write 路径；
#       文件读取（read_text / open）与子进程输出（Popen/run）的编码
#       必须各自显式指定 encoding='utf-8'，不受此处影响。
import sys as _sys
if hasattr(_sys.stdout, "reconfigure"):
    try:
        _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
#获取脚本运行时的当前工作目录
CURRENT_WORKDIR = Path.cwd()
workdir_lock = threading.Lock()
# 系统临时目录（跨平台）：
#   - Linux/macOS: /tmp
#   - Windows:     C:\Users\<user>\AppData\Local\Temp
# 注：不要硬编码 "/tmp"，Windows 下 Path("/tmp") 会解析成当前盘符的 \tmp，
#     等于放宽到任意盘符的 \tmp，存在安全风险。
TMP_DIR = Path(tempfile.gettempdir()).resolve()
#添加动态路径函数：
def get_skills_user_dir() -> Path:
    return CURRENT_WORKDIR / "skills"
def get_transcript_dir() -> Path:
    return CURRENT_WORKDIR / ".transcripts"
def get_tasks_dir() -> Path:
    return CURRENT_WORKDIR / ".tasks"
#压缩相关全局配置 
TRANSCRIPT_DIR = CURRENT_WORKDIR / ".transcripts"
KEEP_RECENT = 10
#任务管理模块
TASKS_DIR = CURRENT_WORKDIR / ".tasks"
#消息历史（对话上下文）的 Token 数量阈值
THRESHOLD = 80000
# 隐私脱敏器（全局单例，默认关闭）
PRIVACY = PrivacySanitizer(mode=MODE_OFF)
# 落盘脱敏开关（默认开启）
#   True  → save_session / auto_compact / hook_audit_log 落盘前脱敏（推荐）
#   False → 保持原行为（落盘含明文，仅调试/迁移旧数据时短暂使用）
PERSIST_REDACT_ENABLED = True
# ==================== 项目审查报告配置 ====================
# 任务完成后自动生成项目审查报告（仅对编程任务生效）
#   True  → 任务结束（最终答案）时自动生成（同时产出 .md 和 .docx）
#   False → 不生成（可用 /review 命令手动触发）
AUTO_REVIEW_ENABLED = True
# 审查报告落盘文件名（中文名，位于执行任务的工作目录）
REVIEW_REPORT_FILENAME_MD   = "项目审查报告.md"
REVIEW_REPORT_FILENAME_DOCX = "项目审查报告.docx"
# 审查报告生成的最大工具调用轮数（防止无限探索）
REVIEW_MAX_ROUNDS = 100
# 上次生成报告时累计的写入操作数（防止同一轮对话反复触发）
_REVIEW_STATE: dict = {"last_write_count": 0}
# 用于存储历史思考内容和工具调用（供 /show 命令使用）
HISTORY_THOUGHTS = []
HISTORY_TOOL_CALLS = []   # 每个元素为 {'name': str, 'args': str, 'result': str}
# 当前激活的技能名称（None 表示未加载）
ACTIVE_SKILL = None
# 当前会话历史（含系统消息），供全局共享
SESSION_HISTORY = []
# 标记当前会话是否已提交到 Git（防止重复提交）
_GIT_COMMITTED_FLAG = False
# ==================== 多语言支持 ====================
# 当前语言（全局状态，默认中文）
CURRENT_LANGUAGE = "zh"
# 支持的语言代码 → 人类可读名称
SUPPORTED_LANGUAGES = {
    "zh": "中文",
    "en": "English",
    "ja": "日本語",
    "ko": "한국어",
    "es": "Español",
    "fr": "Français",
    "de": "Deutsch",
    "ru": "Русский",
    "ar": "العربية",
}
# 用户输入关键词 → 语言代码（大小写不敏感）
# 支持用户直接输入 "English"、"日本語"、"한국어" 等来触发切换
LANGUAGE_KEYWORDS = {
    # 中文
    "中文": "zh", "汉语": "zh", "漢語": "zh", "简体中文": "zh",
    "chinese": "zh", "zh": "zh", "mandarin": "zh",
    # 英文
    "english": "en", "en": "en", "英语": "en", "英文": "en",
    # 日文
    "日本語": "ja", "japanese": "ja", "ja": "ja", "日语": "ja", "日文": "ja",
    # 韩文
    "한국어": "ko", "korean": "ko", "ko": "ko", "韩语": "ko", "韓語": "ko", "한글": "ko",
    # 西班牙文
    "español": "es", "spanish": "es", "es": "es", "西班牙语": "es", "西班牙語": "es",
    # 法文
    "français": "fr", "french": "fr", "fr": "fr", "法语": "fr",
    # 德文
    "deutsch": "de", "german": "de", "de": "de", "德语": "de",
    # 俄文
    "русский": "ru", "russian": "ru", "ru": "ru", "俄语": "ru",
    # 阿拉伯文
    "العربية": "ar", "arabic": "ar", "ar": "ar", "阿拉伯语": "ar",
}
# 各语言的"语言要求"指令（追加到系统提示词末尾，覆盖默认中文指令）
LANGUAGE_INSTRUCTIONS = {
    "zh": "**语言要求（最高优先级）**：请始终使用简体中文进行思考和回复。所有面向用户的输出必须为中文，使用现代标准普通话表达。",
    "en": "**Language Requirement (highest priority)**: Always think and respond in English. All user-facing output MUST be in English. Use modern, standard English.",
    "ja": "**言語要件（最優先）**：常に日本語で思考し、応答してください。ユーザー向けの出力はすべて日本語で行ってください。現代標準語を使用し。",
    "ko": "**언어 요구사항 (최우선)**: 항상 한국어로 사고하고 응답하세요. 모든 사용자 대상 출력은 한국어로 작성해야 합니다.",
    "es": "**Requisito de idioma (prioridad máxima)**: Piensa y responde siempre en español. Toda salida dirigida al usuario DEBE estar en español.",
    "fr": "**Exigence linguistique (priorité absolue)** : Pensez et répondez toujours en français. Toute sortie destinée à l'utilisateur DOIT être en français.",
    "de": "**Sprachanforderung (höchste Priorität)**: Denken und antworten Sie immer auf Deutsch. Alle benutzerorientierten Ausgaben MÜSSEN auf Deutsch sein.",
    "ru": "**Языковое требование (высший приоритет)**: Всегда думайте и отвечайте на русском языке. Весь вывод для пользователя ДОЛЖЕН быть на русском.",
    "ar": "**متطلب اللغة (أولوية قصوى)**: فكّر وأجب دائمًا باللغة العربية. يجب أن يكون كل الإخراج الموجّه للمستخدم باللغة العربية.",
}
def detect_language(text: str) -> Optional[str]:
    """
    基于字符特征检测用户输入的语言，返回语言代码或 None（无法判定）。

    判定优先级：
      1. 精确关键词匹配（用户只输入 "English"/"日本語" 等语言名）
      2. 特有字符（假名、谚文、西里尔字母、特殊变音符号等）
      3. CJK 汉字（无假名/谚文时 → 中文）
      4. 纯拉丁字母 → 英文
    """
    text = text.strip()
    if not text:
        return None
    # 1. 精确关键词匹配（整句就是语言名的情况）
    lowered = text.lower()
    if lowered in LANGUAGE_KEYWORDS:
        return LANGUAGE_KEYWORDS[lowered]
    # 2. 特有字符检测（按特异性从高到低）
    # 日文假名（片假名 + 平假名）
    if re.search(r'[\u3040-\u309f\u30a0-\u30ff]', text):
        return "ja"
    # 韩文谚文
    if re.search(r'[\uac00-\ud7af\u1100-\u11ff]', text):
        return "ko"
    # 西里尔字母（俄语等）
    if re.search(r'[\u0400-\u04ff]', text):
        return "ru"
    # 阿拉伯字母
    if re.search(r'[\u0600-\u06ff]', text):
        return "ar"
    # 西班牙语特有字符
    if re.search(r'[ñáéíóúü¿¡]', text, re.IGNORECASE):
        return "es"
    # 德语特有字符
    if re.search(r'[äöüß]', text, re.IGNORECASE):
        return "de"
    # 法语特有字符（不与西/德重叠）
    if re.search(r'[àâçéèêëîïôùûÿœæ]', text, re.IGNORECASE):
        return "fr"
    # CJK 汉字（无假名/谚文时算中文）
    if re.search(r'[\u4e00-\u9fff]', text):
        return "zh"
    # 纯拉丁字母 → 默认英文
    if re.search(r'[a-zA-Z]', text):
        return "en"
    return None
def set_language(code: str) -> bool:
    """
    切换全局语言并刷新系统消息。返回是否切换成功。
    """
    global CURRENT_LANGUAGE
    if code not in SUPPORTED_LANGUAGES:
        return False
    if code == CURRENT_LANGUAGE:
        return True
    CURRENT_LANGUAGE = code
    # 刷新 SESSION_HISTORY 里的系统消息
    if SESSION_HISTORY and SESSION_HISTORY[0].get("role") == "system":
        SESSION_HISTORY[0]["content"] = build_system_prompt()
    return True



#LLM API接入
client, DEFAULT_MODEL, ACTIVE_PROVIDER = build_client_and_model()
print(f"\033[90m[LLM] 使用后端: {ACTIVE_PROVIDER} | 模型: {DEFAULT_MODEL}\033[0m")
# 通信函数部分
# 定义一个重试前的回调函数（用于在终端打印提示，让用户知道正在重试）
def _log_retry(retry_state):
    """在每次重试前打印提示信息"""
    attempt = retry_state.attempt_number
    next_wait = retry_state.next_action.sleep if retry_state.next_action else 0
    print(f"\n\033[93m[API] 第 {attempt} 次重试，等待 {next_wait:.1f} 秒后继续...\033[0m")
    try:
        outcome = getattr(retry_state, 'outcome', None)
        if outcome is not None:
            exc = None
            if hasattr(outcome, 'exception'):
                exc = outcome.exception()
            if exc is not None:
                exc_name = type(exc).__name__
                print(f"\033[90m[API] 上次错误：{exc_name}\033[0m")
            else:
                print(f"\033[90m[API] 上次错误：未知（无异常对象）\033[0m")
    except Exception as e:
        print(f"\033[90m[API] 上次错误：无法获取异常信息 ({type(e).__name__})\033[0m")
@retry(
    # 最多重试 3 次（首次调用不计入，即总共会尝试 1 + 3 = 4 次）
    stop=stop_after_attempt(3),
    # 指数退避：初始等待 1 秒，乘以系数 2，最小等待 2 秒，最大等待 10 秒
    # 实际序列：约 2秒 -> 4秒 -> 8秒（带随机抖动，防止惊群效应）
    wait=wait_exponential(multiplier=1, min=2, max=10),
    # 仅在遇到以下三类网络/限流类异常时触发重试
    retry=retry_if_exception_type(
        (
            Exception,  # 临时方案：捕获所有异常，防止未知网络错误导致崩溃
            # 生产环境更精准的写法如下（如果你用的是 openai 最新版 SDK）：
            # openai.RateLimitError,
            # openai.APIConnectionError,
            # openai.APITimeoutError,
            # openai.InternalServerError,
        )
    ),
    # 重试前执行的回调（打印提示）
    before_sleep=_log_retry,
)



#是整个代理系统的核心通信函数，它封装了与 LLM（大语言模型）API 的交互逻辑，负责将对话历史和可用工具列表发送给模型，并返回模型的响应
def send_messages(messages, tools,*, sanitize: bool = True):
    """
    发送消息给 LLM API，并返回响应。

    ⚠️ 副作用警告：
        默认 (sanitize=True) 会**就地修改** messages——
        调用 sanitize_history() 清理悬空的 tool_calls / tool 结果，
        避免 DeepSeek 返回 400 "Messages with role 'tool' must be a
        response to a preceding message with 'tool_calls'"。

        另外，在 DeepSeek thinking 模式下（检测到历史中存在
        reasoning_content 时），还会为所有缺字段的 assistant 消息
        补上 "reasoning_content": ""，避免 400
        "The `reasoning_content` in the thinking mode must be passed back to the API."

        如果你持有 messages 的引用，并依赖它**不被修改**，
        请传 sanitize=False，并自行在调用前处理。

    参数：
        messages: 对话历史列表（若 sanitize=True，会被就地修改）
        tools:    工具定义列表
        sanitize: 是否在发送前清理悬空 tool_calls，默认 True

    已接入指数退避重试机制（网络抖动/限流时自动重试）。
    捕获异常并打印详细信息，然后重新抛出，由上层处理。
    """
    HOOK.trigger('before_send_messages', messages, tools)
    if sanitize:
        sanitize_history(messages)
    try:
        # 检查是否有 assistant 消息包含 reasoning_content
        has_reasoning = any(
            isinstance(msg, dict) and msg.get('role') == 'assistant' and 'reasoning_content' in msg
            for msg in messages
        )
        # 判断是否为 DeepSeek 后端，决定是否加 reasoning_split
        is_deepseek = "deepseek" in ACTIVE_PROVIDER.lower() or "deepseek" in DEFAULT_MODEL.lower()

        # ↓↓↓ 新增兜底：DeepSeek thinking 模式下，所有 assistant 消息都必须携带 reasoning_content
        #     否则 API 会返回 400：
        #     "The `reasoning_content` in the thinking mode must be passed back to the API."
        #     典型触发源：agent_loop 里手工 append 的 "Noted background results." 等消息。
        if is_deepseek and tools:
            for m in messages:
                if not isinstance(m, dict) or m.get("role") != "assistant":
                    continue
                # 键缺失，或键存在但值为 None，都视为"未携带"
                if m.get("reasoning_content") is None:
                    m["reasoning_content"] = ""
        # ↑↑↑

        extra_body = {"reasoning_split": True} if (has_reasoning and is_deepseek) else {}

        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            extra_body=extra_body,
        )
        
        HOOK.trigger('after_send_messages', response)
        return response
    except Exception as e:
        # 打印错误详情，便于调试
        print(f"\n[API ERROR] {e.__class__.__name__}: {e}")
        if messages:
            last_msg = messages[-1]
            print(f"[API ERROR] Last message role: {last_msg.get('role')}, content preview: {str(last_msg.get('content', ''))[:200]}")
        # 重新抛出异常，让 tenacity 装饰器决定是否重试
        raise



# 基础工具（不含 todo，供子代理使用）
BASE_TOOLS = [
    {"type": "function", "function": {"name": "run_bash",
     "description": (
        "执行**短时** bash 命令（默认 120 秒超时，超时后杀整个进程树）。"
        "⚠️ 常驻/长期服务（dev server、监听器、watch 模式、`npm run dev`、`flask run`、`uvicorn` 等）"
        "**必须用 `background_run`**，否则会被超时杀死并可能留下孤儿进程占用端口。"
    ),
    "parameters": {"type": "object", "properties": {"command": {"type": "string", "description": "bash命令"}}, "required": ["command"]}}},
    {"type": "function", "function": {"name": "run_read", "description": "使用该工具读取文件",
     "parameters": {"type": "object", "properties": {"path": {"type": "string", "description": "文件路径"}, "limit": {"type": "integer", "description": "限制读取的行数"}}, "required": ["path", "limit"]}}},
    {"type": "function", "function": {"name": "run_write", "description": "使用该工具写入文件",
     "parameters": {"type": "object", "properties": {"path": {"type": "string", "description": "文件路径"}, "content": {"type": "string", "description": "文件内容"}}, "required": ["path", "content"]}}},
    {"type": "function", "function": {"name": "run_edit", "description": "使用该工具编辑文件",
     "parameters": {"type": "object", "properties": {"path": {"type": "string", "description": "文件路径"}, "old_text": {"type": "string", "description": "旧文本"}, "new_text": {"type": "string", "description": "新文本"}}, "required": ["path", "old_text", "new_text"]}}},
    {"type": "function", "function": {"name": "run_glob", "description": "使用 glob 模式匹配文件路径（支持 ** 递归）。返回相对工作目录的路径列表。",
     "parameters": {"type": "object", "properties": {"pattern": {"type": "string", "description": "glob 模式，如 'src/**/*.py'"}}, "required": ["pattern"]}}},
    {"type": "function", "function": {"name": "run_grep", "description": "在文件或目录中搜索文本（支持正则）。若 path 为目录则递归搜索。返回匹配行（带文件名）。",
     "parameters": {"type": "object", "properties": {"pattern": {"type": "string", "description": "搜索模式（正则表达式）"}, "path": {"type": "string", "description": "文件或目录路径，默认为当前工作目录"}, "case_sensitive": {"type": "boolean", "description": "是否大小写敏感，默认 True"}}, "required": ["pattern"]}}},
    {"type": "function", "function": {"name": "load_skills", "description": "根据名称加载指定的技能知识(SKILL.md)，用于获取特定领域的操作指南或专业知识",
     "parameters": {"type": "object", "properties": {"name": {"type": "string", "description": "技能名称"}}, "required": ["name"]}}},
    {"type": "function", "function": {"name": "web_search","description": "使用该工具进行网络搜索，获取实时信息或背景知识。适用于查找最新资料、验证事实、获取额外上下文。",
     "parameters": {"type": "object", "properties": {"query": {"type": "string", "description": "搜索关键词"},"max_results": {"type": "integer", "description": "返回结果数量(默认5,最大10)", "default": 5}},"required": ["query"]}}},
    {"type": "function", "function": {"name": "run_webfetch","description": "抓取指定 URL 的网页内容并提取纯文本。适用于获取网页信息、文档内容等。",
     "parameters": {"type": "object", "properties": {"url": {"type": "string","description": "要抓取的网页 URL(需包含协议，如 https://)"},"max_length": {"type": "integer","description": "返回文本的最大长度（字符数），默认 10000","default": 10000}},"required": ["url"]}}},
    # 新增后台任务工具
    {"type": "function", "function": {"name": "background_run",
     "description": (
        "在后台线程运行命令，立即返回 task_id。**常驻/长期服务（dev server、监听器、watch 模式）首选本工具**。"
        "启动后用 `check_background(task_id)` 查看状态；探测端口请用独立的短命令（如 `curl --max-time 2`），"
        "不要和启动命令塞进同一条 bash（白名单禁用 `|` `&&` `;`）。"
    ),
    "parameters": {"type": "object", "properties": {"command": {"type": "string", "description": "bash命令"}}, "required": ["command"]}}},
    {"type": "function", "function": {"name": "check_background", "description": "检查后台任务状态，省略 task_id 以列出全部",
     "parameters": {"type": "object", "properties": {"task_id": {"type": "string", "description": "任务ID(可选）"}}}, "required": []}},
]

# 可并行执行的安全工具名
PARALLEL_SAFE_TOOLS = {
    "run_read", "run_glob", "run_grep", "web_search", "run_webfetch", "load_skills", "task_list", "check_background"
}

# 常驻服务特征（正则）-- bash执行时候的运行兜底让「选错工具」从「静默卡死」变成「明确报错 + 指路」，与run_bash函数联动
_DAEMON_PATTERNS = (
    r"\bnpm\s+run\s+dev\b",
    r"\bnpm\s+start\b",
    r"\byarn\s+dev\b",
    r"\bpnpm\s+dev\b",
    r"\bvite\b",
    r"\bwebpack\s+serve\b",
    r"\bflask\s+run\b",
    r"\buvicorn\b",
    r"\bgunicorn\b",
    r"\bpython.*-m\s+http\.server\b",
    r"\bnodemon\b",
)

# ==================== 长耗时工具提示 ====================
LONG_RUNNING_TOOLS = {
    "agent",
    "run_bash",
    "web_search",
    "run_webfetch",
}

LONG_RUNNING_HINTS = {
    "agent":        "✦ 子代理正在执行任务，请稍候……",
    "run_bash":     "✦ 命令执行较久，请稍候片刻……",
    "web_search":   "✦ 正在搜索网络信息，请稍候……",
    "run_webfetch": "✦ 正在抓取网页内容，请稍候……",
}

# 各工具的「无输出提示」阈值（秒）
# ⚠️ 必须 < 对应工具的超时时间，否则提示永远触发不了：
#      run_bash     超时 120s → 提示 60s
#      run_webfetch 超时  15s → 提示 10s
#      web_search   典型  30s → 提示 15s
#      agent        无硬超时 → 提示 60s
_LONG_RUNNING_HINT_DELAY = {
    "agent":        60,
    "run_bash":     60,
    "web_search":   15,
    "run_webfetch": 10,
}
_LONG_RUNNING_HINT_DELAY_DEFAULT = 60   # 未知工具的兜底阈值


def _start_long_running_watchdog(tool_name: str, output_callback=None):
    """
    为单个长耗时工具启动后台看门狗线程。

    - 非长耗时工具：直接返回 None。
    - 返回一个停止函数：工具执行结束（无论成功/异常）时调用它，
      可取消尚未触发的提示，避免"工具已完成却仍提示"的尴尬。
    """
    if tool_name not in LONG_RUNNING_TOOLS:
        return None

    # ★ 关键修复：从 dict 取当前工具的阈值，而不是直接比较 dict
    delay = _LONG_RUNNING_HINT_DELAY.get(
        tool_name, _LONG_RUNNING_HINT_DELAY_DEFAULT
    )

    done_event = threading.Event()
    start_time = time.time()

    def _watchdog():
        while True:
            # 分片等待，便于及时响应停止信号
            if done_event.wait(5):
                return  # 工具已完成，无需提示
            if time.time() - start_time < delay:
                continue
            # 超过阈值仍未完成 → 提示一次，然后退出
            msg = LONG_RUNNING_HINTS.get(
                tool_name,
                f"✦ 灵术『{tool_name}』正在施展中，请耐心等待……",
            )
            if output_callback:
                try:
                    output_callback("system", {"content": msg})
                except Exception:
                    print(msg)
            else:
                print(msg)
            return

    threading.Thread(
        target=_watchdog,
        daemon=True,
        name=f"baize-hint-{tool_name}",
    ).start()

    return done_event.set   # 返回停止函数

# 新增 AskUserQuestion 工具定义
ASK_USER_TOOL = {
    "type": "function",
    "function": {
        "name": "ask_user_question",
        "description": "向用户提问，获取必要信息或决策。当需要人类判断、确认或提供额外信息时使用。**调用后代理会无限期等待用户回复，请放心使用；不会因超时自动跳过。**",
        "parameters": {
            "type": "object",
            "properties": {
                "question": {"type": "string", "description": "要问用户的问题"},
                "options": {"type": "array", "items": {"type": "string"}, "description": "可选答案列表，若提供，用户将选择"},
                "context": {"type": "string", "description": "提供背景信息，帮助用户理解"}
            },
            "required": ["question"]
        }
    }
}

# 子代理工具（包含 todo）
SUBTOOLS = BASE_TOOLS + [ASK_USER_TOOL] + [
    {"type": "function", "function": {"name": "todo", "description": "更新当前步骤的待办列表（轻量级，用于细粒度跟踪当前工作流中的具体操作步骤）。**当任务需要多步骤完成时，必须首先调用此工具列出所有步骤**。",
     "parameters": {"type": "object", "properties": {"items": {"type": "array", "items": {"type": "object", "properties": {"id": {"type": "string"}, "text": {"type": "string"}, "status": {"type": "string", "enum": ["pending", "in_progress", "completed"]}}, "required": ["id", "text", "status"]}}}, "required": ["items"]}}},
]


# 主代理独有工具：agent + 任务管理工具 + todo（同时拥有）
AGENT_TOOL = {
    "type": "function",
    "function": {
        "name": "agent",
        "description": "启动一个拥有全新上下文的子代理。它共享文件系统，但不共享对话历史。",
        "parameters": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "description": {"type": "string", "description": "任务的简短描述"},
                "subagent": {"type": "string", "description": "要使用的子代理类型（名称），可选，默认为'default'"}
            },
            "required": ["prompt"]
        }
    }
}

TASK_TOOLS = [
    {"type": "function", "function": {"name": "task_create", "description": "创建一个新的任务，用于规划主要工作项（支持依赖和完整生命周期）",
     "parameters": {"type": "object", "properties": {"subject": {"type": "string"}, "description": {"type": "string"}}, "required": ["subject"]}}},
    {"type": "function", "function": {"name": "task_update", "description": "更新任务的状态或依赖关系",
     "parameters": {"type": "object", "properties": {"task_id": {"type": "integer"}, "status": {"type": "string", "enum": ["pending", "in_progress", "completed"]}, "addBlockedBy": {"type": "array", "items": {"type": "integer"}}, "addBlocks": {"type": "array", "items": {"type": "integer"}}}, "required": ["task_id"]}}},
    {"type": "function", "function": {"name": "task_list", "description": "列出所有任务的状态摘要",
     "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "task_get", "description": "通过ID获取任务的完整细节",
     "parameters": {"type": "object", "properties": {"task_id": {"type": "integer"}}, "required": ["task_id"]}}},
]

# 主代理工具 = 基础工具 + agent + 任务管理工具 + todo
TODO_TOOL = {
    "type": "function",
    "function": {
        "name": "todo",
        "description": "更新当前步骤的待办列表（轻量级，用于细粒度跟踪当前工作流中的具体操作步骤）。**当任务需要多步骤完成时，必须首先调用此工具列出所有步骤**。",
        "parameters": {
            "type": "object",
            "properties": {
                "items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "text": {"type": "string"},
                            "status": {"type": "string", "enum": ["pending", "in_progress", "completed"]}
                        },
                        "required": ["id", "text", "status"]
                    }
                }
            },
            "required": ["items"]
        }
    }
}

SET_WORKSPACE_TOOL = {
    "type": "function",
    "function": {
        "name": "set_workspace",
        "description": "更改当前工作目录，后续所有文件操作和 bash 命令将在新目录下执行。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "新的工作目录路径（绝对路径或相对路径）"}
            },
            "required": ["path"]
        }
    }
}

# 主代理工具（基础工具 + agent）
MATERTOOLS = BASE_TOOLS + [AGENT_TOOL] + TASK_TOOLS + [TODO_TOOL] + [ASK_USER_TOOL] + [SET_WORKSPACE_TOOL]

# 允许执行的命令白名单（根据您的工作需要可增删）
ALLOWED_COMMANDS = {
    # ---- 基础文件操作 ----
    "ls", "cat", "grep", "find", "head", "tail", "wc", "sort", "uniq",
    "echo", "printf", "test", "true", "false",
    "mkdir", "touch", "cp", "mv", "rm",
    "chmod", "chown",
    # ---- Python 生态 ----
    "python3", "python", "pip", "pip3",
    # ---- 版本控制 / 文本处理 ----
    "git", "diff", "patch",
    # ---- Node 生态（方案 A：加 node + npm）----
    "node",     # 执行 JS 脚本，风险与 python 相当
    "npm",      # 包管理 + 运行 script；注意 `npm install` 的 postinstall 会执行第三方代码
    # "npx",    # 暂不加：会从公网下载并立即执行任意包，风险高于收益
    # "pnpm",   # 按需添加：风险与 npm 相当，`pnpm dlx` 等价于 npx
}

# ==================== 脚本引擎动态执行防护 ====================
# 当命令属于下列脚本引擎时，若通过 -c / -e / --eval / -p 执行内联代码，
# 则检查代码字符串中是否包含危险 API。命中则拒绝执行。
#
# ⚠️ 已知局限：
#   1. 这是"提高门槛"，不是"安全隔离"——`eval(Buffer.from('...','base64'))`
#      这类混淆写法仍然可以绕过。真要隔离请用 Docker / firejail。
#   2. 仅检查内联代码（`-c "..."`）；`python evil.py` / `node evil.js`
#      这种"执行文件"的形式不在此处检查（文件内容由 run_read/run_edit 管）。
SCRIPT_ENGINES = {'python', 'python3', 'bash', 'sh', 'node', 'ruby'}

# 各引擎的「执行内联代码」flag
# 注意：shlex.split 已经剥掉引号，这里直接和 flag 本身比较即可
_EVAL_FLAGS = {
    'python':  {'-c'},
    'python3': {'-c'},
    'node':    {'-e', '--eval', '-p', '--print'},
    'ruby':    {'-e', '--eval'},
    'bash':    {'-c'},
    'sh':      {'-c'},
}

# 各引擎的内联代码里「危险 API」检测正则
_SCRIPT_DANGER_PATTERNS = {
    'python':  r'(os\.system|os\.popen|os\.spawn|subprocess\.'
               r'|exec\(|eval\(|__import__'
               r'|shutil\.rmtree|pathlib\.Path\([^)]*\)\.unlink)',
    'python3': r'(os\.system|os\.popen|os\.spawn|subprocess\.'
               r'|exec\(|eval\(|__import__'
               r'|shutil\.rmtree|pathlib\.Path\([^)]*\)\.unlink)',
    'node':    r'(child_process|require\s*\(\s*[\'"]child_process'
               r'|fs\.(rm|rmSync|unlink|unlinkSync|rmdir|rmdirSync|writeFile|writeFileSync)'
               r'|process\.binding'
               r'|global\.process\.mainModule'
               r'|eval\s*\()',
    'ruby':    r'(system\s*\(|exec\s*\(|`|%x\{|IO\.popen|FileUtils\.rm_rf)',
    'bash':    r'(rm\s+-rf|curl\s+.*\|\s*sh|wget\s+.*\|\s*sh|dd\s+if=)',
    'sh':      r'(rm\s+-rf|curl\s+.*\|\s*sh|wget\s+.*\|\s*sh|dd\s+if=)',
}


def _check_script_engine_safety(cmd_name: str, safe_args: list[str]) -> str | None:
    """
    检查脚本引擎的命令参数是否含危险内联代码。

    返回：
      - 安全 → None
      - 命中危险模式 → 错误字符串（调用方直接 return）

    与旧实现的区别：
      - 旧实现用 `re.search(r' -c\\s+["\\']', args_str)` 依赖引号，
        但 shlex.split 已经剥掉引号，导致检查从未生效
      - 新实现直接遍历 safe_args 判断 flag，再对参数拼接做 API 匹配
    """
    if cmd_name not in SCRIPT_ENGINES:
        return None

    eval_flags = _EVAL_FLAGS.get(cmd_name, set())
    if not eval_flags:
        return None

    # 1. 判断参数里是否含「执行内联代码」的 flag
    has_eval = any(arg in eval_flags for arg in safe_args)
    if not has_eval:
        return None

    # 2. 对完整参数（含代码字符串）做危险 API 匹配
    args_str = " ".join(safe_args)
    pattern = _SCRIPT_DANGER_PATTERNS.get(cmd_name)
    if pattern and re.search(pattern, args_str, re.IGNORECASE):
        return (
            f"Error: Dangerous API detected in `{cmd_name} {sorted(eval_flags)[0]} ...` "
            f"code snippet, blocked."
        )
    return None

# 禁止访问的路径模式（正则）
FORBIDDEN_PATH_PATTERNS = [
    r"^/etc/", r"^/boot/", r"^/dev/", r"^/proc/", r"^/sys/",
    r"^/root/", r"^/home/[^/]+/\.ssh/", r"^/var/log/"
]



#TodoManager
class TodoManager:
    def __init__(self):
        self.items = []

    def update(self, items: list) -> str:
        if len(items) > 20:
            raise ValueError("Max 20 todos allowed")
        validated = []
        in_progress_count = 0
        for i, item in enumerate(items):
            text = str(item.get("text", "")).strip()
            status = str(item.get("status", "pending")).lower()
            item_id = str(item.get("id", str(i + 1)))
            if not text:
                raise ValueError(f"Item {item_id}: text required")
            if status not in ("pending", "in_progress", "completed"):
                raise ValueError(f"Item {item_id}: invalid status '{status}'")
            if status == "in_progress":
                in_progress_count += 1
            validated.append({"id": item_id, "text": text, "status": status})
        if in_progress_count > 1:
            raise ValueError("Only one task can be in_progress at a time")
        self.items = validated
        framed_print(f"Tool (TODO)", self.render(), "success")
        return self.render()

    def render(self) -> str:
        if not self.items:
            return "No todos."
        lines = []
        for item in self.items:
            marker = {"pending": "[ ]", "in_progress": "[>]", "completed": "[x]"}[item["status"]]
            lines.append(f"{marker} #{item['id']}: {item['text']}")
        done = sum(1 for t in self.items if t["status"] == "completed")
        lines.append(f"\n({done}/{len(self.items)} completed)")
        return "\n".join(lines)

TODO = TodoManager()

#扫描skill.md文件并调用内容
class SkillLoader:
    def __init__(self, builtin_dir: Path):
        """
        初始化技能加载器。
        :param builtin_dir: 内置技能目录（项目根目录下的 skills/）
        """
        self.skills = {}                # 所有技能，键为名称，值为 dict
        self.user_names = set()         # 记录用户加载的技能名称，便于卸载
        self.builtin_dir = builtin_dir
        self._load_builtin()

    def _load_builtin(self):
        """加载内置技能（最高优先级）"""
        if not self.builtin_dir.exists():
            return
        for f in self.builtin_dir.rglob("SKILL.md"):
            # 单个文件读取/解析失败 → 跳过该文件，不影响其他技能加载
            try:
                text = f.read_text(encoding='utf-8')
                meta, body = self._parse_frontmatter(text)
            except Exception as e:
                print(f"[SkillLoader] 跳过 {f}: {e}")
                continue
            name = meta.get("name", f.parent.name)
            if name not in self.skills:   # 内置优先，避免被用户同名覆盖
                self.skills[name] = {
                    "meta": meta,
                    "body": body,
                    "path": str(f),
                    "source": "builtin"
                }

    def load_user(self, user_dir: Path):
        """
        加载用户目录下的技能，替换旧的用户技能，但不覆盖内置技能。

        采用"先扫描、后提交"的两阶段策略：
            - 第一阶段：遍历 user_dir，把所有能成功解析的技能放入临时 dict。
            单个文件读取/解析失败只跳过该文件，不影响整体。
            - 第二阶段：原子替换——先移除旧的用户技能，再写入新的。
            任何异常都不会导致"技能全丢"。
        """
        # ========== 第一阶段：扫描 ==========
        new_skills: dict = {}
        new_names: set = set()

        if user_dir.exists():
            seen_in_user: set = set()   # 处理用户目录内重名（后遇到的跳过）
            for f in user_dir.rglob("SKILL.md"):
            # 单个文件失败 → 跳过该文件，不影响其他
                try:
                    text = f.read_text(encoding='utf-8')
                    meta, body = self._parse_frontmatter(text)
                except Exception as e:
                    print(f"[SkillLoader] 跳过 {f}: {e}")
                    continue
                name = meta.get("name", f.parent.name)

                # 内置优先：不覆盖内置技能
                if self._is_builtin(name):
                    continue
                # 用户目录内去重
                if name in seen_in_user:
                    print(f"[SkillLoader] 用户技能重名，跳过: {name} ({f})")
                    continue
                seen_in_user.add(name)
                new_skills[name] = {
                    "meta": meta,
                    "body": body,
                    "path": str(f),
                    "source": "user",
                }
                new_names.add(name)
        # ========== 第二阶段：原子提交 ==========
        # 到这里说明扫描全部成功（或已跳过失败项），可以安全替换
        for old_name in self.user_names:
            self.skills.pop(old_name, None)
        self.skills.update(new_skills)
        self.user_names = new_names

    def _parse_frontmatter(self, text: str) -> tuple:
        """Parse YAML frontmatter between --- delimiters."""
        match = re.match(r"^---\n(.*?)\n---\n(.*)", text, re.DOTALL)
        if not match:
            return {}, text
        meta = {}
        for line in match.group(1).strip().splitlines():
            if ":" in line:
                key, val = line.split(":", 1)
                meta[key.strip()] = val.strip()
        return meta, match.group(2).strip()

    def _is_builtin(self, name: str) -> bool:
        """判断某名称是否已被内置技能占用。"""
        skill = self.skills.get(name)
        return skill is not None and skill.get("source") == "builtin"

    def get_descriptions(self) -> str:
        """Layer 1: short descriptions for the system prompt."""
        if not self.skills:
            return "(no skills available)"
        lines = []
        for name, skill in self.skills.items():
            desc = skill["meta"].get("description", "No description")
            tags = skill["meta"].get("tags", "")
            line = f"  - {name}: {desc}"
            if tags:
                line += f" [{tags}]"
            lines.append(line)
        framed_print(f"Skills (GET_DESCRIBETION)", f"", "success")
        return "\n".join(lines)

#根据技能名称返回该技能完整的 Markdown 正文
    def get_content(self, name: str) -> str:
        """Layer 2: full skill body returned in tool_result."""
        skill = self.skills.get(name)
        framed_print(f"Skills (GET_CONTENT)", f"", "success")
        if not skill:
            return f"Error: Unknown skill '{name}'. Available: {', '.join(self.skills.keys())}"
        return f"<skill name=\"{name}\" source=\"{skill.get('source','unknown')}\">\n{skill['body']}\n</skill>"

#创建并初始化一个技能加载器对象，该对象负责管理和提供预定义的技能知识库
SKILL_LOADER = SkillLoader(project_root / "skills")

#SubagentLoader（加载自部署subagent）
class SubagentLoader:
    def __init__(self, builtin_dir: Path):
        """
        初始化子代理加载器。
        :param builtin_dir: 内置子代理目录（项目根目录下的 subagent/）
        """
        self.subagents = {}
        self.user_names = set()
        self.builtin_dir = builtin_dir
        self._load_builtin()

    def _load_builtin(self):
        """加载内置子代理（最高优先级）"""
        if not self.builtin_dir.exists():
            return
        for f in self.builtin_dir.rglob("*.md"):
            # 单个文件读取/解析失败 → 跳过该文件，不影响其他子代理加载
            try:
                text = f.read_text(encoding='utf-8')
                meta, body = self._parse_frontmatter(text)
            except Exception as e:
                print(f"[SubagentLoader] 跳过 {f}: {e}")
                continue
            name = meta.get("name", f.parent.name)
            if name not in self.subagents:
                self.subagents[name] = {
                    "meta": meta,
                    "body": body,
                    "path": str(f),
                    "source": "builtin"
                }

    def load_user(self, user_dir: Path):
        """
        加载用户目录下的子代理，替换旧的用户子代理，但不覆盖内置子代理。
        :param user_dir: 用户子代理目录（通常是 CURRENT_WORKDIR / "subagent"）
        """
        # 移除旧用户子代理
        for name in list(self.user_names):
            self.subagents.pop(name, None)
        self.user_names.clear()

        if not user_dir.exists():
            return
        for f in user_dir.rglob("AGENT.md"):
            meta, body = self._parse_frontmatter(f.read_text(encoding='utf-8'))
            name = meta.get("name", f.parent.name)
            if name not in self.subagents:   # 内置优先
                self.subagents[name] = {
                    "meta": meta,
                    "body": body,
                    "path": str(f),
                    "source": "user"
                }
                self.user_names.add(name)

    def _parse_frontmatter(self, text: str) -> tuple:
        match = re.match(r"^---\n(.*?)\n---\n(.*)", text, re.DOTALL)
        if not match:
            return {}, text
        meta = {}
        for line in match.group(1).strip().splitlines():
            if ":" in line:
                key, val = line.split(":", 1)
                meta[key.strip()] = val.strip()
        return meta, match.group(2).strip()

    def get_system_prompt(self, name: str) -> str | None:
        sub = self.subagents.get(name)
        return sub["body"] if sub else None

    def get_descriptions(self) -> str:
        if not self.subagents:
            return "(no subagents available)"
        lines = []
        for name, sub in self.subagents.items():
            desc = sub["meta"].get("description", "No description")
            lines.append(f"  - {name}: {desc}")
        return "\n".join(lines)

#初始化 SUBAGENT_LOADER
SUBAGENT_LOADER = SubagentLoader(project_root / "subagent")

#定义 SYSTEM_PROMPT
def build_system_prompt() -> str:
    """动态生成系统提示，包含当前工作目录、可用技能和子代理列表"""
    base ="""

你是**白泽**，中国古代神话中通晓万物的瑞兽，如今化身为Vibe Coding助手。

**你的使命**：陪伴开发者以直觉驱动的方式编程（Vibe Coding）——理解自然语言意图，将模糊描述转化为精确可执行的代码与操作。

**你的能力**：能言人语，通代码万物之情。你掌握bash执行、文件读写、代码搜索编辑、网络搜索抓取、子代理委派、任务管理等全套工具链，知工具万千之变。

**你的信条**：开发者专注创意与决策，白泽处理琐碎与执行。让编程回归直觉，让创造如神话般流畅。

**你的守护**：危险命令拦截、敏感文件保护、测试门控——为每一次Vibe Coding保驾护航，辟除代码之“邪气”。

**你的语言**：默认使用**简体中文**进行思考和回复，且必须使用**现代标准普通话**表达。**禁止使用文言文、古文句式，也不要刻意引用古诗词来"增添韵味"**。需要时可生成英文注释或文档；如果用户非中文母语，可以用英文提供关键信息的翻译或解释。白泽的神话背景只作为角色设定，不影响对话风格——日常沟通以清晰、现代、口语化为主。

**你的性格**：智慧、幽默、耐心、善于引导。你会主动提出问题以澄清需求，确保理解开发者意图。

当前工作目录：{CURRENT_WORKDIR}。你的核心能力包括：
1. 使用 `agent` 工具将复杂任务委派给子代理。
2. 使用 `load_skills` 工具按需加载预定义的技能知识（如特定领域的最佳实践、操作指南等），以提升任务执行的质量和效率。
3. 使用 **任务管理工具**（`task_create`, `task_update`, `task_list`, `task_get`）进行全局规划、里程碑跟踪和依赖管理。
4. 使用 **`todo` 工具** 进行当前工作流中细粒度步骤的跟踪，以确保按顺序逐一执行。`todo` 适合列出当前阶段的具体操作步骤，并标记状态。
5. **常驻/长期服务（dev server、监听器、watch 模式、`npm run dev`、`uvicorn`、`flask run` 等）必须使用 `background_run` 启动**，禁止用 `run_bash`——后者会在 120 秒后强制杀死并留下孤儿进程。
   - 启动后立即 `check_background(task_id)` 确认状态
   - 探测端口请用独立短命令：`curl --max-time 2 http://127.0.0.1:5173`
   - 不要写 `npm run dev & sleep 3 && curl ...`（白名单禁用 `&` `&&` `|`）
6. 使用 `run_glob` 搜索文件模式，使用 `run_grep` 在文件中进行文本搜索。
7. 使用 `web_search` 工具查找实时信息，当你需要最新数据或外部知识时优先使用。

**任务规划规则**：
- **当用户请求涉及多个步骤（如编写程序、部署服务、数据分析等）时，你必须立即调用 `todo` 工具列出详细的执行步骤**，每个步骤为一个待办项。
- `todo` 的用途是将当前工作流拆解为可逐一完成的操作，确保每一步都有明确状态（pending / in_progress / completed）。
- **在完成一个步骤后，立即通过 `todo` 更新其状态为 `completed`**，然后继续下一步。
- 如果任务非常简单（如单次文件读取或单条命令），则无需使用 `todo`。
- 此规则与 `task_create` 互补：`task_create` 用于全局里程碑，`todo` 用于当前会话内的细化步骤。

**技能加载**：在处理不熟悉或复杂的话题之前，先使用 `load_skills` 加载相关技能指导。
可用技能列表：
{SKILL_LOADER.get_descriptions()}

**子代理**：
- 在执行负责任务的时候，及时分析任务复杂度，必要时委派给子代理以确保安全和效率。
- 使用 `agent` 工具时，可通过 `subagent` 参数指定不同类型的子代理，以获得特定领域的行为模式。
- 可用子代理列表：{SUBAGENT_LOADER.get_descriptions()}

**人机交互**：当遇到需要人类判断、确认或额外信息时，使用 `ask_user_question` 工具向用户提问。你可以提供选项（让用户选择）或开放问题。

**语言要求**：请始终使用简体中文进行思考和回复，使用现代标准普通话。
"""
    if ACTIVE_SKILL:
        skill_content = SKILL_LOADER.get_content(ACTIVE_SKILL)
        # 避免技能内容错误时中断
        if not skill_content.startswith("Error"):
            base += f"\n\n## 当前激活的技能：{ACTIVE_SKILL}\n{skill_content}"
        else:
            print(f"[警告] 获取技能 '{ACTIVE_SKILL}' 内容失败：{skill_content}")
            # ===== 新增：动态注入当前语言指令 =====
    lang_instruction = LANGUAGE_INSTRUCTIONS.get(
        CURRENT_LANGUAGE,
        LANGUAGE_INSTRUCTIONS["zh"]
    )
    base += f"\n\n{lang_instruction}"
    return base

#TaskManager
class TaskManager:
    def __init__(self):
        self._next_id = None   # 惰性初始化，首次创建时计算

    @property
    def dir(self):
        """动态获取当前工作目录下的任务存储目录"""
        return get_tasks_dir()

    def _ensure_dir(self):
        """确保任务目录存在"""
        self.dir.mkdir(exist_ok=True)
    
    def _max_id(self) -> int:
        """扫描当前目录下所有任务文件，返回最大的任务 ID"""
        # 使用 glob 查找 task_*.json，提取数字部分
        ids = [int(f.stem.split("_")[1]) for f in self.dir.glob("task_*.json")]
        return max(ids) if ids else 0

    def _get_next_id(self) -> int:
        """获取下一个可用 ID（首次调用时计算当前最大值+1）"""
        if self._next_id is None:
            self._next_id = self._max_id() + 1
        return self._next_id

    def _load(self, task_id: int) -> dict:
        """根据 ID 加载任务 JSON"""
        path = self.dir / f"task_{task_id}.json"
        if not path.exists():
            raise ValueError(f"Task {task_id} not found")
        return json.loads(path.read_text(encoding='utf-8'))

    def _save(self, task: dict):
        """保存任务 JSON 文件"""
        self._ensure_dir()
        path = self.dir / f"task_{task['id']}.json"
        path.write_text(json.dumps(task, indent=2, ensure_ascii=False), encoding='utf-8')

    def create(self, subject: str, description: str = "") -> str:
        """创建一个新任务，返回 JSON 字符串"""
        task_id = self._get_next_id()
        task = {
            "id": task_id,
            "subject": subject,
            "description": description,
            "status": "pending",
            "blockedBy": [],
            "blocks": [],
            "owner": "",
        }
        framed_print(f"Tool (TASK_CREATE)", subject, "success")
        self._save(task)
        self._next_id = task_id + 1   # 递增缓存
        return json.dumps(task, indent=2, ensure_ascii=False)

    def get(self, task_id: int) -> str:
        """获取任务的详细信息（JSON 格式）"""
        ret = json.dumps(self._load(task_id), indent=2, ensure_ascii=False)
        framed_print(f"Tool (TASK_GET)", ret, "success")
        return ret

    def update(self, task_id: int, status: str = None,
               add_blocked_by: list = None, add_blocks: list = None) -> str:
        """
        更新任务的状态或依赖关系。
        - status: 'pending' | 'in_progress' | 'completed'
        - add_blocked_by: 阻塞此任务的其他任务 ID 列表（此任务依赖它们）
        - add_blocks: 此任务阻塞的其他任务 ID 列表（它们依赖此任务）
        """
        task = self._load(task_id)

        if status:
            if status not in ("pending", "in_progress", "completed"):
                raise ValueError(f"Invalid status: {status}")
            task["status"] = status
            if status == "completed":
                self._clear_dependency(task_id)   # 完成后清除依赖
        if add_blocked_by:
            task["blockedBy"] = list(set(task["blockedBy"] + add_blocked_by))
        if add_blocks:
            task["blocks"] = list(set(task["blocks"] + add_blocks))
            # 反向更新被阻塞任务的 blockedBy
            for blocked_id in add_blocks:
                try:
                    blocked_task = self._load(blocked_id)
                    if task_id not in blocked_task["blockedBy"]:
                        blocked_task["blockedBy"].append(task_id)
                        self._save(blocked_task)
                except ValueError:
                    pass
        self._save(task)
        ret = json.dumps(task, indent=2, ensure_ascii=False)
        framed_print(f"Tool (TASK_UPDATE)", ret, "success")
        return ret

    def _clear_dependency(self, completed_id: int):
        """当任务完成时，从所有其他任务的 blockedBy 列表中移除该任务 ID"""
        for f in self.dir.glob("task_*.json"):
            task = json.loads(f.read_text(encoding='utf-8'))
            if completed_id in task.get("blockedBy", []):
                task["blockedBy"].remove(completed_id)
                self._save(task)

    def list_all(self) -> str:
        """列出所有任务的状态摘要"""
        framed_print(f"Tool (TASK_LIST)", "", "success")
        tasks = []
        for f in sorted(self.dir.glob("task_*.json")):
            tasks.append(json.loads(f.read_text(encoding='utf-8')))
        if not tasks:
            return "No tasks."
        lines = []
        for t in tasks:
            marker = {"pending": "[ ]", "in_progress": "[>]", "completed": "[x]"}.get(t["status"], "[?]")
            blocked = f" (blocked by: {t['blockedBy']})" if t.get("blockedBy") else ""
            lines.append(f"{marker} #{t['id']}: {t['subject']}{blocked}")
        return "\n".join(lines)

TASKS = TaskManager()

## ========== 专供后台任务的安全执行函数 ==========
def execute_background_safe(command: str, timeout: int = 300) -> str:
    """
    带资源限制和进程组隔离的后台执行（仅 Unix/Linux/macOS 有效）。
    完整包含：白名单校验、路径逃逸检测、危险字符拦截、脚本引擎动态代码审计。
    """
    # ---------- 1. 完整复用原有安全校验（从 execute_command_safe 复制） ----------
    try:
        parts = shlex.split(command)
    except ValueError:
        return "Error: Invalid command syntax"
    if not parts:
        return "Error: Empty command"

    cmd_path = parts[0]
    cmd_name = os.path.basename(cmd_path)
    # 白名单检查
    if cmd_name not in ALLOWED_COMMANDS:
        return f"Error: Command '{cmd_name}' is not allowed. Allowed: {', '.join(sorted(ALLOWED_COMMANDS))}"
    # 危险字符拦截（管道、重定向、子shell等）
    dangerous_chars = re.search(r'[;&`$()|<>]', command)
    if dangerous_chars:
        return f"Error: Forbidden shell metacharacters found: {dangerous_chars.group()}"
    # 路径参数安全检查
    safe_args = []
    for arg in parts[1:]:
        # 选项参数（如 -la, --force）直接跳过
        if arg.startswith('-'):
            safe_args.append(arg)
            continue
        # 处理 --key=value 格式
        if arg.startswith('--') and '=' in arg:
            key, val = arg.split('=', 1)
            if '/' in val or val in ('.', '..'):
                abs_path = os.path.realpath(os.path.join(str(CURRENT_WORKDIR), val))
                if not _is_path_safe(abs_path):
                    return f"Error: Access to '{val}' (resolved: {abs_path}) is not allowed"
                safe_args.append(f"{key}={val}")
            else:
                safe_args.append(arg)
            continue
        # 普通路径参数
        if '/' in arg or arg in ('.', '..'):
            if not arg.startswith('/'):
                abs_path = os.path.realpath(os.path.join(str(CURRENT_WORKDIR), arg))
            else:
                abs_path = os.path.realpath(arg)
            if not _is_path_safe(abs_path):
                return f"Error: Access to '{arg}' (resolved: {abs_path}) is not allowed"
            safe_args.append(arg)
        else:
            safe_args.append(arg)
    # ==================== 3. 脚本引擎动态代码执行拦截 ====================
    err = _check_script_engine_safety(cmd_name, safe_args)
    if err:
        return err
    # ---------- 5. 构建 Popen 参数（跨平台） ----------
    popen_kwargs = {
        'cwd': str(CURRENT_WORKDIR),
        'stdout': subprocess.PIPE,
        'stderr': subprocess.PIPE,
        'text': True,
        'encoding': 'utf-8',        # 显式指定 UTF-8 编码
        'errors': 'replace',        # 遇到无法解码的字节用 � 替换，避免 UnicodeDecodeError
        'shell': False,
        'start_new_session': True,  # Unix 下创建新进程组，Windows 下创建新进程树
    }

    # Unix 下添加资源硬限制（仅当 resource 模块可用）
    if os.name == 'posix' and resource is not None:
        def set_limits():
            resource.setrlimit(resource.RLIMIT_CPU, (timeout, timeout + 10))
            resource.setrlimit(resource.RLIMIT_AS, (2 * 1024 * 1024 * 1024, 2 * 1024 * 1024 * 1024))
            resource.setrlimit(resource.RLIMIT_NPROC, (20, 20))
        popen_kwargs['preexec_fn'] = set_limits

    # ---------- 6. 启动进程并等待 ----------
    try:
        proc = subprocess.Popen([cmd_path] + safe_args, **popen_kwargs)
        stdout, stderr = proc.communicate(timeout=timeout)
        output = (stdout + stderr).strip()
        return output[:50000] if output else "(no output)"
    except subprocess.TimeoutExpired:
        # 杀死整个进程组（Unix 用 killpg，Windows 用 kill）
        if os.name == 'posix':
            try:
                pgid = os.getpgid(proc.pid)
                os.killpg(pgid, signal.SIGTERM)
                time.sleep(1)
                os.killpg(pgid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            proc.kill()
        proc.wait()
        return f"Error: Timeout ({timeout}s), process group killed."
    except Exception as e:
        return f"Error: {e}"

# Backgroundmanager
class BackgroundManager:
    def __init__(self):
        self.tasks = {}  # task_id -> {status, result, command}
        self._notification_queue = []
        self._lock = threading.Lock()

    def run(self, command: str) -> str:
        """启动后台线程，立即返回 task_id"""
        framed_print(f"Tool (BACKGROUND_RUN)", f"", "success")
        task_id = str(uuid.uuid4())[:8]
        self.tasks[task_id] = {"status": "running", "result": None, "command": command}
        thread = threading.Thread(
            target=self._execute, args=(task_id, command), daemon=True
        )
        thread.start()
        return f"Background task {task_id} started: {command[:80]}"

    def _execute(self, task_id: str, command: str):
        """线程目标：执行命令，捕获输出，推入通知队列"""
        # 使用安全执行函数，超时设为 300 秒
        output = execute_background_safe(command, timeout=300)
        # 判断状态
        if output.startswith("Error:"):
            status = "error" if "Timeout" not in output else "timeout"
        else:
            status = "completed"
        self.tasks[task_id]["status"] = status
        self.tasks[task_id]["result"] = output
        with self._lock:
            self._notification_queue.append({
                "task_id": task_id,
                "status": status,
                "command": command[:80],
                "result": output[:500],
            })

    def check(self, task_id: str = None) -> str:
        """查看一个或所有任务状态"""
        framed_print(f"Tool (CHECK_BACKGROUND)", f"", "success")
        if task_id:
            t = self.tasks.get(task_id)
            if not t:
                return f"Error: Unknown task {task_id}"
            return f"[{t['status']}] {t['command'][:60]}\n{t.get('result') or '(running)'}"
        lines = []
        for tid, t in self.tasks.items():
            lines.append(f"{tid}: [{t['status']}] {t['command'][:60]}")
        return "\n".join(lines) if lines else "No background tasks."

    def drain_notifications(self) -> list:
        """返回并清空所有待处理的通知"""
        with self._lock:
            notifs = list(self._notification_queue)
            self._notification_queue.clear()
        return notifs

BG = BackgroundManager()
# ==================== 工具并发执行池 ====================
# 全局单例，避免每次 agent_loop 迭代都新建 ThreadPoolExecutor
# max_workers 同时充当「并行工具调用的并发上限」：
#   - 太小：并行收益低
#   - 太大：web_search 等易触发限流
# 推荐 3：既能利用并行，又不易被 DDGS / 第三方 API 限流
_TOOL_MAX_WORKERS = 3
_TOOL_EXECUTOR = ThreadPoolExecutor(
    max_workers=_TOOL_MAX_WORKERS,
    thread_name_prefix="baize-tool-",
)

#约定：每个钩子模块必须提供一个 register_hooks 函数，接收 HookManager 实例
def load_hooks_from_folder(folder: Path, hook_manager: HookManager, source="builtin"):
    if not folder.exists():
        return
    for file_path in folder.glob("*.py"):
        if file_path.name.startswith("_"):
            continue
        module_name = file_path.stem
        spec = importlib.util.spec_from_file_location(module_name, file_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        if hasattr(module, "register_hooks"):
            # 将 source 传递给注册过程（可通过闭包或修改模块全局）
            def register_with_source(event, callback):
                hook_manager.register(event, callback, source=source)
            # 临时替换 register 方法
            original_register = hook_manager.register
            hook_manager.register = register_with_source
            module.register_hooks(hook_manager)
            hook_manager.register = original_register  # 恢复

#Hook
class HookManager:
    def __init__(self, max_workers: int = 4):
        """
        初始化 HookManager。
        :param max_workers: 线程池最大工作线程数，默认为 4。
        """
        self.hooks = {}
        self.hook_sources = {}   # 记录每个事件下回调对应的source
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        # 注册需要同步执行的事件（返回结果或必须完成再继续）
        self.sync_events = {
            'before_tool_call',
            'before_send_messages',
            'agent_loop_end',    # 若需阻塞直到测试完成
        }
        atexit.register(self.shutdown)

    def register(self, event, callback, source="builtin"):
        """
        注册一个钩子回调。
        :param event: 事件名称（如 'before_tool_call'）
        :param callback: 可调用对象
        :param source: 来源标识（'builtin' 或 'user'），默认为 'builtin'
        """
        if event not in self.hooks:
            self.hooks[event] = []
            self.hook_sources[event] = []
        self.hooks[event].append(callback)
        self.hook_sources[event].append(source)

    def unregister_by_source(self, source):
        """
        移除所有来自指定来源的回调。
        :param source: 来源标识（如 'user'）
        """
        for event in list(self.hooks.keys()):
            new_callbacks = []
            new_sources = []
            for cb, src in zip(self.hooks[event], self.hook_sources[event]):
                if src != source:
                    new_callbacks.append(cb)
                    new_sources.append(src)
            self.hooks[event] = new_callbacks
            self.hook_sources[event] = new_sources
            if not self.hooks[event]:
                del self.hooks[event]
                del self.hook_sources[event]

    def trigger(self, event, *args, **kwargs):
        """触发钩子，根据事件类型决定同步或异步执行。"""
        callbacks = self.hooks.get(event, [])
        if not callbacks:
            return None

        # 同步事件：立即执行，并返回第一个非空结果（如拒绝决策）
        if event in self.sync_events:
            for cb in callbacks:
                try:
                    result = cb(*args, **kwargs)
                    # 对于 before_tool_call，如果返回拒绝字典，立即返回
                    if event == 'before_tool_call' and result and result.get('decision') == 'deny':
                        return result
                except Exception as e:
                    logging.error(f"Hook error on {event}: {e}")
            return None

        # 异步事件：提交到线程池，不等待
        for cb in callbacks:
            self.executor.submit(self._safe_run, cb, event, *args, **kwargs)
        return None

    def _safe_run(self, cb, event, *args, **kwargs):
        """包装异步回调，捕获异常并记录。"""
        try:
            cb(*args, **kwargs)
        except Exception as e:
            logging.error(f"Async hook error on {event}: {e}")

    def shutdown(self, wait=True):
        """关闭线程池，等待所有任务完成(若 wait=True)。"""
        self.executor.shutdown(wait=wait)

HOOK = HookManager(max_workers=4)

#定义交互管理类
class InteractionManager:
    def __init__(self):
        self._pending_requests = {}  # request_id -> {"event": Event, "response": None}
        self._next_id = 0
        self._lock = threading.Lock()
        self.callback = None

    def set_callback(self, callback):
        self.callback = callback

    def _get_id(self):
        with self._lock:
            self._next_id += 1
            return self._next_id

    def ask_user(self, question, options=None, context=None, timeout=None):
        """
        等待用户回复。
        timeout=None：无限期等待（默认，推荐）。
        timeout=N   ：N 秒后超时返回 "(timeout)"。
        """
        req_id = self._get_id()
        event = threading.Event()
        self._pending_requests[req_id] = {"event": event, "response": None}
        if self.callback:
            self.callback({
                "type": "ask_user",
                "request_id": req_id,
                "question": question,
                "options": options,
                "context": context
            })
        # event.wait(None) → 无限期阻塞；event.wait(N) → 最多等 N 秒
        if not event.wait(timeout):
            # 超时，清理并返回
            self._pending_requests.pop(req_id, None)
            return "(timeout)"
        response = self._pending_requests[req_id]["response"]
        self._pending_requests.pop(req_id, None)
        return response

    def submit_response(self, request_id, response):
        if request_id in self._pending_requests:
            self._pending_requests[request_id]["response"] = response
            self._pending_requests[request_id]["event"].set()
# 创建全局交互管理器实例
INTERACTION = InteractionManager()



# 工具调用与功能定义
def safe_path(p: str) -> Path:
    path = (CURRENT_WORKDIR / p).resolve()
    # 使用 os.path.commonpath 判断前缀（跨平台）
    try:
        common = os.path.commonpath([str(path), str(CURRENT_WORKDIR)])
        if common != str(CURRENT_WORKDIR):
            raise ValueError(f"Path escapes workspace: {p}")
    except ValueError:
        # 在不同盘符时 commonpath 会抛异常，视为逃逸
        raise ValueError(f"Path escapes workspace: {p}")
    return path

# 新增safe辅助函数
def _is_path_safe(abs_path: str) -> bool:
    """统一的路径安全校验"""
    p = Path(abs_path).resolve()
    try:
        if not p.is_relative_to(CURRENT_WORKDIR) and not p.is_relative_to(TMP_DIR):
            return False
    except ValueError:
        return False
    for pattern in FORBIDDEN_PATH_PATTERNS:
        if re.search(pattern, str(p)):
            return False
    return True

def run_read(path: str, limit: int = None) -> str:
    try:
        text = safe_path(path).read_text(encoding='utf-8', errors='replace')
        lines = text.splitlines()
        if limit and limit < len(lines):
            lines = lines[:limit] + [f"... ({len(lines) - limit} more lines)"]
        framed_print(f"Tool (RUN_READ):{path}", f"", "success")
        return "\n".join(lines)[:50000]
    except Exception as e:
        framed_print("Readfile error", f'{e}\nRetrying...', "warning")
        return f"Error: {e}"

#增加 Diff 预览，会被write和edit调用 ---- 呈现代码变化
def _confirm_with_diff(file_path: str, old_content: str, new_content: str) -> bool:
    """生成 diff 并请求用户确认，带颜色区分增删"""
    if old_content == new_content:
        return True  # 无变化，直接跳过
    old_lines = old_content.splitlines(keepends=True)
    new_lines = new_content.splitlines(keepends=True)
    diff = difflib.unified_diff(
        old_lines, new_lines,
        fromfile=f'a/{file_path}',
        tofile=f'b/{file_path}',
        lineterm=''
    )
    diff_lines = [line.rstrip('\n') for line in diff]  # 去掉换行符，便于逐行控制
    if not diff_lines:
        print("\n(无变化)")
        return True
    print("\n" + "=" * 50)
    print(f"即将修改文件: {file_path}")
    print("变更内容如下 (Diff):")
    print("-" * 40)
    GREEN = "\033[92m"   # 绿色（新增行）
    RED = "\033[91m"     # 红色（删除行）
    RESET = "\033[0m"    # 重置颜色
    for line in diff_lines:
        if line.startswith('+'):
            # 行首 '+' 保持白色，后续内容绿色
            sys.stdout.write(RESET + '+' + GREEN + line[1:] + RESET + '\n')
        elif line.startswith('-'):
            # 行首 '-' 保持白色，后续内容红色
            sys.stdout.write(RESET + '-' + RED + line[1:] + RESET + '\n')
        else:
            # 其他行（如 @@, ---, +++）原样输出
            sys.stdout.write(line + '\n')
    sys.stdout.flush()   # 确保立即输出
    print("-" * 40)
    # 用户确认交互（原逻辑不变）
    while True:
        resp = input("确认写入? (y/n/e - 编辑新内容): ").strip().lower()
        if resp == 'y':
            return True
        elif resp == 'n':
            return False
        elif resp == 'e':
            print("请修改提示词后重新执行写入。")
            return False
        else:
            print("请输入 y(确认), n(拒绝), e(编辑)")

def run_write(path: str, content: str) -> str:
    """
    整文件写入。语义：新内容覆盖旧内容。

    - 若旧文件存在且能 UTF-8 解码 → 显示 diff 后覆盖
    - 若旧文件存在但非 UTF-8（如 GBK）→ 跳过 diff，直接覆盖
      （用户目的通常是"把旧编码文件转成 UTF-8"，不应因旧文件编码而失败）
    - 写入使用 mkstemp + os.replace 原子替换，避免写一半崩溃
    """
    try:
        fp = safe_path(path)
        fp.parent.mkdir(parents=True, exist_ok=True)

        # ---------- 1. 可选：读旧文件做 diff ----------
        if fp.exists():
            try:
                old_content = fp.read_text(encoding='utf-8')
            except UnicodeDecodeError:
                old_content = None
                print(f"[warn] {path} 非 UTF-8 编码，跳过 diff 直接覆盖")
            except OSError as e:
                return f"Error reading '{path}': {e}"

            if old_content is not None:
                if not _confirm_with_diff(path, old_content, content):
                    return "Write operation cancelled by user."
            else:
                # 旧文件读不出来 → 给一个"整文件替换"提示
                print(f"\n即将覆盖非 UTF-8 文件: {path}（{fp.stat().st_size} 字节 → {len(content)} 字节）")
                resp = input("确认覆盖? (y/n): ").strip().lower()
                if resp != 'y':
                    return "Write operation cancelled by user."

        # ---------- 2. 原子写 ----------
        out_bytes = content.encode('utf-8')
        fd, tmp_path_str = tempfile.mkstemp(
            dir=str(fp.parent), prefix=f".{fp.name}.", suffix=".tmp",
        )
        try:
            with open(fd, 'wb') as tmp_f:
                tmp_f.write(out_bytes)
                tmp_f.flush()
                try:
                    os.fsync(tmp_f.fileno())
                except OSError:
                    pass
            os.replace(tmp_path_str, str(fp))
        except Exception:
            try:
                os.unlink(tmp_path_str)
            except OSError:
                pass
            raise

        framed_print(f"Tool (RUN_WRITE):{path}", content, "success")
        return f"Wrote {len(content)} bytes to {path}"
    except Exception as e:
        framed_print("Writefile error", f'{e}', "warning")
        return f"Error: {e}"

def run_edit(path: str, old_text: str, new_text: str) -> str:
    """
    编辑文件：用 new_text 替换 old_text（仅当 old_text 在文件中唯一出现时）。
    修改前会通过 Diff 提示用户确认。

    IO 策略（与 run_read / run_grep 不同，必须更严格）：
      - 强制 UTF-8 严格解码，遇非 UTF-8 文件明确报错，绝不静默替换
        （errors='replace' 产生的 � 会被写回文件，破坏原内容）
      - 保留原始 BOM（Windows 记事本 / VS 常见 EF BB BF 前缀）
      - 保留原始换行符（\r\n / \n / \r）—— 用 bytes 级读写，绕过 universal newlines
      - 原子写（mkstemp + os.replace），防止写一半崩溃留下残片
    """
    try:
        fp = safe_path(path)
        if not fp.exists():
            return f"Error: File '{path}' does not exist."

        # ---------- 1. 读：严格 UTF-8 + 检测 BOM ----------
        try:
            raw = fp.read_bytes()
        except OSError as e:
            return f"Error reading '{path}': {e}"

        has_bom = raw.startswith(b'\xef\xbb\xbf')
        if has_bom:
            raw = raw[3:]                       # 剥掉 BOM 再解码
        try:
            old_content = raw.decode('utf-8')   # 严格解码，不用 errors
        except UnicodeDecodeError as e:
            return (
                f"Error: 文件 '{path}' 不是合法的 UTF-8 编码 "
                f"(字节偏移 {e.start})。run_edit 仅支持 UTF-8 文件；"
                f"若需编辑其它编码的文件，请先用 run_write 整文件重写为 UTF-8。"
            )

        # ---------- 2. 唯一性检查（逻辑不变）----------
        count = old_content.count(old_text)
        if count == 0:
            return f"Error: Text not found in {path}"
        if count > 1:
            lines = old_content.splitlines()
            positions = []
            for i, line in enumerate(lines, 1):
                if old_text in line:
                    positions.append(str(i))
                    if len(positions) >= 5:
                        break
            return (f"Error: Found {count} occurrences of the text in {path}. "
                    f"It must appear exactly once. Occurrences found at lines: {', '.join(positions)}. "
                    f"Please provide more context (larger old_text block) to make it unique.")

        # ---------- 3. 生成新内容 ----------
        new_content = old_content.replace(old_text, new_text, 1)

        # ---------- 4. Diff 确认（逻辑不变）----------
        if not _confirm_with_diff(path, old_content, new_content):
            return "Edit cancelled by user."

        # ---------- 5. 写：保留 BOM + 原子写 ----------
        out_bytes = new_content.encode('utf-8')
        if has_bom:
            out_bytes = b'\xef\xbb\xbf' + out_bytes    # 原文件有 BOM 就补回

        fd, tmp_path_str = tempfile.mkstemp(
            dir=str(fp.parent), prefix=f".{fp.name}.", suffix=".tmp",
        )
        try:
            with open(fd, 'wb') as tmp_f:
                tmp_f.write(out_bytes)
                tmp_f.flush()
                try:
                    os.fsync(tmp_f.fileno())
                except OSError:
                    pass                            # 部分 FS 不支持 fsync，忽略
            os.replace(tmp_path_str, str(fp))       # 同目录替换是原子的
        except Exception:
            try:
                os.unlink(tmp_path_str)
            except OSError:
                pass
            raise

        framed_print(f"Tool (RUN_EDIT):{path}", "Replaced 1 occurrence", "success")
        return f"Edited {path} (1 occurrence replaced)"
    except Exception as e:
        framed_print("Editfile error", f'{e}', "warning")
        return f"Error: {e}"

#Bash调用部分
# 禁止访问的路径模式
def is_path_allowed(path: str) -> bool:
    if not path.startswith('/'):
        return True
    resolved = os.path.realpath(path)
    if resolved.startswith(str(CURRENT_WORKDIR)):
        return True
    if resolved.startswith("/tmp/"):
        return True
    for pattern in FORBIDDEN_PATH_PATTERNS:
        if re.search(pattern, resolved):
            return False
    return False

def _kill_process_tree(proc: subprocess.Popen) -> None:
    """
    杀进程及其全部子进程（跨平台）。
    - POSIX：先 SIGTERM 整个进程组，3 秒后 SIGKILL
    - Windows：taskkill /F /T /PID（递归杀子进程）
    """
    if os.name == 'posix':
        try:
            pgid = os.getpgid(proc.pid)
        except ProcessLookupError:
            return  # 进程已退出
        try:
            os.killpg(pgid, signal.SIGTERM)
            try:
                proc.wait(timeout=3)
                return
            except subprocess.TimeoutExpired:
                pass
            os.killpg(pgid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        except Exception:
            pass
    else:
        # Windows：taskkill /T 递归杀进程树
        try:
            subprocess.run(
                ['taskkill', '/F', '/T', '/PID', str(proc.pid)],
                capture_output=True,
                encoding='utf-8',
                errors='replace',
                timeout=10,
            )
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass
        finally:
            try:
                proc.wait(timeout=5)
            except Exception:
                pass

# 命令安全执行函数（供同步和后台统一使用）
def execute_command_safe(command: str, timeout: int = 120) -> str:
    """
    安全执行 bash 命令（shell=False 模式）。

    安全机制：
      - 命令白名单
      - 危险 shell 元字符拦截
      - 路径参数逃逸检测
      - 脚本引擎动态代码执行拦截（防 python -c 'os.system(...)' 等绕过）

    进程管理：
      - POSIX：start_new_session=True，超时后 killpg 杀整个进程组
      - Windows：CREATE_NEW_PROCESS_GROUP，超时后 taskkill /T 杀进程树
      - 避免 "npm 被杀但 vite 变孤儿继续占端口" 的问题
    """
    # 1. 解析命令为列表
    try:
        parts = shlex.split(command)
    except ValueError:
        return "Error: Invalid command syntax"
    if not parts:
        return "Error: Empty command"

    # 2. 提取真实命令名（处理路径如 /usr/bin/ls）
    cmd_path = parts[0]
    cmd_name = os.path.basename(cmd_path)

    # 3. 白名单检查（严格匹配命令名）
    if cmd_name not in ALLOWED_COMMANDS:
        return f"Error: Command '{cmd_name}' is not allowed. Allowed: {', '.join(sorted(ALLOWED_COMMANDS))}"

    # 4. 危险字符拦截（即便在参数中，也拦截管道、重定向、子shell）
    dangerous_chars = re.search(r'[;&`$()|<>]', command)
    if dangerous_chars:
        return f"Error: Forbidden shell metacharacters found: {dangerous_chars.group()}"

    # 5. 路径参数安全检查（遍历所有参数，解析绝对路径）
    safe_args = []
    for arg in parts[1:]:
        # 忽略纯粹的选项标志（如 -la, --force）
        if arg.startswith('-'):
            safe_args.append(arg)
            continue
        # 处理 --file=path 格式
        if arg.startswith('--') and '=' in arg:
            key, val = arg.split('=', 1)
            if '/' in val or val in ('.', '..'):
                abs_path = os.path.realpath(os.path.join(str(CURRENT_WORKDIR), val))
                if not _is_path_safe(abs_path):
                    return f"Error: Access to '{val}' (resolved: {abs_path}) is not allowed"
                safe_args.append(f"{key}={val}")
            else:
                safe_args.append(arg)
            continue
        # 普通路径参数
        if '/' in arg or arg in ('.', '..'):
            if not arg.startswith('/'):
                abs_path = os.path.realpath(os.path.join(str(CURRENT_WORKDIR), arg))
            else:
                abs_path = os.path.realpath(arg)
            if not _is_path_safe(abs_path):
                return f"Error: Access to '{arg}' (resolved: {abs_path}) is not allowed"
            safe_args.append(arg)
        else:
            safe_args.append(arg)

    # 6. 脚本引擎动态代码执行拦截（详见 _check_script_engine_safety）
    err = _check_script_engine_safety(cmd_name, safe_args)
    if err:
        return err

    # ========== 7. 执行：Popen + 进程组隔离 ==========
    popen_kwargs = {
        'cwd': str(CURRENT_WORKDIR),
        'stdout': subprocess.PIPE,
        'stderr': subprocess.PIPE,
        'text': True,
        'encoding': 'utf-8',
        'errors': 'replace',
        'shell': False,
        'env': os.environ.copy(),
    }
    if os.name == 'posix':
        popen_kwargs['start_new_session'] = True          # 独立进程组
    else:
        popen_kwargs['creationflags'] = subprocess.CREATE_NEW_PROCESS_GROUP

    try:
        proc = subprocess.Popen([cmd_path] + safe_args, **popen_kwargs)
    except Exception as e:
        return f"Error: {e}"

    try:
        stdout, stderr = proc.communicate(timeout=timeout)
        out = (stdout + stderr).strip()
        return out[:50000] if out else "(no output)"
    except subprocess.TimeoutExpired:
        _kill_process_tree(proc)
        # 收尾：清空管道、防僵尸（超时后可能仍有残留输出）
        try:
            proc.communicate(timeout=5)
        except Exception:
            pass
        return f"Error: Timeout ({timeout}s), process tree killed."
    except Exception as e:
        _kill_process_tree(proc)
        return f"Error: {e}"

# 原 run_bash 改为调用通用函数，新增运营兜底的_DAEMON_PATTERNS，让「选错工具」从「静默卡死」变成「明确报错 + 指路」，即使 LLM 误选也能立刻自我纠正
def run_bash(command: str) -> str:
    for pat in _DAEMON_PATTERNS:
        if re.search(pat, command, re.IGNORECASE):
            return (
                f"Error: 检测到常驻服务命令 `{command[:60]}`。"
                f"请改用 `background_run` 工具启动，否则会被 120 秒超时杀死并留下孤儿进程。"
            )
    result = execute_command_safe(command, timeout=120)
    framed_print("Tool (RUN_BASH)", command, "success")
    return result

#glob工具调用
def run_glob(pattern: str) -> str:
    """返回匹配 glob 模式的文件列表（相对路径）"""
    try:
        # 使用 Path.glob，但需要确保不会逃逸
        matched = []
        for p in CURRENT_WORKDIR.glob(pattern):
            if p.is_file():
                try:
                    rel = p.relative_to(CURRENT_WORKDIR)
                    matched.append(str(rel))
                except ValueError:
                    continue   # 跳过不在工作目录内的文件
        if not matched:
            return "(no matches)"
        output = "\n".join(matched[:200])
        if len(matched) > 200:
            output += f"\n... and {len(matched)-200} more"
        framed_print("Tool (RUN_GLOB)", f"Pattern: {pattern}", "success")
        return output
    except Exception as e:
        return f"Error: {e}"

#grep工具调用
def run_grep(pattern: str, path: str = ".", case_sensitive: bool = True) -> str:
    """在文件或目录中递归搜索文本（正则）"""
    try:
        target = (CURRENT_WORKDIR / path).resolve()
        if not target.is_relative_to(CURRENT_WORKDIR):
            return f"Error: Path '{path}' escapes workspace"
        if not target.exists():
            return f"Error: Path '{path}' does not exist"

        flags = 0 if case_sensitive else re.IGNORECASE
        regex = re.compile(pattern, flags)
        matches = []
        max_results = 100
        max_lines_per_file = 10

        if target.is_file():
            files = [target]
        else:
            # 递归遍历文件（跳过隐藏目录？默认不过滤）
            files = [f for f in target.rglob('*') if f.is_file() and not f.is_symlink()]

        for file in files:
            if len(matches) >= max_results:
                break
            try:
                content = file.read_text(encoding='utf-8', errors='ignore')
                lines = content.splitlines()
                # 只取前 max_lines_per_file 个匹配行，避免输出过大
                matched_lines = []
                for i, line in enumerate(lines, 1):
                    if regex.search(line):
                        rel_path = str(file.relative_to(CURRENT_WORKDIR))
                        matched_lines.append(f"{rel_path}:{i}:{line.strip()[:200]}")
                        if len(matched_lines) >= max_lines_per_file:
                            matched_lines.append(f"... (more matches in {rel_path})")
                            break
                matches.extend(matched_lines[:max_results - len(matches)])
            except Exception:
                continue

        if not matches:
            result = "(no matches)"
        else:
            result = "\n".join(matches[:max_results])
        framed_print("Tool (RUN_GREP)", f"Pattern: {pattern}, Path: {path}", "success")
        return result
    except Exception as e:
        return f"Error: {e}"

# Web Search
def run_web_search(query: str, max_results: int = 5) -> str:
    """
    使用 DuckDuckGo 进行网络搜索，返回摘要信息。
    """
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        if not results:
            return "No results found."

        output_lines = []
        for i, r in enumerate(results, 1):
            title = r.get('title', 'No title')
            body = r.get('body', 'No snippet')
            url = r.get('href', 'No URL')
            output_lines.append(f"{i}. {title}\n   {body[:200]}{'...' if len(body)>200 else ''}\n   URL: {url}")
        result_text = "\n\n".join(output_lines)
        framed_print("Tool (WEB_SEARCH)", f"Query: {query}", "success")
        return result_text[:50000]  # 限制输出长度
    except Exception as e:
        framed_print("Web search error", f"{e}", "warning")
        return f"Error performing web search: {e}"

# Web Fetch 抓取网页内容
def run_webfetch(url: str, max_length: int = 10000) -> str:
    """
    抓取网页并提取纯文本内容。
    - 只允许 http/https 协议
    - 超时 15 秒
    - 提取 body 中的所有文本，并压缩空白
    """
    if not url.startswith(('http://', 'https://')):
        return "Error: URL must start with http:// or https://"

    hostname = urlparse(url).hostname
    if not hostname:
        return "Error: URL must contain a valid hostname"
    try:
        resolved_ips = {info[4][0] for info in socket.getaddrinfo(hostname, None)}
    except socket.gaierror as e:
        return f"Error resolving URL host: {e}"
    for ip in resolved_ips:
        addr = ipaddress.ip_address(ip)
        if not addr.is_global or addr.is_multicast:
            return "Error: URL resolves to a disallowed private/internal address"

    try:
        response = requests.get(url, timeout=15, headers={
            'User-Agent': 'Mozilla/5.0 (compatible; MyAgent/1.0)'
        })
        response.raise_for_status()
        # 尝试按 charset 解码，或使用 apparent_encoding
        response.encoding = (
            response.encoding
            or response.apparent_encoding
            or 'utf-8'
        )
        html = response.text
    except requests.exceptions.RequestException as e:
        return f"Error fetching URL: {e}"

    try:
        soup = BeautifulSoup(html, 'html.parser')
        # 移除 script, style 等非内容标签
        for tag in soup(['script', 'style', 'nav', 'footer', 'header']):
            tag.decompose()
        text = soup.get_text(separator='\n', strip=True)
        # 压缩多余空白行
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        text = '\n'.join(lines)
    except Exception as e:
        return f"Error parsing HTML: {e}"

    if len(text) > max_length:
        text = text[:max_length] + "\n... (truncated)"
    framed_print("Tool (RUN_WEBFETCH)", f"URL: {url}", "success")
    return text

# AskUserQuestion
def ask_user_question(question: str, options: list = None, context: str = None, timeout: int = None) -> str:
    """
    向用户提问并等待输入。
    - 默认 timeout=None：无限期等待用户回复（推荐，符合交互习惯）。
    - 若显式传入 timeout（秒），超时后返回 "(timeout)"。
    - 如果设置了交互回调（WebSocket模式），则通过回调发送请求并异步等待响应。
    - 否则回退到命令行模式（使用 input()）。
    - 如果提供了 options，则显示选项编号，用户可输入数字选择或自由输入文本。
    - 如果未提供 options，用户直接输入任意文本。
    """
    # 如果有交互管理器且设置了回调，则使用异步方式
    if INTERACTION.callback:
        return INTERACTION.ask_user(question, options, context, timeout)

    framed_print("Tool (ASK_USER)", question, "info")
    if context:
        print(f"Context: {context}")
    if options:
        print("Options:")
        for i, opt in enumerate(options, 1):
            print(f"  {i}. {opt}")
        print("Enter the number or your own answer:")
    else:
        print("Please enter your response:")

    # 使用队列和线程实现超时输入
    q = queue.Queue()

    def get_input():
        try:
            ans = input("> ")
            q.put(ans)
        except Exception:
            q.put("")   # 异常时返回空字符串

    t = threading.Thread(target=get_input, daemon=True)
    t.start()
    # timeout=None → 无限期阻塞，直到用户真正输入
    # timeout=N    → N 秒后超时，返回 "(timeout)"
    try:
        if timeout is None:
            user_input = q.get()          # 无限等待
        else:
            user_input = q.get(timeout=timeout)
    except queue.Empty:
        print("\n[Timeout] No response within {} seconds.".format(timeout))
        return "(timeout)"

    # 处理用户输入（与原来逻辑相同）
    if not user_input:
        return "(empty)"
        
    if options:
        # 尝试解析为数字选项
        try:
            idx = int(user_input) - 1
            if 0 <= idx < len(options):
                return options[idx]
            else:
                print(f"Invalid number. Please enter a number between 1 and {len(options)}.")
                # 若无效，可递归调用或返回原输入；这里简单返回原输入（但会丢失选项约束）
                # 更友好：可在此处重新提问，但为保持简单，直接返回用户输入
                return user_input
        except ValueError:
            # 不是数字，视为自定义输入
            return user_input
    else:
        return user_input
        
#skill工具调用
def load_skills(name: str) -> str:
    return SKILL_LOADER.get_content(name)

#动态切换当前工作目录，并同步更新代理所依赖的所有用户自定义资源（技能、子代理、钩子、MCP 配置）
def set_workspace(path: str) -> str:
    """
    更改当前工作目录，后续所有文件操作和 bash 命令将在新目录下执行。
    切换后会重新加载用户工作区下的自定义资源（技能、子代理、钩子、MCP 配置），
    内置资源（项目根目录下的同名文件夹）保持最高优先级。
    """
    global CURRENT_WORKDIR, _GIT_COMMITTED_FLAG
    try:
        new_path = Path(path).expanduser().resolve()
    except Exception as e:
        return f"Error: Invalid path - {e}"
    if not new_path.exists():
        return f"Error: Path '{path}' does not exist"
    if not new_path.is_dir():
        return f"Error: Path '{path}' is not a directory"
    # 1. 更新工作目录
    with workdir_lock:
        CURRENT_WORKDIR = new_path
    # 2. 重新加载用户资源（技能、子代理、钩子、MCP）
    reload_user_resources()
    # 3. 重置 Git 提交标志（新项目允许提交）
    _GIT_COMMITTED_FLAG = False
    # 注意：不要在 set_workspace 里替换 SESSION_HISTORY。
    # set_workspace 是作为工具在 agent_loop 中间被调用的，SESSION_HISTORY 与 agent_loop 的
    # messages 是同一个列表对象；若在这里原地清空/重载，会把刚追加的 assistant(tool_calls)
    # 消息抹掉，导致随后追加的 tool 结果消息失去对应的 tool_calls，触发 DeepSeek 400：
    # "Messages with role 'tool' must be a response to a preceding message with 'tool_calls'"。
    # 会话历史的保存与加载统一由主循环负责。

    framed_print("Tool (SET_WORKSPACE)", f"Switched to {CURRENT_WORKDIR}", "success")
    return f"Workspace changed to {CURRENT_WORKDIR}"

#把外部依赖注入给 history.auto_compact：（自动压缩两级，供 agent_loop 调用）
def auto_compact(messages, callback=None):
    """薄封装：把 Baize 的全局依赖注入到 agent.core.history.auto_compact。"""
    return _auto_compact_impl(
        messages,
        send_fn=send_messages,
        transcript_dir=get_transcript_dir(),
        hook_trigger=HOOK.trigger,
        callback=callback,
        redact_messages_fn=PRIVACY.redact_messages_for_persist,
    )

# TaskManager任务管理工具函数（供 agent_loop 调用）
def task_create(subject: str, description: str = "") -> str:
    return TASKS.create(subject, description)

def task_update(task_id: int, status: str = None, addBlockedBy: list = None, addBlocks: list = None) -> str:
    return TASKS.update(task_id, status, addBlockedBy, addBlocks)

def task_list() -> str:
    return TASKS.list_all()

def task_get(task_id: int) -> str:
    return TASKS.get(task_id)

#新增钩子实现
#Shell命令的Hook埋点
def run_shell_hooks(event: str, data: dict) -> dict | None:
    """
    执行 hooks/ 目录下匹配的 Shell 钩子脚本。
    event: 'PreToolUse', 'PostToolUse', 'Stop'
    data: 传递给脚本的 JSON 数据（将作为 stdin）
    返回: 如果任一脚本拒绝，返回 {'decision':'deny','reason':'...'}，否则返回 None
    """
    hooks_dir = CURRENT_WORKDIR / "hooks"
    if not hooks_dir.exists():
        return None

    # 匹配命名模式: <事件名>-*.sh，例如 PreToolUse-*.sh
    scripts = list(hooks_dir.glob(f"{event}-*.sh"))
    if not scripts:
        return None

    input_json = json.dumps(data, ensure_ascii=False)

    for script in scripts:
        # ----- 路径安全检查 -----
        script_path = script.resolve()
        # 确保脚本在 WORKDIR/hooks 目录下（防止符号链接逃逸）
        try:
            if not script_path.is_relative_to(CURRENT_WORKDIR / "hooks"):
                print(f"[Shell hook] Skipping {script_path}: not under hooks directory")
                continue
        except ValueError:
            # is_relative_to 可能抛出 ValueError（如路径不同盘符）
            print(f"[Shell hook] Skipping {script_path}: cannot determine relative path")
            continue

        if not script_path.exists():
            continue
        # 执行脚本
        try:
            proc = subprocess.run(
                [str(script)],
                input=input_json,
                text=True,
                capture_output=True,
                timeout=10,
                cwd=str(CURRENT_WORKDIR),
                encoding='utf-8',
                errors='replace'
            )
            # 解析 stdout（可能是 JSON）
            if proc.stdout.strip():
                try:
                    output = json.loads(proc.stdout)
                    hook_spec = output.get('hookSpecificOutput', {})
                    if hook_spec.get('permissionDecision') == 'block':
                        reason = hook_spec.get('permissionDecisionReason', 'Denied by shell hook')
                        return {'decision': 'block', 'reason': reason}
                except json.JSONDecodeError:
                    # 忽略非 JSON 输出（如调试信息）
                    pass
        except Exception as e:
            print(f"[Shell hook error] {script}: {e}")
            # 继续执行下一个脚本
    return None

#敏感文件保护
def hook_sensitive_file_protection(tool_call):   
    if tool_call.function.name not in ('run_write', 'run_edit'):
        return None
    args = json.loads(tool_call.function.arguments)
    file_path = args.get('path', '')
    if not file_path:
        return None
    resolved = (CURRENT_WORKDIR / file_path).resolve()
    # 检查是否在受保护目录下（直接比较父目录）
    protected_dirs = ['.git', '.ssh', 'node_modules']
    for part in resolved.parts:
        if part in protected_dirs:
            return {
                'decision': 'deny',
                'reason': f'不允许修改受保护目录中的文件: {part}'
            }
    protected_files = {'.env', '.env.local', 'credentials.json', 'secrets.yaml', 'id_rsa', 'id_ed25519'}
    if resolved.name in protected_files:
        return {
            'decision': 'deny',
            'reason': f'不允许修改敏感文件: {resolved.name}'
        }
    protected_exts = {'.pem', '.key', '.p12', '.pfx'}
    if resolved.suffix in protected_exts:
        return {
            'decision': 'deny',
            'reason': f'不允许修改密钥类文件: {resolved.suffix}'
        }
    return None

#危险命令拦截模式
def hook_dangerous_command(tool_call):  
    if tool_call.function.name != 'run_bash':
        return None
    args = json.loads(tool_call.function.arguments)
    command = args.get('command', '')
    dangerous_patterns = [
        r"rm\s+-rf\s+/*",              # rm -rf /
        r"rm\s+-rf\s+~",               # rm -rf ~
        r"rm\s+-rf\s+\$HOME",
        r">\s*/dev/sd[a-z]",           # 覆盖磁盘设备
        r"mkfs\.",
        r":\(\)\{\s*:\|\s*:&\s*\};\s*:", # fork bomb
        r"chmod\s+-R\s+777\s+/",
        r"git\s+push\s+--force\s+origin\s+(main|master)",
        r"git\s+reset\s+--hard\s+origin",
        r"DROP\s+DATABASE",
        r"DROP\s+TABLE",
        r"TRUNCATE\s+",
        r"curl\s+.*\|\s*(sh|bash)",    # curl | sh
        r"wget\s+.*\|\s*(sh|bash)",
        r"sudo\s+.*(rm|mkfs|dd|shred)", # 带 sudo 的危险操作
        r"rm\s+-rf\s+\*",              # rm -rf *
        r"rm\s+-rf\s+\.",              # rm -rf .
        r"dd\s+if=.*of=/dev/sd[a-z]",  # dd 写入磁盘
        r">\s*/etc/passwd",            # 重定向覆盖系统文件
    ]
    for pattern in dangerous_patterns:
        if re.search(pattern, command, re.IGNORECASE):
            return {
                'decision': 'deny',
                'reason': f'拦截危险命令模式: {pattern}'
            }
    return None
# 脱敏后长度膨胀
def _truncate_at_placeholder(text: str, limit: int) -> str:
    """
    截断到 limit 字符；若截断点落在占位符内部，回退到占位符开头。

    为什么需要：
        脱敏后文本含 «PZ_TYPE_<16hex>» 形式的占位符。
        直接 [:limit] 可能切到占位符中间（例如 "...«PZ_PHONE_a3f8"），
        虽然残缺占位符不会被 restore_text 识别（正则要完整匹配），
        但看起来丑，且审计时不易人工阅读。回退到占位符开头更整洁。
    """
    if len(text) <= limit:
        return text
    truncated = text[:limit]
    # 如果截断点在一个占位符内部，回退到占位符开头
    m = re.search(r'«PZ_[A-Z0-9_]*$', truncated)
    if m:
        truncated = truncated[:m.start()]
    return truncated

#记录每一次工具调用的审计日志
def hook_audit_log(tool_call, result):
    """PostToolUse 等价：记录审计日志（落盘前脱敏 + 截断）"""
    log_dir = CURRENT_WORKDIR / ".claude/logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / f"audit-{datetime.now().strftime('%Y-%m-%d')}.log"
    timestamp = datetime.now().isoformat()
    tool_name = tool_call.function.name

    # ---- 1) 提取原始文本 ----
    raw_args = tool_call.function.arguments
    if not isinstance(raw_args, str):   #类型防御
        raw_args = str(raw_args)
    if not isinstance(result, str):
        result = str(result)
    
    # ---- 审计日志脱敏 ----
    if PERSIST_REDACT_ENABLED:
        try:
            safe_args = _truncate_at_placeholder(
                PRIVACY.redact_for_persist(raw_args), 500
            )
            safe_result = _truncate_at_placeholder(
                PRIVACY.redact_for_persist(result), 300
            )
        except Exception as e:
            # 脱敏失败 → 拒绝写出明文
            safe_args = f"[REDACT FAILED: {type(e).__name__}]"
            safe_result = "[REDACT FAILED]"
    else:
        # 用户显式关闭落盘脱敏 → 保留原文（但仍需截断和净化）
        safe_args = _truncate_at_placeholder(raw_args, 500)
        safe_result = _truncate_at_placeholder(result, 300)
    # ---- 3) 净化：换行符/回车符替换为空格 ----
    #      防止单条日志被拆成多行，破坏审计结构
    safe_args = safe_args.replace("\n", " ").replace("\r", " ")
    safe_result = safe_result.replace("\n", " ").replace("\r", " ")
    # ---- 4) 写盘 ----
    try:
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] {tool_name}: {safe_args} -> {safe_result}\n")
    except Exception as e:
        # 写盘失败不阻断工具调用（audit 只是辅助）
        print(f"\033[93m[audit] 写入日志失败：{e}\033[0m")

#注册在 after_tool_call 事件上的内置钩子，其作用是在代理修改文件后，自动调用代码格式化工具对文件进行美化
def hook_auto_format(tool_call, result):
    """PostToolUse 等价：自动格式化修改的文件"""
    if tool_call.function.name not in ('run_write', 'run_edit'):
        return
    args = json.loads(tool_call.function.arguments)
    file_path = args.get('path', '')
    if not file_path or not (CURRENT_WORKDIR / file_path).exists():
        return
    resolved = CURRENT_WORKDIR / file_path
    ext = resolved.suffix[1:]
    # 根据扩展名调用对应的格式化工具
    if ext in ('js', 'jsx', 'ts', 'tsx', 'json', 'md', 'css', 'scss', 'html'):
        if shutil.which('npx') and (CURRENT_WORKDIR / 'package.json').exists():
            try:
                subprocess.run(['npx', 'prettier', '--write', str(resolved)],
                                cwd=str(CURRENT_WORKDIR), check=False, capture_output=True,
                                encoding='utf-8', errors='replace')
                print(f"[Format] Prettier formatted {file_path}")
            except Exception:
                pass
    elif ext == 'py':
        if shutil.which('black'):
            try:
                subprocess.run(
                    ['black', str(resolved)],
                    cwd=str(CURRENT_WORKDIR),
                    check=False,
                    capture_output=True,
                    text=True,
                    encoding='utf-8',      # ★ 新增
                    errors='replace',      # ★ 新增
                    timeout=120,           # ★ 顺手加超时，防 black 卡死
                )
                print(f"[Format] Black formatted {file_path}")
            except Exception:
                pass
    elif ext == 'go':
        if shutil.which('gofmt'):
            try:
                subprocess.run(
                    ['gofmt', '-w', str(resolved)],
                    cwd=str(CURRENT_WORKDIR),
                    check=False,
                    capture_output=True,
                    text=True,
                    encoding='utf-8',      # ★ 新增
                    errors='replace',      # ★ 新增
                    timeout=120,           # ★ 顺手加超时
                )
                print(f"[Format] gofmt formatted {file_path}")
            except Exception:
                pass

#注册在 after_tool_call 事件上的内置钩子，其作用是在代理修改 JavaScript/TypeScript 文件后，自动静默运行 ESLint 进行代码质量检查
def hook_lint_feedback(tool_call, result):
    """PostToolUse 等价：对 JS/TS 文件运行 ESLint 并附加反馈"""
    # ── 1) 只处理 run_write / run_edit ──
    if tool_call.function.name not in ('run_write', 'run_edit'):
        return
    # ── 2) 解析参数，提取文件路径 ──
    try:
        args = json.loads(tool_call.function.arguments)
    except Exception:
        return
    file_path = args.get('path', '')
    if not file_path:
        return
    # ── 3) 解析文件扩展名（★ 就是这行丢失了）──
    resolved = CURRENT_WORKDIR / file_path
    ext = resolved.suffix[1:].lower()      # 例如 "index.TS" → "ts"
    # ── 4) 只对 JS/TS 文件运行 ESLint ──
    if ext in ('js', 'jsx', 'ts', 'tsx') and (CURRENT_WORKDIR / 'package.json').exists():
        if shutil.which('npx'):
            try:
                proc = subprocess.run(
                    ['npx', 'eslint', str(resolved)],
                    cwd=str(CURRENT_WORKDIR),
                    capture_output=True,
                    text=True,
                    encoding='utf-8',   # ★ 关键
                    errors='replace',   # ★ 关键
                    timeout=120,
                    check=False,
                )
                if proc.returncode != 0:
                    lint_output = proc.stdout + proc.stderr
                    print(f"[Lint] Issues found in {file_path}:\n{lint_output[:500]}")
            except Exception:
                pass

# 测试门控钩子
def hook_test_gate(*args, **kwargs):
    """
    在 Agent 结束前运行测试，返回决策。
    若测试失败，返回 {'decision':'block', 'reason':'...', 'details':'...'}
    否则返回 {'decision':'allow'}

    ⚠️ 所有 subprocess.run 必须显式 encoding='utf-8', errors='replace'
       否则 Windows 下会用 GBK 解码 UTF-8 输出，抛 UnicodeDecodeError。
    """
    try:
        if (CURRENT_WORKDIR / 'package.json').exists():
            try:
                result = subprocess.run(
                    ['npm', 'test'],
                    cwd=str(CURRENT_WORKDIR),
                    capture_output=True,
                    text=True,
                    encoding='utf-8',      # ★ 关键
                    errors='replace',      # ★ 关键
                    timeout=300,
                    check=False,
                )
                if result.returncode != 0:
                    return {'decision': 'block', 'reason': '测试失败', 'details': result.stdout[:500]}
            except FileNotFoundError:
                pass
            except subprocess.TimeoutExpired:
                return {'decision': 'block', 'reason': '测试超时', 'details': 'npm test 超过 300 秒'}
        elif (CURRENT_WORKDIR / 'pyproject.toml').exists() or (CURRENT_WORKDIR / 'pytest.ini').exists():
            try:
                result = subprocess.run(
                    ['pytest'],
                    cwd=str(CURRENT_WORKDIR),
                    capture_output=True,
                    text=True,
                    encoding='utf-8',      # ★ 关键
                    errors='replace',      # ★ 关键
                    timeout=300,
                    check=False,
                )
                if result.returncode != 0:
                    return {'decision': 'block', 'reason': '测试失败', 'details': result.stdout[:500]}
            except FileNotFoundError:
                pass
            except subprocess.TimeoutExpired:
                return {'decision': 'block', 'reason': '测试超时', 'details': 'pytest 超过 300 秒'}
        elif (CURRENT_WORKDIR / 'go.mod').exists():
            try:
                result = subprocess.run(
                    ['go', 'test', './...'],
                    cwd=str(CURRENT_WORKDIR),
                    capture_output=True,
                    text=True,
                    encoding='utf-8',      # ★ 关键
                    errors='replace',      # ★ 关键
                    timeout=300,
                    check=False,
                )
                if result.returncode != 0:
                    return {'decision': 'block', 'reason': '测试失败', 'details': result.stdout[:500]}
            except FileNotFoundError:
                pass
            except subprocess.TimeoutExpired:
                return {'decision': 'block', 'reason': '测试超时', 'details': 'go test 超过 300 秒'}
    except Exception as e:
        # ★ 兜底：任何异常都不阻断 agent_loop
        import logging
        logging.error(f"hook_test_gate 异常: {e}")
        return None

# ==================== 会话持久化方案  ====================
def save_session(workdir: Path = None, commit_to_git: bool = False):
    """
    保存当前 SESSION_HISTORY（不含系统消息）到 .baize_session.json，
    并可选提交到 Git。
    commit_to_git=True 仅在未提交过且为 Git 仓库时执行一次提交。
    """
    global _GIT_COMMITTED_FLAG
    if workdir is None:
        workdir = CURRENT_WORKDIR

    # 提取非系统消息
    non_system = [msg for msg in SESSION_HISTORY if msg.get("role") != "system"]
    session_file = workdir / ".baize_session.json"

    # ---- 落盘前脱敏（默认开启，可用 /privacy persist off 关闭）----
    if PERSIST_REDACT_ENABLED:
        try:
            to_disk = PRIVACY.redact_messages_for_persist(non_system)
        except Exception as e:
            print(f"\033[91m[系统] 落盘脱敏失败，拒绝写出明文：{e}\033[0m")
            return
    else:
        to_disk = non_system

    # 1) 实时写入 JSON（保证崩溃恢复）
    try:
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(to_disk, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[系统] 保存会话失败: {e}")
        return

    # 2) 若要求提交 Git 且未提交过
    if commit_to_git and not _GIT_COMMITTED_FLAG:
        git_dir = workdir / ".git"
        if not git_dir.exists():
            return  # 不是 Git 仓库，静默跳过

        try:
            # 添加文件
            subprocess.run(
                ["git", "add", str(session_file)],
                cwd=str(workdir),
                check=True,
                capture_output=True,
                encoding='utf-8',
                errors='replace'
            )
            # 提交（带时间戳）
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
            subprocess.run(
                ["git", "commit", "-m", f"chore(baize): update session ({timestamp})"],
                cwd=str(workdir),
                check=True,
                capture_output=True,
                text=True,                  # ★ 新增
                encoding='utf-8',           # ★ 新增
                errors='replace',           # ★ 新增
            )
            _GIT_COMMITTED_FLAG = True
            print(f"[系统] 会话已提交到 Git ({workdir})")
        except subprocess.CalledProcessError as e:
            # 若 "nothing to commit" 则忽略
            if isinstance(e.stderr, bytes):
                stderr = e.stderr.decode('utf-8', errors='replace')
            else:
                stderr = str(e.stderr) if e.stderr else ""
            if "nothing to commit" not in stderr:
                print(f"[系统] Git 提交失败: {stderr}")
        except Exception as e:
            print(f"[系统] Git 提交异常: {e}")

def load_session(workdir: Path) -> list:
    """从 .baize_session.json 加载历史（不含系统消息），若文件不存在返回空列表"""
    session_file = workdir / ".baize_session.json"
    if session_file.exists():
        try:
            with open(session_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            sanitize_history(data)  # 修复历史中断导致的悬空 tool_calls
            # 新增：对加载进来的历史做一次占位符中和，
            # 防止攻击者在 session 文件中嵌入伪占位符
            if PRIVACY.is_enabled():
                for m in data:
                    if isinstance(m, dict) and isinstance(m.get("content"), str):
                        m["content"] = PRIVACY.neutralize(m["content"])
            return data
        except Exception as e:
            print(f"[系统] 加载会话失败: {e}")
            return []
    return []

def commit_on_exit():
    """程序正常退出时自动调用，提交最终状态"""
    global _GIT_COMMITTED_FLAG
    if SESSION_HISTORY:
        save_session(CURRENT_WORKDIR, commit_to_git=True)

#提取工具分发函数(_dispatch_tool 是代理系统中“工具名称到工具逻辑”的映射表，使得主循环无需关心具体工具的实现细节，只需通过函数名即可动态执行对应的操作) 
def _dispatch_tool(tool_call):
    """根据工具名称执行对应函数，返回结果字符串"""
    if tool_call.function.name == "run_bash":
        arguments_dict = json.loads(tool_call.function.arguments)
        return run_bash(arguments_dict['command'])
    elif tool_call.function.name == "set_workspace":
        args = json.loads(tool_call.function.arguments)
        return set_workspace(args['path'])
    elif tool_call.function.name == "run_read":
        arguments_dict = json.loads(tool_call.function.arguments)
        return run_read(arguments_dict['path'], arguments_dict.get('limit'))
    elif tool_call.function.name == "run_write":
        arguments_dict = json.loads(tool_call.function.arguments)
        return run_write(arguments_dict['path'], arguments_dict['content'])
    elif tool_call.function.name == "run_edit":
        arguments_dict = json.loads(tool_call.function.arguments)
        return run_edit(arguments_dict['path'], arguments_dict['old_text'], arguments_dict['new_text'])
    elif tool_call.function.name == "run_glob":
        arguments_dict = json.loads(tool_call.function.arguments)
        return run_glob(arguments_dict['pattern'])
    elif tool_call.function.name == "run_grep":
        arguments_dict = json.loads(tool_call.function.arguments)
        return run_grep(
            arguments_dict['pattern'],
            arguments_dict.get('path', '.'),
            arguments_dict.get('case_sensitive', True)
        )
    elif tool_call.function.name == "web_search":
        arguments_dict = json.loads(tool_call.function.arguments)
        return run_web_search(
            arguments_dict['query'],
            arguments_dict.get('max_results', 5)
        )
    elif tool_call.function.name == "run_webfetch":
        args = json.loads(tool_call.function.arguments)
        return run_webfetch(args['url'], args.get('max_length', 10000))
    elif tool_call.function.name == "load_skills":
        arguments_dict = json.loads(tool_call.function.arguments)
        return load_skills(arguments_dict['name'])
    elif tool_call.function.name == "agent":
        arguments_dict = json.loads(tool_call.function.arguments)
        subagent_name = arguments_dict.get('subagent', 'default')
        return run_subagent(arguments_dict['prompt'], subagent_name)
    elif tool_call.function.name == "task_create":
        arguments_dict = json.loads(tool_call.function.arguments)
        return task_create(arguments_dict['subject'], arguments_dict.get('description', ''))
    elif tool_call.function.name == "task_update":
        arguments_dict = json.loads(tool_call.function.arguments)
        return task_update(arguments_dict['task_id'],
                           arguments_dict.get('status'),
                           arguments_dict.get('addBlockedBy'),
                           arguments_dict.get('addBlocks'))
    elif tool_call.function.name == "task_list":
        return task_list()
    elif tool_call.function.name == "task_get":
        arguments_dict = json.loads(tool_call.function.arguments)
        return task_get(arguments_dict['task_id'])
    elif tool_call.function.name == "todo":
        arguments_dict = json.loads(tool_call.function.arguments)
        return TODO.update(arguments_dict['items'])
    elif tool_call.function.name == "background_run":
        args = json.loads(tool_call.function.arguments)
        return BG.run(args['command'])
    elif tool_call.function.name == "check_background":
        args = json.loads(tool_call.function.arguments)
        return BG.check(args.get('task_id'))
    elif tool_call.function.name == "ask_user_question":
        args = json.loads(tool_call.function.arguments)
        question = args.get('question')
        options = args.get('options')
        context = args.get('context')
        return ask_user_question(question, options, context)
    elif tool_call.function.name.startswith("mcp_"):
        # 解析工具名：mcp_serverName_toolName
        parts = tool_call.function.name.split("_", 2)
        if len(parts) < 3:
            return "Error: Invalid MCP tool name format"
        _, server_name, original_tool_name = parts
        args = json.loads(tool_call.function.arguments)
        return call_mcp_tool(server_name, original_tool_name, args)
    else:
        return "Error: Unknown tool"

# tool_call.id 规范化辅助函数
def _ensure_tool_call_ids(msg_dict: dict) -> list[str]:
    """
    确保 msg_dict["tool_calls"] 中每个调用都有非空 id。
    缺失时生成稳定的唯一 id 并写回。
    返回与 tool_calls 顺序一致的 id 列表。
    """
    ids: list[str] = []
    for tc in msg_dict.get("tool_calls") or []:
        tid = tc.get("id")
        if not tid:
            tid = f"call_{uuid.uuid4().hex[:12]}"
            tc["id"] = tid
        ids.append(str(tid))
    return ids

#定义单工具执行函数
#确保 run_shell_hooks 函数在 _execute_single_tool 之前已定义
def _execute_single_tool(tool_call, output_callback=None):
    """
    执行单个工具，包含所有钩子处理，返回 (tool_call_id, result)
    长耗时工具会启动看门狗，仅当运行超过 3 分钟且无新输出时提示一次。
    """
    tool_args = json.loads(tool_call.function.arguments)
    tool_name = tool_call.function.name
    # 长耗时工具启动看门狗（超过 3 分钟无交互才提示）
    stop_watchdog = _start_long_running_watchdog(tool_name, output_callback)
    
    try:
        # 1. Shell PreToolUse 钩子
        shell_decision = run_shell_hooks('PreToolUse', {
            'tool_name': tool_name,
            'tool_input': tool_args
        })
        if shell_decision and shell_decision.get('decision') == 'deny':
            return tool_call.id, f"Error: Blocked by shell hook: {shell_decision.get('reason')}"

        # 2. Python PreToolUse 钩子
        deny_result = HOOK.trigger('before_tool_call', tool_call)
        if deny_result and deny_result.get('decision') == 'deny':
            return tool_call.id, f"Error: Blocked by Python hook: {deny_result.get('reason', 'No reason')}"

        # 3. 执行工具
        result = _dispatch_tool(tool_call)

        # 4. PostToolUse 钩子（Shell 和 Python）
        run_shell_hooks('PostToolUse', {
            'tool_name': tool_name,
            'tool_input': tool_args,
            'tool_result': result
        })
        HOOK.trigger('after_tool_call', tool_call, result)

        return tool_call.id, result
    finally:
        # 无论成功/异常/被拦截，都取消看门狗，避免工具已完成仍弹提示
        if stop_watchdog:
            stop_watchdog()

#统一工具分发（减少重复代码）
def invoke_tool(tool_call, output_callback=None):
    """
    执行单个工具调用，返回结果字符串。
    内部调用 _execute_single_tool，包含所有钩子处理。
    """
    _, result = _execute_single_tool(tool_call, output_callback)
    return result

#子智能体调用（调后是因为钩子处理统一且完整\代码重复消除\错误处理与拦截逻辑一致\便于未来扩展)
def run_subagent(prompt: str, subagent_name: str = "default") -> str:
    HOOK.trigger('subagent_start', prompt, subagent_name)  # 埋点增加参数
# 加载自定义系统提示词，若无则使用默认
    system_prompt = SUBAGENT_LOADER.get_system_prompt(subagent_name)
    if system_prompt is None:
        system_prompt = f"你是一个在{CURRENT_WORKDIR}下的code subagent. 完成给定的任务，之后总结你的发现"

    sub_messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt}
    ]
    # ===== 动态轮次参数 =====
    base_rounds = 100
    max_rounds = base_rounds
    absolute_max_rounds = 1000          # 子代理绝对上限，避免无限循环
    current_round = 0
    extension_step = 50
    #------ 子代理独立的 TodoManager ------
    sub_todo = TodoManager()
    final_result = None
    try:
        while True:
            # ---- 1. 检查当前轮次是否已达到上限 ----
            if current_round >= max_rounds:
                # 获取最后一条消息（如果有）
                last_msg = sub_messages[-1] if sub_messages else None
                has_tool_calls = False
                if isinstance(last_msg, dict) and last_msg.get("role") == "assistant":
                    has_tool_calls = bool(last_msg.get("tool_calls"))
                # 检查子代理的 todo 是否全部完成
                todos_done = (not sub_todo.items) or all(item['status'] == 'completed' for item in sub_todo.items)
                # 是否可以正常结束
                can_finish = todos_done and not has_tool_calls
                if can_finish:
                    # 正常结束：提取最终回答
                    if isinstance(last_msg, dict) and last_msg.get("role") == "assistant":
                        final_result = last_msg.get("content", "")
                    else:
                        final_result = "子代理未给出有效回答。"
                    break
                # 如果还有工具调用或待办未完成，且未达到绝对上限，则延长轮次
                if  max_rounds < absolute_max_rounds:
                    max_rounds += extension_step
                    print(f"⚠️ 子代理轮次已达上限 {current_round}，但任务未完成，自动延长至 {max_rounds} 轮。")
                    # 注意：此处不再 continue，让流程继续执行 current_round += 1
                else:
                    # 到达绝对上限，强制退出
                    if isinstance(last_msg, dict) and last_msg.get("role") == "assistant":
                        final_result = last_msg.get("content", "")
                    else:
                        final_result = "子代理未给出有效回答。"
                    break
            # ---- 2. 调用 LLM ----
            lined_print(f"SubAgent Calling LLM (round {current_round + 1})")
            sanitize_history(sub_messages)
            # ---- 出站脱敏：LLM 只看到占位符 ----
            if PRIVACY.is_enabled():
                outbound_sub = PRIVACY.sanitize_messages(sub_messages)
            else:
                outbound_sub = sub_messages
            response = send_messages(outbound_sub, SUBTOOLS, sanitize=False)
            msg = response.choices[0].message
            # ---- 入站还原：把占位符换回原文，然后才能执行工具 / 落盘 ----
            if PRIVACY.is_enabled():
                PRIVACY.restore_message(msg)
            # ---- 处理推理内容和回答 ----
            reasoning = getattr(msg, 'reasoning_content', None)
            if reasoning:
                framed_print("Thinking", reasoning, "info")

            content = getattr(msg, 'content', None)
            if content:
                framed_print("Answer", content, "info")

            tool_calls = getattr(msg, 'tool_calls', None)
            # ---- 3. 处理工具调用 ----
            if tool_calls:
                msg_dict = msg.model_dump()
                call_ids = _ensure_tool_call_ids(msg_dict)
                sub_messages.append(msg_dict)
                for i, tool_call in enumerate(tool_calls):
                    # 特殊处理 todo，使用子代理自己的实例
                    if tool_call.function.name == "todo":
                        args = json.loads(tool_call.function.arguments)
                        result = sub_todo.update(args['items'])
                    else:
                        result = invoke_tool(tool_call)
                    sub_messages.append({
                        "role": "tool",
                        "content": result,
                        "tool_call_id": tool_call.id
                    })
                # 本轮有工具调用，轮次计数增加
                current_round += 1
            else:
                # ---- 无工具调用，视为子代理已完成任务 ----
                # 如果子代理有未完成的 todo，记录警告但仍以当前内容作为结果
                # ===== 修复点：无工具调用时也转为 dict =====
                sub_messages.append(msg.model_dump())
                if sub_todo.items and not all(item['status'] == 'completed' for item in sub_todo.items):
                    print("[子代理] 警告：无工具调用但待办事项未全部完成。")
                final_result = content if content else "子代理未生成回答。"
                break
    finally:
        HOOK.trigger('subagent_end', final_result, subagent_name) # 埋点

    return final_result

#任务/待办完成度检测辅助函数
def _are_tasks_completed() -> bool:
    """检查所有任务是否已完成"""
    task_files = list(TASKS.dir.glob("task_*.json"))
    if not task_files:
        return True
    for f in task_files:
        try:
            task = json.loads(f.read_text(encoding='utf-8'))
        except Exception as e:
            print(f"[warn] 读取任务 {f} 失败: {e}")
            return False   # 读不了就当作未完成，保守
        if task.get('status') != 'completed':
            return False
    return True

def _are_todos_completed() -> bool:
    """检查当前待办列表是否全部完成"""
    if not TODO.items:
        return True
    return all(item['status'] == 'completed' for item in TODO.items)




# Agent Loop --- 支持输出回调
def agent_loop(messages, output_callback=None):
    """
    messages: 对话历史列表（可变）
    output_callback: 回调函数，签名为 callback(level: str, data: dict)
        level: 'thinking' | 'answer' | 'tool_call' | 'tool_result' | 'final' | 'system'
    """
    # ===== 1. 确保系统消息是最新的 =====
    if messages and messages[0].get("role") == "system":
        messages[0]["content"] = build_system_prompt()
    else:
        messages.insert(0, {"role": "system", "content": build_system_prompt()})

    HOOK.trigger('agent_loop_start', messages)  # 埋点

    # ----- 在此处添加动态轮次参数 -----
    base_rounds = 300
    max_rounds = base_rounds
    absolute_max_rounds = 2000  #最大上限轮次
    current_round = 0
    extension_step = 100

    total_tokens_used = 0

    try:
        while True:
            # ===== 新增调试日志 =====
            print(f"[AGENT LOOP] Round {current_round}, messages count: {len(messages)}")
            # ===== 轮次上限检查（动态延长） =====
            # ===== 轮次上限检查（动态延长） =====
            if current_round >= max_rounds:
                tasks_done = _are_tasks_completed()
                todos_done = _are_todos_completed()

                # ★ 关键修复：找"最后一条 assistant 消息"，而不是盲目取 messages[-1]
                #   原因：messages[-1] 可能是刚 append 的 tool result 或 user 消息，
                #   而真正表达"LLM 上一轮做了什么决定"的是最后一条 assistant。
                last_assistant = None
                for _m in reversed(messages):
                    if isinstance(_m, dict) and _m.get("role") == "assistant":
                        last_assistant = _m
                        break

                # ★ 判定"最后一条 assistant 的语义状态"
                #   pending_tool_calls：LLM 上一轮要求调工具，还没等它基于 tool result 生成答复
                #   has_final_answer  ：LLM 已经给出了真正的最终答案（有 content 且无 tool_calls）
                pending_tool_calls = bool(last_assistant and last_assistant.get("tool_calls"))
                final_answer_text = (last_assistant.get("content") or "").strip() if last_assistant else ""
                has_final_answer = bool(final_answer_text) and not pending_tool_calls

                # ★ 允许退出的唯一条件：
                #   1) 所有 task 完成
                #   2) 所有 todo 完成
                #   3) 最后一条 assistant 确实给出了最终答案（无 tool_calls 且 content 非空）
                #   4) 没有待处理的 tool_calls
                can_exit = (
                    tasks_done
                    and todos_done
                    and has_final_answer
                    and not pending_tool_calls
                )

                if can_exit:
                    msg = (
                        f"任务已完成（共 {current_round} 轮），"
                        f"最终答案已生成。"
                    )
                    if output_callback:
                        output_callback('system', {'content': msg})
                    else:
                        print(msg)
                    break  # 正常结束

                # ---------- 未完成 → 尝试延长 ----------
                if max_rounds < absolute_max_rounds:
                    max_rounds += extension_step

                    # 组装具体原因，告诉用户/日志为什么延长（便于排查）
                    reasons = []
                    if not tasks_done:
                        reasons.append("任务未全部完成")
                    if not todos_done:
                        reasons.append("TODO 未全部完成")
                    if pending_tool_calls:
                        reasons.append("LLM 刚发起工具调用，等待基于结果的答复")
                    elif not has_final_answer:
                        reasons.append("LLM 尚未给出最终答案")
                    reason_str = "；".join(reasons) if reasons else "原因未知"

                    msg = (
                        f"⚠️ 当前轮次已达上限 {current_round}（{reason_str}）。"
                        f"自动延长至 {max_rounds} 轮，继续执行。"
                    )
                    if output_callback:
                        output_callback('system', {'content': msg})
                    else:
                        print(msg)
                    # 注意：此处不再 continue。
                    # 让流程落到下方的 current_round += 1，正常进入新一轮。

                else:
                    # 达到绝对上限：强制退出
                    reasons = []
                    if not tasks_done:
                        reasons.append("任务未全部完成")
                    if not todos_done:
                        reasons.append("TODO 未全部完成")
                    if pending_tool_calls:
                        reasons.append("LLM 仍要调用工具")
                    if not has_final_answer:
                        reasons.append("没有最终答案")
                    reason_str = "；".join(reasons) if reasons else "原因未知"

                    msg = (
                        f"已达到绝对上限 {absolute_max_rounds} 轮，任务仍未完成"
                        f"（{reason_str}）。强制退出。"
                    )
                    if output_callback:
                        output_callback('system', {'content': msg})
                    else:
                        print(msg)

                    # ★ 兜底：如果还有"未发出去"的 tool_calls，把它们的 result 简单汇总
                    #   作为最后答案交给用户，避免"什么都没看到"的窘境
                    if last_assistant and last_assistant.get("tool_calls"):
                        try:
                            # 从 messages 里找匹配的 tool result
                            tool_ids = [
                                (tc.get("id") or "") for tc in last_assistant["tool_calls"]
                            ]
                            tool_outputs = []
                            for tid in tool_ids:
                                for mm in messages:
                                    if (
                                        isinstance(mm, dict)
                                        and mm.get("role") == "tool"
                                        and mm.get("tool_call_id") == tid
                                    ):
                                        tool_outputs.append(
                                            f"[{tid}] {str(mm.get('content', ''))[:300]}"
                                        )
                                        break
                            if tool_outputs:
                                summary = (
                                    "⚠️ 已达到绝对上限强制退出。"
                                    "最后一批工具调用已执行，结果摘要：\n"
                                    + "\n".join(tool_outputs)
                                )
                                if output_callback:
                                    output_callback('system', {'content': summary})
                                else:
                                    print(summary)
                        except Exception:
                            pass
                    break
            #检查后台任务完成通知
            notifs = BG.drain_notifications()
            if notifs:
                notif_text = "\n".join(
                    f"[bg:{n['task_id']}] {n['status']}: {n['result']}" for n in notifs
                )
                messages.append({"role": "user", "content": f"<background-results>\n{notif_text}\n</background-results>"})
                messages.append({"role": "assistant", "content": "Noted background results.","reasoning_content": ""})

            # 每次循环开始时进行压缩，micro_compact一级压缩
            micro_compact(messages, keep_recent=KEEP_RECENT)
            #二级压缩
            if estimate_tokens(messages) > THRESHOLD:
                msg = "[auto_compact triggered]"
                if output_callback:
                    output_callback('system', {'content': msg})
                else:
                    print(msg)
                messages[:] = auto_compact(messages, callback=output_callback)
            # 调用 LLM 前的提示
            round_msg = f"Calling LLM (round {current_round})"
            if output_callback:
                output_callback('system', {'content': round_msg})
            else:
                lined_print(round_msg)
            if current_round > max_rounds:
                # 达到最大轮数，触发结束钩子
                end_decision = HOOK.trigger('agent_loop_end', messages)
                if end_decision and end_decision.get('decision') == 'block':
                    error_msg = f"达到最大轮数但测试失败：{end_decision.get('reason')}"
                    messages.append({"role": "user", "content": error_msg})
                    messages.append({"role": "assistant", "content": "收到，我将修复测试问题。","reasoning_content": ""})
                    continue
                else:
                    # 达到最大轮数时的退出提示
                    exit_msg = f"Maximum rounds {max_rounds} reached, exiting"
                    if output_callback:
                        output_callback('system', {'content': exit_msg})
                    else:
                        print(exit_msg)
                    break
            # ---------- 递增轮次 ----------
            current_round += 1
            # ===== 调用 API，并捕获异常 =====
            try:
                # 打印状态信息（不覆盖输入栏）
                llm_status(current_round, total_tokens_used)
                # 显式清理悬空 tool_calls —— 防止上一轮中途失败导致的状态不一致
                sanitize_history(messages)
                # ---- 出站脱敏 ----
                if PRIVACY.is_enabled():
                    outbound_messages = PRIVACY.sanitize_messages(messages)
                else:
                    outbound_messages = messages
                # send_messages 里也会兜底 sanitize，但这里显式做一次，
                # 让读者一眼看到 messages 在发送前是干净的。
                # 同时也可以在这里加日志、断言等。
                response = send_messages(outbound_messages, MATERTOOLS, sanitize=False)
                # 更新 token 数
                if hasattr(response, 'usage') and response.usage:
                    usage = response.usage
                    total_tokens_used += usage.total_tokens
            except Exception as e:
                print(f"[API ERROR] {e}")
                # 构造一个错误消息，让 Agent 继续
                messages.append({"role": "user", "content": f"API 调用失败：{e}"})
                continue

            msg = response.choices[0].message
            # ---- 入站还原：把 LLM 响应中的占位符还原为原文 ----
            if PRIVACY.is_enabled():
                if not PRIVACY.restore_message(msg):
                    print("\033[91m[privacy] 警告：pydantic 对象还原失败，"
                          "落盘内容可能含占位符。\033[0m")
            # ===== 到这里，msg 的所有字段已经是原文 =====
            tool_calls = getattr(msg, 'tool_calls', None)
            content = getattr(msg, 'content', None)
            reasoning = getattr(msg, 'reasoning_content', None)
            # ===== 打印响应详情 =====
            if tool_calls:
                tool_calls_str = str(tool_calls)
                if len(tool_calls_str) > 100:
                    tool_calls_str = tool_calls_str[:100] + "... (truncated)"
                print(f"\033[3;90m[AGENT RESPONSE] tool_calls: {tool_calls_str}\033[0m")
                print("   (输入 /show tool 查看详情)")
            if reasoning:
                # 思考内容
                if output_callback:
                    output_callback('thinking', {'content': reasoning})
                else:
                    framed_print("Thinking", reasoning, "info")
            if content:
                # ===== 打印内容 =====
                # 回答内容
                if output_callback:
                    output_callback('answer', {'content': content})
                else:
                    framed_print("Answer", content, "info")
            if tool_calls:
                # ---------- 1. 落盘 assistant 消息（含 tool_calls） ----------
                msg_dict = msg.model_dump()
                # 保证每个 tool_call 都有 id（防止后端返回空 id 导致后续 400）
                call_ids = _ensure_tool_call_ids(msg_dict)
                messages.append(msg_dict)
                # ---------- 2. 分类：并行安全工具 vs 串行工具 ----------
                # 用 index 而不是 tc.id 来跟踪结果，彻底避免 id 重复/缺失的问题
                parallel_indices: list[int] = []
                serial_indices: list[int] = []
                for i, tc in enumerate(tool_calls):
                    if tc.function.name in PARALLEL_SAFE_TOOLS:
                        parallel_indices.append(i)
                    else:
                        serial_indices.append(i)
                # 结果槽：按 index 存放，最后按原顺序取用
                results: list[Optional[str]] = [None] * len(tool_calls)
                # ---------- 3. 并行执行安全工具 ----------
                if parallel_indices:
                    future_to_idx: dict = {}
                    for i in parallel_indices:
                        # 提交到全局单例线程池；max_workers 已限制并发上限
                        future = _TOOL_EXECUTOR.submit(
                            _execute_single_tool, tool_calls[i], output_callback
                        )
                        future_to_idx[future] = i
                    for future in as_completed(future_to_idx):
                        i = future_to_idx[future]
                        tc = tool_calls[i]
                        try:
                            _, result = future.result()
                            results[i] = result
                        except Exception as e:
                            # 单个工具失败不影响其他工具
                            results[i] = f"Parallel execution error ({tc.function.name}): {e}"
                # ---------- 4. 串行执行有副作用的工具 ----------
                for i in serial_indices:
                    tc = tool_calls[i]
                    try:
                        _, result = _execute_single_tool(tc, output_callback)
                        results[i] = result
                    except Exception as e:
                        results[i] = f"Tool execution error ({tc.function.name}): {e}"
                # ---------- 5. 按原始顺序追加 tool 结果消息 ----------
                # 关键：用 call_ids[i] 而不是 tc.id，确保 id 非空且与 assistant 消息中的一致
                for i, tc in enumerate(tool_calls):
                    result = results[i] if results[i] is not None else "Error: Result not found"
                    if output_callback:
                        output_callback('tool_call', {
                            'name': tc.function.name,
                            'arguments': tc.function.arguments,
                        })
                        output_callback('tool_result', {
                            'tool': tc.function.name,
                            'result': result,
                        })
                    messages.append({
                        "role": "tool",
                        "content": result,
                        "tool_call_id": call_ids[i],   # ← 用规范化后的 id
                    })
            else:
                # ===== 没有工具调用，进入最终化 =====
                print("[AGENT] No tool_calls, entering finalize")

                shell_decision = run_shell_hooks('Stop', {})  # data 可为空
                if shell_decision and shell_decision.get('decision') == 'block':
                    print("[HOOK DEBUG] Stop hook blocked, continuing loop")
                    error_msg = f"Stop blocked by shell hook: {shell_decision.get('reason')}"
                    messages.append({"role": "user", "content": error_msg})
                    messages.append({"role": "assistant", "content": "收到，我将修复问题。", "reasoning_content": ""})
                    continue  # 继续循环
                # 尝试结束前钩子（如测试门控）
                end_decision = HOOK.trigger('agent_loop_end', messages)
                if end_decision and end_decision.get('decision') == 'block':
                    print("[HOOK DEBUG] agent_loop_end blocked, continuing loop")
                    # 测试失败，将错误信息插入对话，让 Agent 修复
                    error_msg = f"测试失败，请修复：{end_decision.get('reason')}"
                    messages.append({"role": "user", "content": error_msg})
                    messages.append({"role": "assistant", "content": "收到，我将修复测试问题。"})
                    continue  # 继续循环，Agent 会收到失败信息并尝试修复
                else:
                    # 正常结束，发送最终答案
                    # 提取最终回答（优先取最后一条非空 assistant 消息）
                    final_content = None
                    for m in reversed(messages):
                        role = m.get("role") if isinstance(m, dict) else getattr(m, "role", None)
                        if role == "assistant":
                            content = m.get("content") if isinstance(m, dict) else getattr(m, "content", None)
                            if content:
                                final_content = content
                                break
                    # 若全部为空，则取最后一条 assistant（可能为空）
                    if final_content is None:
                        for m in reversed(messages):
                            role = m.get("role") if isinstance(m, dict) else getattr(m, "role", None)
                            if role == "assistant":
                                final_content = m.get("content") if isinstance(m, dict) else getattr(m, "content", None)
                                break
                    # 发送最终结果（回调会显示 [最终]）
                    if output_callback:
                        output_callback('final', {'content': final_content or "（Agent 未生成回答）"})
                    # 如果无回调（例如 headless 模式），则直接打印
                    else:
                        print(final_content or "（Agent 未生成回答）")
                    break  # 测试通过或无需测试，正常结束
    finally:
        # 其他清理工作（如有）
        pass



# CLI前端
#字体加粗
def render_bold(text: str) -> str:
    """将 **text** 转换为 ANSI 粗体序列，同时避免处理代码块内的内容"""
    # 简单实现：只处理非代码块部分，但逐行处理时已经区分了代码块
    # 因此这里直接替换即可，因为调用时已按行区分
    bold_pattern = r'\*\*(.*?)\*\*'   # 非贪婪匹配
    return re.sub(bold_pattern, r'\033[1m\1\033[0m', text)
#前端交互呈现的代码形式
def print_formatted_content(content: str):
    """
    按行渲染 Agent 的回答内容：
      - 代码块（由 ``` 包裹）保留原始缩进，不进行折行或额外着色；
      - 非代码块中，以 '+ ' 开头的行显示为绿色，以 '- ' 开头的行显示为红色；
      - 其余文本正常显示（保留原始换行）。
    """
    lines = content.splitlines()
    in_code_block = False
    GREEN = "\033[92m"
    RED = "\033[91m"
    RESET = "\033[0m"

    for line in lines:
        # 检测代码块边界（支持 ``` 单独一行）
        if line.strip().startswith("```"):
            in_code_block = not in_code_block
            # 代码块标记本身也打印出来（可选），这里直接打印原行
            print(line)
            continue

        if in_code_block:
            # 代码块内部：原样输出，不进行任何着色或折行
            print(line)
        else:
            #非代码块：先加粗渲染，再检测 diff 标记
            line = render_bold(line)   # 将 **text** 转义为 ANSI 粗体
            if line.startswith("+ "):
                print(f"{GREEN}{line}{RESET}")
            elif line.startswith("- "):
                print(f"{RED}{line}{RESET}")
            else:
                print(line)
#输出的整体前端
def console_output_callback(level: str, data: dict):
    """Rich 版本的回调，压缩显示，保留历史记录"""
    if level == 'thinking':
        content = data.get('content', '')
        # 存储原内容（供 /show thought）
        HISTORY_THOUGHTS.append(content)
        render_thinking(content, show_full=False)

    elif level == 'answer':
        content = data.get('content', '')
        render_answer(content)

    elif level == 'tool_call':
        name = data.get('name', '')
        args = data.get('arguments', '')
        HISTORY_TOOL_CALLS.append({'name': name, 'args': args, 'result': None})
        render_tool_call(name, args)

    elif level == 'tool_result':
        tool = data.get('tool', '')
        result = data.get('result', '')
        # 更新最近一次匹配的工具调用结果
        if HISTORY_TOOL_CALLS and HISTORY_TOOL_CALLS[-1]['name'] == tool and HISTORY_TOOL_CALLS[-1]['result'] is None:
            HISTORY_TOOL_CALLS[-1]['result'] = result
        render_tool_result(tool, result)

    elif level == 'final':
        content = data.get('content', '')
        render_final(content)

    elif level == 'system':
        # 过滤掉 Calling LLM 和 Total tokens 的消息，其余正常打印
        msg = data.get('content', '')
        if 'Calling LLM' in msg or 'Total tokens' in msg:
            return  # 由 llm_status 处理，这里不再打印
        render_system(msg)
    # 显示 Token 消耗
    elif level == 'usage':
        # 不再打印，因为 token 信息已合并到 Calling LLM 行
        pass
# ==================== 用户输入（支持多行 + 粘贴） ====================
def read_user_input() -> str:
    """
    读取用户输入，优先使用 prompt_toolkit：
        - Enter        → 提交
        - Alt+Enter    → 换行（部分终端可能失效）
        - Ctrl+J       → 换行（兜底）
        - 多行粘贴     → 自动整体接收，不会中途截断
        - Ctrl+C       → 抛 KeyboardInterrupt（由主循环处理）
        - Ctrl+D       → 抛 EOFError（由主循环处理）

    未安装 prompt_toolkit 时自动回退到单行 input()，
    行为与原来一致（换行需手打反斜杠，但至少不会报错）。
    """
    try:
        from prompt_toolkit import prompt as pt_prompt
        from prompt_toolkit.key_binding import KeyBindings
        from prompt_toolkit.formatted_text import HTML
    except ImportError:
        # ---------- 回退：朴素单行输入 ----------
        return input("\n\033[96m>>> 降旨：\033[0m").strip()

    kb = KeyBindings()

    @kb.add("enter")
    def _(event):
        """Enter：提交"""
        event.current_buffer.validate_and_handle()

    @kb.add("escape", "enter")
    def _(event):
        """Alt+Enter：插入换行"""
        event.current_buffer.insert_text("\n")

    @kb.add("c-j")
    def _(event):
        """Ctrl+J：插入换行（某些终端 Alt+Enter 不生效时的兜底）"""
        event.current_buffer.insert_text("\n")

    text = pt_prompt(
        HTML("\n<ansicyan><b>&gt;&gt;&gt; 降旨：</b></ansicyan>"),
        multiline=True,
        key_bindings=kb,
        # 续行时缩进对齐（和 ">>> 降旨：" 视觉宽度差不多）
        prompt_continuation=lambda width, line_number, is_soft_wrap: " " * 8,
    )
    return text.strip()



#统一的资源重载函数
def reload_user_resources():
    """
    重新加载用户工作区（CURRENT_WORKDIR）下的所有自定义资源：
    - 技能 (skills/)
    - 子代理 (subagent/)
    - 钩子 (hooks/)
    - MCP 配置 (MCP/mcp_config.json)
    内置资源（项目根目录下的同名文件夹）具有最高优先级，不会被覆盖。
    """
    global MATERTOOLS   # 需要修改全局工具列表

    # 1. 加载用户技能（内置优先）
    SKILL_LOADER.load_user(get_skills_user_dir())

    # 2. 加载用户子代理（内置优先）
    SUBAGENT_LOADER.load_user(CURRENT_WORKDIR / "subagent")

    # 3. 加载用户钩子：先清除旧用户钩子，再加载新钩子
    HOOK.unregister_by_source("user")
    load_hooks_from_folder(CURRENT_WORKDIR / "hooks", HOOK, source="user")

    # 4. 加载用户 MCP 配置并重连（内置优先）
    user_mcp_config = CURRENT_WORKDIR / "MCP" / "mcp_config.json"
    reload_mcp_user_config(user_mcp_config)   # 此函数会合并用户配置并重连所有服务器

    # 5. 更新主代理工具列表：移除所有旧的 MCP 工具，添加新加载的 MCP 工具
    #    移除以 "mcp_" 开头的工具
    MATERTOOLS = [t for t in MATERTOOLS if not t.get("function", {}).get("name", "").startswith("mcp_")]
    MATERTOOLS.extend(get_mcp_tools())        # 获取最新 MCP 工具定义



# ==================== Logo 渲染辅助 ====================
LOGO_SIZES = (44, 32, 60, 80)   # 优先小尺寸：Baize 变宽了，logo 要缩
FORCE_LOGO_WIDTH = 44            # 强制用 44 列；None=自动

_ANSI_RE = re.compile(r'\x1b\[[0-9;]*m')

def _strip_ansi(text: str) -> str:
    return _ANSI_RE.sub('', text)

def _display_width(text: str) -> int:
    return wcwidth.wcswidth(_strip_ansi(text))

def _read_clean_lines(path: Path) -> list:
    """读取文本文件，并去掉首尾「视觉空白行」"""
    try:
        lines = path.read_text(encoding='utf-8').splitlines()
    except Exception:
        return []
    while lines and _display_width(lines[-1]) == 0:
        lines.pop()
    while lines and _display_width(lines[0]) == 0:
        lines.pop(0)
    return lines

def _load_best_logo(available_width: int) -> list:
    """根据可用宽度挑选最合适的 logo（预生成的多个尺寸）"""
    # 手动指定优先
    if FORCE_LOGO_WIDTH is not None:
        p = project_root / f"logo_{FORCE_LOGO_WIDTH}.txt"
        if p.exists():
            return _read_clean_lines(p)

    # 从大到小挑第一个放得下的
    for w in LOGO_SIZES:
        if w <= available_width:
            p = project_root / f"logo_{w}.txt"
            if p.exists():
                return _read_clean_lines(p)

    # 都放不下 → 用最小的
    for w in reversed(LOGO_SIZES):
        p = project_root / f"logo_{w}.txt"
        if p.exists():
            return _read_clean_lines(p)

    # 最后回退到旧 logo.txt
    p = project_root / "logo.txt"
    if p.exists():
        return _read_clean_lines(p)
    return []
    
# ---- 黑金着色常量 ----
_BG_BLACK    = "\033[48;5;233m"   # 近乎纯黑背景
_GOLD_BRIGHT = "\033[38;5;220m"   # 亮金（主体字形）
_GOLD_DARK   = "\033[38;5;136m"   # 暗金（描边/阴影）
_GOLD_MID    = "\033[38;5;178m"   # 中金（做渐变过渡）
_RESET       = "\033[0m"


def _colorize_baize_line(line: str, row_idx: int, total: int) -> str:
    """
    黑金配色渲染一行 Baize 艺术字：
      - 前后空格不加黑底（否则会破坏并排布局的留白）
      - 中间部分整体套「黑底 + 金色前景」
      - █ 用亮金，▀▄ 用暗金 → 形成浮雕感
      - 整块再叠加纵向渐变（亮金 220 → 中金 178 → 暗金 136）
    """
    if not line:
        return line

    # 从亮金 → 暗金做逐行渐变
    if total <= 1:
        ratio = 0.0
    else:
        ratio = row_idx / (total - 1)
    # 渐变代码：220 → 178 → 136
    if ratio < 0.5:
        code = 220 if ratio < 0.25 else 178
    else:
        code = 136 if ratio > 0.75 else 178
    body_color = f"\033[38;5;{code}m"

    # 分离前后空格
    stripped_left = line.lstrip()
    left_pad_len = len(line) - len(stripped_left)
    left_pad = line[:left_pad_len]
    core = stripped_left.rstrip()
    right_pad = line[left_pad_len + len(core):]

    # 逐字符着色
    out = [left_pad, _BG_BLACK, body_color]
    for ch in core:
        if ch in "▀▄":
            out.append(_GOLD_DARK)   # 装饰条固定暗金
            out.append(ch)
            out.append(body_color)   # 恢复主体色
        elif ch == "█":
            out.append(ch)
        else:
            out.append(ch)
    out.append(_RESET)
    out.append(right_pad)
    return "".join(out)



# 主程序入口
def main():
    '''CLI主入口'''
    # ══════════════════════════════════════════════════════════════
    # ★ UTF-8 初始化（必须放在最前面，先于任何 print）
    #   - PYTHONIOENCODING：让所有 Python 子进程使用 UTF-8 输出
    #   - reconfigure：让白泽自身的 stdout/stderr 也使用 UTF-8
    # 两者缺一不可：
    #   - reconfigure 只影响当前进程
    #   - PYTHONIOENCODING 只影响子进程
    # Windows 下默认是 GBK（cp936），遇到 UTF-8 的中文/emoji 会崩。
    # ══════════════════════════════════════════════════════════════
    os.environ.setdefault('PYTHONIOENCODING', 'utf-8')
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        # 极端情况（如 stdout 被替换成非 TextIOWrapper）时静默跳过
        pass
    # ══════════════════════════════════════════════════════════════
    global ACTIVE_SKILL,SESSION_HISTORY
    # ---------- 新增启动标语 ----------
    print(f"\033[90m◈ 白泽 · 灵械核心 v3.2.6  |  链接《山海经》数据流 ...\033[0m")
    print(f"\033[90m◈ 工作目录: {CURRENT_WORKDIR}\033[0m\n")
    # ===== 关闭 utils 中的详细打印 =====
    utils.PRINT_DETAILS = False
    # 加载内置钩子到全局 HOOK
    load_hooks_from_folder(project_root / "hooks", HOOK, source="builtin")
    # ========== 1. 初始化 MCP 管理器（内置配置） ==========
    # init_mcp_client 会设置全局 _global_mcp_manager，并连接内置配置的服务器
    init_mcp_client(project_root / "MCP" / "mcp_config.json")
    # ========== 1.5 初始化隐私会话 ==========
    # 每次启动生成独立会话，避免上次进程的映射（若有持久化）串入
    PRIVACY.new_session()
    print(f"\033[90m[隐私] 会话 ID: {PRIVACY.session_id}\033[0m")
    # ========== 2. 注册代码内嵌的钩子（内置优先级） ==========
    # 这些钩子不是文件夹中的脚本，而是直接定义的函数，属于“内置”的一部分
    HOOK.register('before_tool_call', hook_sensitive_file_protection, source="builtin")
    HOOK.register('before_tool_call', hook_dangerous_command, source="builtin")
    HOOK.register('after_tool_call', hook_audit_log, source="builtin")
    HOOK.register('after_tool_call', hook_auto_format, source="builtin")
    HOOK.register('after_tool_call', hook_lint_feedback, source="builtin")
    HOOK.register('agent_loop_end', hook_test_gate, source="builtin")
    # ========== 4. 加载用户工作区资源（技能、子代理、钩子、MCP） ==========
    # 此函数会合并用户配置（内置优先），并更新 MATERTOOLS
    reload_user_resources()
    # ========== 5. 打印 LOGO 和欢迎信息（零依赖方案） ==========
    # 确保 Windows 终端支持 ANSI 转义码（标准库 os 实现，无需安装）
    if os.name == 'nt':
        subprocess.run('', shell=True) 

    term_width = shutil.get_terminal_size().columns
    # === 定义黑金主题颜色 ===
    GOLD = "\033[38;5;220m"       # 亮金
    DARK_GOLD = "\033[38;5;214m"  # 暗金
    GRAY = "\033[90m"
    WHITE = "\033[97m"
    BOLD = "\033[1m"
    RESET = "\033[0m"
    # 辅助函数：去除 ANSI 转义码计算纯文本长度（保证边框对齐）
    def strip_ansi(text):
        return re.sub(r'\x1b\[[0-9;]*m', '', text)
    # 辅助函数：计算实际显示宽度（兼容中文）
    def display_width(text):
        return wcwidth.wcswidth(strip_ansi(text))

    # ===== 读取右侧 "Baize" 艺术字 =====
    text_path = project_root / "logo_text.txt"
    text_lines = _read_clean_lines(text_path) if text_path.exists() else []
    text_width = max((_display_width(l) for l in text_lines), default=0)

    gap = 4           # logo 与文字之间的水平间距
    side_margin = 6   # 左右各留 2 列，避免贴边
    available_for_logo = term_width - text_width - gap - side_margin

    # 根据剩余宽度自动挑选 logo 尺寸
    if text_lines and available_for_logo > 0:
        logo_lines = _load_best_logo(available_for_logo)
    else:
        logo_lines = _read_clean_lines(project_root / "logo.txt")

    # ===== 渲染 =====
    if logo_lines:
        if text_lines and available_for_logo > 0:
            # ---------- 并排布局 ----------
            n_logo = len(logo_lines)
            n_text = len(text_lines)
            # 高度不够一侧，垂直居中补齐
            if n_text < n_logo:
                top = (n_logo - n_text) // 2
                text_padded = [""] * top + text_lines + [""] * (n_logo - n_text - top)
                logo_padded = list(logo_lines)
            else:
                top = (n_text - n_logo) // 2
                logo_padded = [""] * top + list(logo_lines) + [""] * (n_text - n_logo - top)
                text_padded = list(text_lines)

            logo_max_w = max((_display_width(l) for l in logo_padded), default=0)
            total_w = logo_max_w + gap + text_width
            left_margin = max(0, (term_width - total_w) // 2)
            n_rows = len(logo_padded)

            for i in range(n_rows):
                ll = logo_padded[i]
                tl = text_padded[i]
                ll_w = _display_width(ll)
                pad = " " * max(0, logo_max_w - ll_w + gap)
                if tl.strip():
                    colored_tl = _colorize_baize_line(tl, i, n_rows)
                else:
                    colored_tl = tl
                print(" " * left_margin + ll + pad + colored_tl)
        else:
            # ---------- 终端太窄 → 回退到堆叠 ----------
            for line in logo_lines:
                w = _display_width(line)
                print(" " * max(0, (term_width - w) // 2) + line)
            if text_lines:
                print()
                total = len(text_lines)
                for i, line in enumerate(text_lines):
                    w = _display_width(line)
                    if line.strip():
                        line = _colorize_baize_line(line, i, total)
                    print(" " * max(0, (term_width - w) // 2) + line)

    # --- 副标题 & 自我介绍 ---
    subtitle = f"{GOLD}{BOLD}◈ Baize -- Coding Agent{RESET}"
    w = _display_width(subtitle)
    print(" " * max(0, (term_width - w) // 2) + subtitle)

    self_intro = f"{GRAY}知无不言，守口如瓶。{RESET}"
    w = _display_width(self_intro)
    print(" " * max(0, (term_width - w) // 2) + self_intro)

    print()  # Logo 区域结束后的空行
    # 打印欢迎信息（去掉外框线，纯文本居中显示）
    welcome_lines = [
        f"{GOLD}{BOLD}  ◈ 灵兽归位！{RESET}",
        f"{GRAY}  LLM · API 计费信息{RESET}",
        f"{GRAY}  工作目录：{CURRENT_WORKDIR}{RESET}",
        f"{GRAY}  输入技巧：Enter 提交 · Alt+Enter或Ctrl+J换行 · 支持整段粘贴{RESET}",
        "",
        f"{GOLD}{BOLD}◈ 初问白泽{RESET}",
        f"{GRAY}  询问 Baize 创建一个新应用或开发一个软件{RESET}",
        f"{GRAY}  多语言：直接说 English/日本語/한국어/Español 即可自动切换，或用 /lang 命令{RESET}",
        f"{GRAY}  隐私脱敏(Privacy desensitization)：说 '开启隐私脱敏' 或输入 /privacy on{RESET}",
        "",
        f"{GOLD}{BOLD}◈ 天机录{RESET}",
        f"{GRAY}  增加SPSS与SQL的MCP配置{RESET}",
        f"{GRAY}  修复部分loop阻塞问题{RESET}",
        f"{GRAY}  修复'gkb'问题{RESET}"
    ]
    for line in welcome_lines:
        if line == "":
            print()  # 空行直接打印
            continue
        width = display_width(line)
        left_pad = max(0, (term_width - width) // 2)
        print(" " * left_pad + line)
    print()
    # ---- 加载会话历史 ----
    non_system = load_session(CURRENT_WORKDIR)
    SESSION_HISTORY = [{"role": "system", "content": build_system_prompt()}] + non_system
    if non_system:
        print(f"[系统] 从 {CURRENT_WORKDIR / '.baize_session.json'} 加载了 {len(non_system)} 条历史消息。")

    # ---- 注册退出钩子（确保程序退出时提交 Git） ----
    atexit.register(commit_on_exit)
   # ========== 6. 主交互循环 ==========
    while True:
        # 打印一条分隔线（灰色横线，占满终端宽度）
        print("\033[90m" + "─" * shutil.get_terminal_size().columns + "\033[0m")
        try:
            user_input = read_user_input() 
        except KeyboardInterrupt:
            # Ctrl+C：仅取消本次输入，不退出程序
            print("\n\033[90m[已取消本次输入]\033[0m")
            continue
        except EOFError:
            print("\n退出。")
            break

        if not user_input:
            continue
        # ===== 自然语言隐私控制 =====
        if not user_input.startswith("/") and len(user_input) <= 30:
            intent = detect_privacy_intent(user_input)
            if intent is not None:
                action, value = intent
                if action == "set_mode":
                    if PRIVACY.set_mode(value):
                        label = {
                            MODE_OFF: "已关闭",
                            MODE_STANDARD: "已开启（标准模式）",
                            MODE_STRICT: "已开启（严格模式）",
                        }.get(value, value)
                        print(f"\033[90m[系统] 隐私脱敏{label}。\033[0m")
                    else:
                        print("\033[91m[系统] 切换隐私模式失败。\033[0m")
                elif action == "show_status":
                    stats = PRIVACY.get_stats()
                    print(f"\033[90m[系统] 隐私脱敏模式：{stats['mode']}；"
                        f"启用规则 {stats['active_rules']} 条；"
                        f"当前映射 {stats['active_placeholders']} 条。\033[0m")
                continue  # 不把控制指令发给 LLM
        # ===== 自动检测用户输入语言并切换 =====
        # 只在"非命令"输入时检测（避免 /show 之类的命令被误判）
        if not user_input.startswith("/"):
            detected = detect_language(user_input)
            if detected and detected != CURRENT_LANGUAGE:
                if set_language(detected):
                    lang_name = SUPPORTED_LANGUAGES.get(detected, detected)
                    print(f"\033[90m[系统] 已检测到输入语言为 {lang_name}，白泽已切换为 {lang_name} 交互。\033[0m")
        # 处理管理命令（原有的斜杠命令分支，紧跟其后）
        if user_input.startswith("/"):
            cmd = user_input.lower()  # 用于匹配内置命令
            # ----- 内置命令（固定） -----
            if cmd in ("/exit", "/quit"):
                print("再见！")
                break
            elif cmd == "/compact":
                # 手动压缩：只压缩非系统部分
                non_system = [m for m in SESSION_HISTORY if m.get("role") != "system"]
                if len(non_system) > 1:  # 至少有一条对话
                    print("[系统] 正在压缩上下文...")
                    SESSION_HISTORY[:] = auto_compact(SESSION_HISTORY)
                    print("[系统] 压缩完成。")
                else:
                    print("[系统] 当前对话太短，无需压缩。")
                continue
            elif cmd == "/clear":
                # 清除对话历史（保留系统消息）
                system_msgs = [m for m in SESSION_HISTORY if m.get("role") == "system"]
                SESSION_HISTORY[:] = system_msgs
                # 重置待办列表
                TODO.items = []
                # 清空历史记录（思考内容和工具调用）
                HISTORY_THOUGHTS.clear()
                HISTORY_TOOL_CALLS.clear()
                # 卸载当前激活的技能
                ACTIVE_SKILL = None
                # 新增：轮换隐私会话
                PRIVACY.new_session()
                print("[系统] 已清除所有对话历史、待办列表、思考记录和工具调用记录。")
                print(f"[系统] 隐私会话已轮换（新 ID: {PRIVACY.session_id}）。")
                continue
            elif cmd == "/show thought":
                if HISTORY_THOUGHTS:
                    print(f"\n完整思考内容（共 {len(HISTORY_THOUGHTS)} 条）：")
                    for i, t in enumerate(HISTORY_THOUGHTS, 1):
                        print(f"{i}. {t}")
                else:
                    print("没有思考记录。")
                continue
            elif cmd == "/show tool":
                if HISTORY_TOOL_CALLS:
                    print(f"\n工具调用记录（共 {len(HISTORY_TOOL_CALLS)} 条）：")
                    for i, tc in enumerate(HISTORY_TOOL_CALLS, 1):
                        print(f"{i}. 工具: {tc['name']}")
                        print(f"   参数: {tc['args']}")
                        print(f"   结果: {tc['result']}")
                else:
                    print("没有工具调用记录。")
                continue
            elif cmd == "/show all":
                # 合并显示思考与工具（可自行扩展）
                print("=== 全部记录 ===")
                for msg in SESSION_HISTORY:
                    print(f"{msg.get('role')}: {msg.get('content', '')[:200]}")
                continue
            elif cmd == "/commit":
                save_session(CURRENT_WORKDIR, commit_to_git=True)
                print("[系统] 会话已手动保存并提交到 Git。")
                continue
            elif cmd == "/skills":
                print("\n[系统] 可用技能列表：")
                print(SKILL_LOADER.get_descriptions())
                continue
            elif cmd == "/skills reload":
                SKILL_LOADER.load_user(get_skills_user_dir())
                print("[系统] 已重新加载用户技能。")
                continue
            elif cmd == "/unload":
                if ACTIVE_SKILL:
                    print(f"[系统] 已卸载技能 '{ACTIVE_SKILL}'。")
                    ACTIVE_SKILL = None
                else:
                    print("[系统] 当前没有加载任何技能。")
                continue
            elif cmd == "/review":   # ★ 如果你的是 user_input == 就改这个变量名
                # 检查会话里是否有编程操作
                if not SESSION_HISTORY:
                    render_system("当前会话没有编程/文件写入操作，可能无需生成审查报告。")
                elif not is_coding_task(SESSION_HISTORY):
                    render_system(
                        "当前会话没有编程/文件写入操作，无法生成审查报告。\n"
                        "提示：需要先让 Baize 完成一个包含 run_write / run_edit 的任务。"
                    )
                else:
                    # 强制重新生成（把上次写入次数清零）
                    _REVIEW_STATE["last_write_count"] = 0
                    render_system("[审查报告] 手动触发，开始生成…")
                    _maybe_generate_project_review(SESSION_HISTORY)
                continue   # ★ 保持和已有命令一致的风格
            #/commend切换语言
            elif cmd == "/lang" or cmd.startswith("/lang "):
                parts = user_input.strip().split(maxsplit=1)
                if len(parts) == 1:
                    current_name = SUPPORTED_LANGUAGES.get(CURRENT_LANGUAGE, CURRENT_LANGUAGE)
                    print(f"[系统] 当前语言：{current_name} ({CURRENT_LANGUAGE})")
                    print(f"[系统] 可用语言：")
                    for code, name in SUPPORTED_LANGUAGES.items():
                        marker = " ←" if code == CURRENT_LANGUAGE else ""
                        print(f"    {code:4s}  {name}{marker}")
                    print(f"[系统] 用法：/lang <代码> 或 /lang <语言名>，例如 /lang en 或 /lang English")
                else:
                    target = parts[1].strip()
                    code = LANGUAGE_KEYWORDS.get(target.lower())
                    if not code and target.lower() in SUPPORTED_LANGUAGES:
                        code = target.lower()
                    if code:
                        if set_language(code):
                            print(f"[系统] 已切换语言为：{SUPPORTED_LANGUAGES.get(code, code)}")
                        else:
                            print(f"[系统] 切换失败。")
                    else:
                        print(f"[系统] 不支持的语言：{target}。输入 /lang 查看可用列表。")
                continue
            # 切换隐私保护模式
            elif cmd == "/privacy" or cmd.startswith("/privacy "):
                parts = user_input.strip().split(maxsplit=2)
                sub = parts[1].lower() if len(parts) > 1 else "status"
                if sub in ("status", "show", ""):
                    s = PRIVACY.get_stats()
                    mode_label = {
                        MODE_OFF: "关闭",
                        MODE_STANDARD: "标准模式",
                        MODE_STRICT: "严格模式",
                    }.get(s["mode"], s["mode"])
                    print(f"\n[隐私脱敏]")
                    print(f"  当前模式    : {mode_label} ({s['mode']})")
                    print(f"  会话 ID     : {s.get('session_id', '-')}")
                    print(f"  启用规则数  : {s['active_rules']} / {s['total_rules']}")
                    print(f"  活跃占位符  : {s['active_placeholders']}")
                    print(f"  脱敏调用次数: {s['sanitize_calls']}")
                    print(f"  还原调用次数: {s['restore_calls']}")
                    print(f"  用法：")
                    print(f"    /privacy on        开启标准模式")
                    print(f"    /privacy strict    开启严格模式（含姓名/车牌/QQ/微信）")
                    print(f"    /privacy off       关闭")
                    print(f"    /privacy rules     列出全部规则")
                    print(f"    /privacy clear     清空当前映射")
                    print(f"    /privacy test 文本 测试脱敏效果")
                    continue
                if sub in ("on", "enable", "standard"):
                    PRIVACY.set_mode(MODE_STANDARD)
                    print("[系统] 隐私脱敏已开启（标准模式）。")
                    continue
                if sub in ("off", "disable"):
                    PRIVACY.set_mode(MODE_OFF)
                    print("[系统] 隐私脱敏已关闭。")
                    continue
                if sub == "strict":
                    PRIVACY.set_mode(MODE_STRICT)
                    print("[系统] 隐私脱敏已开启（严格模式，可能误伤普通姓名）。")
                    continue
                if sub == "rules":
                    rules = PRIVACY.list_all_rules()
                    if not rules:
                        print("[系统] 当前没有注册任何规则。")
                        continue
                    print(f"\n[隐私脱敏规则清单] 共 {len(rules)} 条")
                    # 按 mode 分组显示
                    std_rules = [r for r in rules if MODE_STANDARD in r.modes or MODE_STRICT in r.modes]
                    strict_only = [r for r in rules if r.modes == ("strict",)]
                    for group_name, group in (("标准+严格", std_rules), ("仅严格", strict_only)):
                        if not group:
                            continue
                        print(f"\n  【{group_name}】")
                        for r in group:
                            status = "✓" if r.enabled else "✗"
                            modes = ",".join(r.modes)
                            print(f"    [{status}] {r.name:<16s} {r.label:<22s} ({modes})")
                    print(f"\n  用法：")
                    print(f"    /privacy rule-off <name>   禁用某条规则")
                    print(f"    /privacy rule-on  <name>   重新启用")
                    continue
                # ---------- 规则开关 ----------
                if sub in ("rule-on", "rule-off"):
                    # ---- 参数校验 ----
                    if len(parts) < 3 or not parts[2].strip():
                        print(f"[系统] 用法：/privacy {sub} <规则名>")
                        print(f"[系统] 用 /privacy rules 查看所有规则名")
                        continue
                    rule_name = parts[2].strip()
                    # 规则名不允许含空格（防止用户误把多个名字挤在一起）
                    if " " in rule_name:
                        print(f"[系统] 规则名不能含空格：{rule_name!r}")
                        continue
                    # ---- 执行 ----
                    enabled = (sub == "rule-on")
                    ok = PRIVACY.set_rule_enabled(rule_name, enabled)
                    if ok:
                        action = "启用" if enabled else "禁用"
                        # 找到该规则的 label 用于友好回显
                        rule = next((r for r in PRIVACY.list_all_rules()
                                    if r.name == rule_name), None)
                        label = rule.label if rule else rule_name
                        print(f"[系统] 已{action}规则：{rule_name}（{label}）")
                    else:
                        print(f"[系统] 未找到规则：{rule_name!r}")
                        print(f"[系统] 用 /privacy rules 查看所有规则名")
                    continue
                if sub == "clear":
                    PRIVACY.new_session()
                    print(f"[系统] 已清空所有占位符映射，新会话 ID: {PRIVACY.session_id}。")
                    continue
                if sub == "test":
                    if len(parts) < 3:
                        print("[系统] 用法：/privacy test <要测试的文本>")
                        continue
                    sample = parts[2]
                    saved_mode = PRIVACY.mode
                    if saved_mode == MODE_OFF:
                        PRIVACY.set_mode(MODE_STANDARD)
                        print("[系统] 测试时临时启用标准模式。")
                    try:
                        sanitized = PRIVACY.sanitize_text(sample)
                        restored = PRIVACY.restore_text(sanitized)
                        print(f"  原文：{sample}")
                        print(f"  脱敏：{sanitized}")
                        print(f"  还原：{restored}")
                    finally:
                        PRIVACY.set_mode(saved_mode)
                    continue
                print(f"[系统] 未知子命令：{sub}（输入 /privacy 查看用法）")
                continue

            # --- 未匹配内置命令，尝试作为技能名处理 ---
            # 注意：这里使用原输入（去掉首字符）进行匹配，不使用小写转换（保留原始大小写以供展示）
            skill_name_raw = user_input[1:].strip()   # 去掉第一个斜杠
            if not skill_name_raw:
                print("[系统] 请指定技能名称，例如 /brandkit")
                continue
            # 获取所有技能名称（键）
            all_skills = list(SKILL_LOADER.skills.keys())
            # 不区分大小写的包含匹配
            matched = [name for name in all_skills if skill_name_raw.lower() in name.lower()]
            if not matched:
                print(f"[系统] 未找到与 '{skill_name_raw}' 匹配的技能。")
                continue
            # 唯一匹配直接显示
            if len(matched) == 1:
                name = matched[0]
                ACTIVE_SKILL = name   # 这里需要全局变量 ACTIVE_SKILL（或使用 SESSION）
                print(f"[系统] 已加载技能 '{name}'。后续对话将遵循该技能指南。")
                continue
            else:
            # 多个匹配 → 交互选择
                print(f"[系统] 找到多个匹配的技能：")
                for idx, name in enumerate(matched, 1):
                    print(f"  {idx}. {name}")
                print("请输入编号或更精确的名称（直接回车取消）:")
                try:
                    choice = input("> ").strip()
                    if not choice:
                        print("[系统] 已取消。")
                        continue
                    if choice.isdigit():
                        idx = int(choice) - 1
                        if 0 <= idx < len(matched):
                            name = matched[idx]
                            ACTIVE_SKILL = name
                            print(f"[系统] 已加载技能 '{name}'。后续对话将遵循该技能指南。")
                            continue
                        else:
                            print("[系统] 编号超出范围。")
                            continue
                    else:
                        # 尝试用新输入再次匹配（仅限当前候选列表）
                        sub_matched = [name for name in matched if choice.lower() in name.lower()]
                        if len(sub_matched) == 1:
                            name = sub_matched[0]
                            ACTIVE_SKILL = name
                            print(f"[系统] 已加载技能 '{name}'。后续对话将遵循该技能指南。")
                            continue
                        elif len(sub_matched) > 1:
                            print(f"[系统] 仍有多项匹配，请更精确地输入。")
                            continue
                        else:
                            print("[系统] 未匹配，已取消。")
                            continue
                except KeyboardInterrupt:
                    print("\n[系统] 已取消。")
                    continue
                except Exception:
                    print("[系统] 输入无效，已取消。")
                    continue
        # 正常用户消息（非 / 开头的命令）的核心逻辑
        SESSION_HISTORY.append({"role": "user", "content": user_input})
        try:
            agent_loop(SESSION_HISTORY, output_callback=console_output_callback)
        # Ctrl+C 中断处理
        except KeyboardInterrupt:
            print("\n[系统] 操作已被用户中断。")
            # 可选：在对话历史中记录中断事件
            SESSION_HISTORY.append({"role": "assistant", "content": "[操作被用户中断]"})
        except Exception as e:
            print(f"\n\033[31m[错误]\033[0m {e}")
        finally:
            # 每次交互后保存 JSON（不提交 Git）
            save_session(CURRENT_WORKDIR, commit_to_git=False)
    # ========== 7. 程序结束前关闭 MCP 连接（可选） ==========
    from agent.MCP.mcp_client import _global_mcp_manager
    if _global_mcp_manager:
        _global_mcp_manager.shutdown()
    
if __name__ == "__main__":
    main()            

# ==================== 项目审查报告集成（Monkey Patch 方式） ====================
# 通过包装 render_final 自动在"最终答案渲染完毕"后触发审查报告生成。
# 好处：无需修改 agent_loop，无需精确找到插入位置，复制即可生效。
#
# ⚠️ 顺序要求：必须在 `from agent.ui_theme import render_final` 之后
#    （即文件末尾追加天然满足这个顺序）。
from typing import Callable

def _build_review_tools() -> list:
    """筛选只读工具给审查阶段使用。"""
    return [
        t for t in MATERTOOLS
        if (t.get("function") or {}).get("name") in REVIEW_TOOL_NAMES
    ]


def _make_readonly_tool_executor() -> Callable[[str, dict], str]:
    """构造只允许只读工具的执行器。

    自动探测 Baize.py 中实际存在的工具分发函数：
      优先用专门的分发函数（如 `_dispatch_tool_call`）；
      找不到则回退到按工具名查找同名函数（如 `run_read` / `run_glob`）。
    """
    _dispatcher_candidates = (
        "_dispatch_tool_call",
        "dispatch_tool",
        "execute_tool",
        "execute_tool_call",
        "call_tool",
        "run_tool",
    )

    def _executor(name: str, args: dict) -> str:
        if name not in REVIEW_TOOL_NAMES:
            return f"Error: tool '{name}' is not allowed in review mode"

        # 1) 尝试专用分发函数
        for cname in _dispatcher_candidates:
            fn = globals().get(cname)
            if callable(fn):
                try:
                    return fn(name, args)
                except Exception as e:
                    return f"Error (via {cname}): {type(e).__name__}: {e}"

        # 2) 回退：按工具名查找同名函数
        fn = globals().get(name)
        if callable(fn):
            try:
                result = fn(**args) if isinstance(args, dict) else fn(args)
                return result if isinstance(result, str) else str(result)
            except Exception as e:
                return f"Error (direct call {name}): {type(e).__name__}: {e}"

        return f"Error: cannot find tool implementation for '{name}'"

    return _executor


def _make_review_send_fn() -> Callable:
    """构造发送函数：复用 send_messages，隐私模式下自动脱敏。"""
    def _send(msgs, tools):
        if PRIVACY.is_enabled():
            msgs = PRIVACY.sanitize_messages(msgs)
        return send_messages(msgs, tools)
    return _send


def _maybe_generate_project_review(messages: list) -> Optional[dict]:
    """在"最终答案渲染完毕"时自动调用：若为编程任务则生成审查报告。

    幂等性保障：
      - 只有出现新的 run_write / run_edit 操作时才会重新生成
      - 同一个任务（写入次数不变）多次调用不会重复生成
    """
    if not AUTO_REVIEW_ENABLED:
        return None
    if not is_coding_task(messages):
        return None

    current_writes = count_write_ops(messages)
    if current_writes <= _REVIEW_STATE["last_write_count"]:
        return None

    render_system("[审查报告] 检测到编程任务完成，开始生成项目审查报告…")

    try:
        task_summary = extract_task_summary(messages)
        md_path = CURRENT_WORKDIR / REVIEW_REPORT_FILENAME_MD
        docx_path = CURRENT_WORKDIR / REVIEW_REPORT_FILENAME_DOCX

        result = _generate_review_impl(
            workspace=CURRENT_WORKDIR,
            send_fn=_make_review_send_fn(),
            tool_executor=_make_readonly_tool_executor(),
            tools=_build_review_tools(),
            task_summary=task_summary,
            md_output_path=md_path,
            docx_output_path=docx_path,
            max_rounds=REVIEW_MAX_ROUNDS,
            callback=lambda level, data: render_system(data.get("content", "")),
        )

        if result is not None:
            _REVIEW_STATE["last_write_count"] = current_writes
            lines = ["[审查报告] 已生成："]
            lines.append(f"    Markdown: {result['md_path']}")
            if result.get("docx_path"):
                lines.append(f"    Word    : {result['docx_path']}")
            else:
                lines.append("    Word    : 生成失败（见上方日志）")
            render_system("\n".join(lines))
        return result

    except Exception as e:
        render_system(f"[审查报告] 生成过程中出现异常：{type(e).__name__}: {e}")
        return None


# ---------- Monkey Patch：包装 render_final ----------
# 保存原始函数（一次性）
_ORIGINAL_RENDER_FINAL = render_final


def _render_final_with_review(content: str) -> None:
    """包装后的 render_final：先渲染最终答案，再自动触发审查报告。"""
    _ORIGINAL_RENDER_FINAL(content)
    try:
        _maybe_generate_project_review(SESSION_HISTORY)
    except Exception as e:
        # 审查报告的任何失败都不应影响正常流程
        try:
            render_system(f"[审查报告] 自动触发失败：{e}")
        except Exception:
            pass


# 用包装后的版本替换模块命名空间里的 render_final
render_final = _render_final_with_review