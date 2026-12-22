"""
项目审查报告生成模块。

在 Baize agent 完成任务后，若判定为编程/代码类任务，
自动生成一份详细的代码项目审查报告并落盘：
  - 中文文件名
  - 同时产出 .md 和 .docx
  - 存放在执行任务的工作目录

设计要点：
  - 独立于主对话（不污染 SESSION_HISTORY）
  - 只使用只读工具（run_read / run_glob / run_grep / task_list / check_background）
  - 工具执行器由调用方注入，避免与 Baize.py 强耦合，便于单测
  - 失败不阻断主流程（异常内部捕获，返回 None）
  - .docx 优先用 python-docx；若未安装/出错，自动回退到纯标准库实现（零依赖）
"""
from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path
from typing import Callable, Optional
from xml.sax.saxutils import escape as _xml_escape

from agent.core.history import _msg_to_dict


# ==================== 只读工具白名单 ====================
REVIEW_TOOL_NAMES = frozenset({
    "run_read",
    "run_glob",
    "run_grep",
    "task_list",
    "check_background",
})

# 视为"写入操作"的工具（用于判定是否为编程任务）
_WRITE_TOOL_NAMES = frozenset({"run_write", "run_edit"})


# ==================== 提示词 ====================
REVIEW_SYSTEM_PROMPT = """你是白泽（Baize）的**项目审查分析师**。

## 任务背景

刚刚有一个编程/代码任务完成了。你需要深入分析项目，生成一份**详细的代码审查报告**，
帮助开发者进行后续的维护与更新。

## 报告必须覆盖以下 5 个部分

### 1. 项目概览
- 项目类型（Web 应用 / CLI 工具 / 库 / 数据处理脚本 / 等）
- 主要编程语言
- 文件统计（总文件数、代码文件数、配置/文档文件数）
- 项目结构的整体描述

### 2. 目录结构
- 用树形结构展示关键目录和文件
- 每个目录/文件的一句话说明

### 3. 模块与代码详解（**核心部分，必须细化**）
对每个主要代码文件：
- **每个 class**：职责、关键属性、关键方法、与其他 class 的关系
- **每个 def/函数**：实际功能、参数含义、返回值、关键逻辑、被谁调用
- **模块之间的逻辑关系**：
  - 调用链（谁调用谁，从入口到叶子）
  - 数据流（数据如何传递、变换）
  - 依赖关系（谁 import 谁）
- **关键逻辑段落给出代码片段引用**（带行号，格式如 `file.py:42-55`）

### 4. 环境配置说明（**必须解释"为什么"**）
- 依赖文件（requirements.txt / package.json / pyproject.toml / setup.py 等）
- 配置文件（.env / config.* / mcp_config.json / .gitignore 等）
- 环境变量及用途
- **结合项目结构推断这样配置的原因**（如：为什么用这个依赖、为什么有这些环境变量）
- 启动方式与入口（`python main.py` / `npm run dev` / 等）

### 5. 维护建议
- 已知问题：潜在 bug、代码异味、TODO/FIXME/XXX 注释
- 扩展点：易于扩展的位置（如插件接口、配置驱动）
- 注意事项：容易踩的坑（如隐含依赖、顺序敏感、平台限制）

## 你可以使用的工具（**只读**）

- `run_glob`：列出文件（支持 `**` 递归）
- `run_grep`：在文件中搜索文本（支持正则）
- `run_read`：读取文件（可限制行数）
- `task_list`：查看当前任务列表（了解任务上下文）
- `check_background`：查看后台任务状态

## 建议的分析步骤

1. `run_glob` 列出项目文件结构（`**/*`）
2. 识别主要代码文件、配置文件、文档
3. `run_grep` 搜索 `class ` / `def `（Python）或 `function ` / `class `（JS/TS）
4. `run_read` 读取每个主要文件（大文件可分段读取）
5. `run_read` 读取配置文件（requirements.txt / package.json / .env 等）
6. 综合分析，生成报告

## 输出格式

**请只输出 Markdown 格式的报告**，不要有额外的解释性文字。
一级标题固定为 `# 项目审查报告`。

## 注意事项

- 报告使用**简体中文**
- **不要修改任何文件**（你只有只读工具）
- 对超大文件可只读取前几段，避免上下文爆炸
- 如果某个文件是自动生成的（如 lock 文件），可跳过
- 如果发现 TODO/FIXME/XXX，必须在"维护建议"中指出
- 如果项目没有明显的配置文件，要明确说明这一点

## ⚠️ 关键约束（必须遵守）

1. **5 大章节必须全部出现**：即使某章信息不足，也要**明确写出该章节标题** + 「因 XX 限制未完全覆盖」。**绝对不允许省略章节**。
   - 1) 项目概览
   - 2) 目录结构
   - 3) 模块与代码详解
   - 4) 环境配置说明
   - 5) 维护建议

2. **先规划再探索**：探索之前，先用 `run_glob` 列出完整文件树，然后规划"要读哪些文件"，再开始 `run_read`。不要盲目逐个读。

3. **每轮探索后自查**：完成一轮工具调用后，问自己"现在的信息够写 5 章了吗？"
   - 够 → 立即输出完整报告
   - 不够 → 列出还缺什么，继续探索（但要规划好剩余轮次）

4. **控制探索密度**：优先读"入口文件、配置文件、核心模块"，跳过 lock 文件、自动生成文件、二进制文件。

5. **禁止重复探索**：如果连续 3 次读同一个文件或搜索同一模式，说明卡住了——换方向或直接收尾。

6. **报告必须有结尾**：最后的 `## 5. 维护建议` 章节**至少 3 条具体可执行的建议**（不是泛泛而谈）。

"""


def build_review_user_prompt(workspace: Path, task_summary: str = "") -> str:
    parts = [f"项目路径：`{workspace}`"]
    if task_summary:
        parts.append(f"\n### 刚刚完成的任务摘要\n\n{task_summary}")
    parts.append(
        "\n请使用可用工具探索项目，然后生成一份详细的审查报告。"
        "\n\n**请直接输出 Markdown 报告内容**（不要包含 \"以下是报告\" 之类的引导语）。"
    )
    return "\n".join(parts)


# ==================== 任务类型判断 ====================
def is_coding_task(messages: list) -> bool:
    """判断对话是否为编程/代码任务（保守：以写入过文件为准）。"""
    for m in messages:
        if not isinstance(m, dict) or m.get("role") != "assistant":
            continue
        for tc in m.get("tool_calls") or []:
            if not isinstance(tc, dict):
                continue
            name = ((tc.get("function") or {}).get("name") or "")
            if name in _WRITE_TOOL_NAMES:
                return True
    return False


def count_write_ops(messages: list) -> int:
    """统计对话中的写入操作次数，用于避免重复生成报告。"""
    count = 0
    for m in messages:
        if not isinstance(m, dict) or m.get("role") != "assistant":
            continue
        for tc in m.get("tool_calls") or []:
            name = (((tc or {}).get("function") or {}).get("name") or "")
            if name in _WRITE_TOOL_NAMES:
                count += 1
    return count


def extract_task_summary(messages: list, max_chars: int = 2500) -> str:
    """从对话历史中提取任务摘要（首条 user 需求 + 最后一条 assistant 最终答复）。"""
    user_msgs: list[str] = []
    final_answer = ""

    for m in messages:
        if not isinstance(m, dict):
            continue
        role = m.get("role")
        content = m.get("content")
        if role == "user" and isinstance(content, str) and content.strip():
            user_msgs.append(content.strip())
        elif role == "assistant" and isinstance(content, str) and content.strip():
            if not m.get("tool_calls"):
                final_answer = content.strip()

    parts: list[str] = []
    if user_msgs:
        first = user_msgs[0]
        if len(first) > 800:
            first = first[:800] + "..."
        parts.append(f"**原始需求**：{first}")
    if final_answer:
        ans = final_answer
        if len(ans) > 800:
            ans = ans[:800] + "..."
        parts.append(f"**最终回答摘要**：{ans}")

    summary = "\n\n".join(parts)
    if len(summary) > max_chars:
        summary = summary[:max_chars] + "\n... (truncated)"
    return summary


# ==================== Markdown → .docx 转换 ====================

def markdown_to_docx(md_text: str, output_path: Path) -> bool:
    """将 Markdown 文本转换为 .docx 文件。

    优先 python-docx（样式丰富）；
    若未安装或出现任何异常，自动回退到纯标准库实现（零依赖，基础样式）。

    返回：是否成功写入。
    """
    if not md_text:
        return False
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # 1) 优先 python-docx
    try:
        return _markdown_to_docx_lib(md_text, output_path)
    except ImportError:
        pass
    except Exception:
        pass

    # 2) 回退：纯标准库
    try:
        return _markdown_to_docx_stdlib(md_text, output_path)
    except Exception:
        return False


def _markdown_to_docx_lib(md_text: str, output_path: Path) -> bool:
    """使用 python-docx 转换（需 `pip install python-docx`）。"""
    from docx import Document
    from docx.shared import Pt

    doc = Document()

    lines = md_text.split("\n")
    in_code_block = False
    code_lines: list[str] = []

    def _flush_code_block() -> None:
        if not code_lines:
            return
        for code_line in code_lines:
            p = doc.add_paragraph()
            run = p.add_run(code_line if code_line else " ")
            run.font.name = "Courier New"
            run.font.size = Pt(9)

    for line in lines:
        # 代码块开关
        if line.lstrip().startswith("```"):
            if not in_code_block:
                in_code_block = True
                code_lines = []
            else:
                _flush_code_block()
                code_lines = []
                in_code_block = False
            continue

        if in_code_block:
            code_lines.append(line)
            continue

        # 标题
        if line.startswith("### "):
            doc.add_heading(line[4:].strip(), level=3)
        elif line.startswith("## "):
            doc.add_heading(line[3:].strip(), level=2)
        elif line.startswith("# "):
            doc.add_heading(line[2:].strip(), level=1)
        # 分隔线
        elif line.strip() in ("---", "***", "___"):
            pass
        # 空行
        elif not line.strip():
            pass
        # 无序列表
        elif line.lstrip().startswith(("- ", "* ")):
            text = line.lstrip()[2:]
            try:
                doc.add_paragraph(text, style="List Bullet")
            except KeyError:
                doc.add_paragraph("• " + text)
        # 有序列表
        elif re.match(r"^\s*\d+\.\s", line):
            text = re.sub(r"^\s*\d+\.\s+", "", line)
            try:
                doc.add_paragraph(text, style="List Number")
            except KeyError:
                doc.add_paragraph(text)
        # 普通段落
        else:
            doc.add_paragraph(line)

    # 未闭合的代码块也写出
    if in_code_block:
        _flush_code_block()

    doc.save(str(output_path))
    return True


def _markdown_to_docx_stdlib(md_text: str, output_path: Path) -> bool:
    """纯标准库构造 docx（零依赖）。支持标题、段落、列表、代码块的基础样式。"""
    # ---- 1) 解析 markdown 成 (style, text) 序列 ----
    paragraphs: list[tuple[str, str]] = []
    in_code_block = False
    code_lines: list[str] = []

    for line in md_text.split("\n"):
        if line.lstrip().startswith("```"):
            if not in_code_block:
                in_code_block = True
                code_lines = []
            else:
                paragraphs.append(("code", "\n".join(code_lines)))
                in_code_block = False
                code_lines = []
            continue

        if in_code_block:
            code_lines.append(line)
            continue

        if line.startswith("### "):
            paragraphs.append(("h3", line[4:].strip()))
        elif line.startswith("## "):
            paragraphs.append(("h2", line[3:].strip()))
        elif line.startswith("# "):
            paragraphs.append(("h1", line[2:].strip()))
        elif line.strip() in ("---", "***", "___"):
            continue
        elif not line.strip():
            continue
        elif line.lstrip().startswith(("- ", "* ")):
            paragraphs.append(("bullet", line.lstrip()[2:]))
        elif re.match(r"^\s*\d+\.\s", line):
            paragraphs.append(("number", re.sub(r"^\s*\d+\.\s+", "", line)))
        else:
            paragraphs.append(("p", line))

    if in_code_block and code_lines:
        paragraphs.append(("code", "\n".join(code_lines)))

    # ---- 2) 构造 word/document.xml 片段 ----
    body_parts: list[str] = []
    for style, text in paragraphs:
        # 保留换行（用 <w:br/> 表示）
        text_xml_parts: list[str] = []
        for idx, tl in enumerate(text.split("\n")):
            if idx > 0:
                text_xml_parts.append("<w:br/>")
            text_xml_parts.append(_xml_escape(tl))
        text_xml = "".join(text_xml_parts)

        # 样式映射
        if style == "h1":
            ppr = '<w:pStyle w:val="Heading1"/>'
            rpr = '<w:b/><w:sz w:val="48"/>'
        elif style == "h2":
            ppr = '<w:pStyle w:val="Heading2"/>'
            rpr = '<w:b/><w:sz w:val="36"/>'
        elif style == "h3":
            ppr = '<w:pStyle w:val="Heading3"/>'
            rpr = '<w:b/><w:sz w:val="28"/>'
        elif style == "code":
            ppr = ""
            rpr = ('<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New"/>'
                   '<w:sz w:val="18"/>')
        elif style == "bullet":
            ppr = ""
            rpr = ""
            text_xml = "• " + text_xml
        else:
            ppr = ""
            rpr = ""

        p_xml = "<w:p>"
        if ppr:
            p_xml += f"<w:pPr>{ppr}</w:pPr>"
        p_xml += "<w:r>"
        if rpr:
            p_xml += f"<w:rPr>{rpr}</w:rPr>"
        p_xml += f'<w:t xml:space="preserve">{text_xml}</w:t>'
        p_xml += "</w:r></w:p>"
        body_parts.append(p_xml)

    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document '
        'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body>" + "".join(body_parts) + "</w:body></w:document>"
    )

    content_types_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" '
        'ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.'
        'wordprocessingml.document.main+xml"/>'
        "</Types>"
    )

    rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships '
        'xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/'
        'relationships/officeDocument" '
        'Target="word/document.xml"/>'
        "</Relationships>"
    )

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("word/document.xml", document_xml)

    return True

# ==================== 防御性清洗：确保 tool_calls 有 type 字段 ====================
def _ensure_tool_calls_type(messages: list) -> list:
    """确保所有 tool_calls 都有 type 字段，防止 422 错误。

    为什么需要：
      OpenAI 兼容的 API（DeepSeek、Kimi、Qwen 等）对 tool_calls 的 schema
      有严格要求——每个 tool_call 必须有 "type": "function" 字段。
      Baize 的 _msg_to_dict 在把 LLM 响应对象转换为 dict 时没有补这个字段，
      导致 review 阶段消息重新发给 LLM 时被拒绝：
      422 Unprocessable Entity: messages[N]: missing field `type`

    修复范围：
      只修改"dict 类型的 message 里 tool_calls[*]"——若缺 type 则补 "function"。
      已经是完整结构的不动（幂等）。

    副作用：
      原地修改 messages 里的 dict 对象（与 review 模块自身的风格一致）。
    """
    for m in messages:
        if not isinstance(m, dict):
            continue
        tcs = m.get("tool_calls")
        if not tcs:
            continue
        for tc in tcs:
            if isinstance(tc, dict) and "type" not in tc:
                tc["type"] = "function"
    return messages

# ==================== 轮次自适应：软停止 + 卡死检测 ====================

def _inject_user_hint(messages: list, hint: str) -> None:
    """向 messages 追加一条 user 提示，引导 LLM 收敛。"""
    messages.append({"role": "user", "content": hint})


def _detect_repeated_tool_calls(messages: list, last_n: int = 3) -> bool:
    """
    检测最近 N 轮 assistant 消息里的 tool_calls（name + args 组合）是否完全相同。
    用于发现 LLM 陷入死循环（重复探索同一批文件/模式）。

    返回 True 表示卡死。
    """
    sigs = []
    for m in messages:
        if m.get("role") == "assistant" and m.get("tool_calls"):
            sig = tuple(
                (
                    (tc.get("function") or {}).get("name", ""),
                    (tc.get("function") or {}).get("arguments", ""),
                )
                for tc in m["tool_calls"]
            )
            sigs.append(sig)

    if len(sigs) < last_n:
        return False
    tail = sigs[-last_n:]
    return all(s == tail[0] for s in tail)


def _extract_best_final_report(messages: list) -> Optional[str]:
    """
    从历史中提取"最像最终答案"的 assistant 消息。

    优先级：
      1. 最后一条"有实质内容且无 tool_calls"的 assistant（真正的最终答案）
      2. 最后一条"有实质内容"的 assistant（哪怕是中间输出）
    """
    # 优先级 1：有内容且不带 tool_calls
    for m in reversed(messages):
        if m.get("role") == "assistant":
            content = (m.get("content") or "").strip()
            if content and not m.get("tool_calls"):
                return content
    # 优先级 2：任何有内容的 assistant
    for m in reversed(messages):
        if m.get("role") == "assistant":
            content = (m.get("content") or "").strip()
            if content:
                return content
    return None

# ==================== 报告完整性校验 ====================

def _validate_report_sections(report: str) -> tuple[bool, list[str]]:
    """检查报告是否覆盖 5 大章节。返回 (is_complete, missing_sections)。

    容忍多种写法（如"## 1. 项目概览" / "## 项目概览" / "### 项目概览"）。
    只要报告里出现章节标题关键词就算覆盖——不要求严格格式。
    """
    required = [
        ("项目概览",  ["项目概览", "项目概述", "1. ", "1．"]),
        ("目录结构",  ["目录结构", "目录树", "2. ", "2．"]),
        ("模块与代码详解", ["模块与代码", "模块详解", "代码详解", "3. ", "3．"]),
        ("环境配置说明", ["环境配置", "环境依赖", "配置说明", "4. ", "4．"]),
        ("维护建议",  ["维护建议", "维护提示", "后续维护", "5. ", "5．"]),
    ]
    missing: list[str] = []
    for name, keywords in required:
        if not any(kw in report for kw in keywords):
            missing.append(name)
    return (len(missing) == 0, missing)

# ==================== 报告生成主函数 ====================
def generate_project_review(
    *,
    workspace: Path,
    send_fn: Callable,
    tool_executor: Callable[[str, dict], str],
    tools: list,
    task_summary: str = "",
    md_output_path: Optional[Path] = None,
    docx_output_path: Optional[Path] = None,
    max_rounds: int = 300,          # ★ 从 100 提高到 300
    callback: Optional[Callable] = None,
) -> Optional[dict]:
    """生成项目审查报告并落盘（同时产出 .md 与 .docx）。

    ★ 轮次自适应（参考 Baize 主循环 agent_loop 思路）：
      1. 软上限 max_rounds=300，配绝对上限 900
      2. 达软上限动态延长 200 轮（最多延长 3 次 → 到 900）
      3. 80% 阈值注入"软引导"—— 让 LLM 评估是否够，够就收尾、不够就继续
      4. 连续 3 轮相同 tool_calls → 注入干预提示打断死循环
      5. ★ 报告完整性校验：LLM 输出报告后检查 5 章是否齐全
         - 齐全 → 接受并退出
         - 不齐全 → 注入补充提示，继续循环（不 break）
      6. 达绝对上限才强制输出（tools=[]，让 LLM 只能写文本）
    """
    def _emit(level: str, content: str) -> None:
        if callback:
            try:
                callback(level, {"content": content})
                return
            except Exception:
                pass
        print(content)

    _emit("system", "[审查报告] 开始生成项目审查报告…")

    messages: list[dict] = [
        {"role": "system", "content": REVIEW_SYSTEM_PROMPT},
        {"role": "user", "content": build_review_user_prompt(workspace, task_summary)},
    ]

    final_report: Optional[str] = None

    # ===== 轮次自适应状态 =====
    base_rounds = max_rounds
    absolute_max_rounds = base_rounds * 3     # 硬上限 = 3 倍软上限（300 → 900）
    extension_step = 200                       # 每次延长的步长
    current_limit = base_rounds
    _injected_soft_hint = False
    _stuck_injection_count = 0
    _incomplete_report_retries = 0             # ★ 报告不完整时的重试计数

    try:
        round_idx = 0
        while round_idx < absolute_max_rounds:
            # ---------- 达到软上限 → 尝试延长 ----------
            if round_idx >= current_limit:
                if current_limit < absolute_max_rounds:
                    current_limit = min(current_limit + extension_step, absolute_max_rounds)
                    _emit(
                        "system",
                        f"[审查报告] 已达软上限 {round_idx}，动态延长至 {current_limit} 轮，继续探索…",
                    )
                else:
                    _emit(
                        "system",
                        f"[审查报告] 达到绝对上限 {absolute_max_rounds} 轮，强制收尾。",
                    )
                    break

            # ---------- 兜底清洗 #1：send_fn 之前全局扫描 ----------
            _ensure_tool_calls_type(messages)

            # ---------- 软引导：80% 阈值注入一次 ----------
            # ★ 关键改动：不再说"立即停止调用工具"，而是"评估并决策"
            soft_threshold = max(1, int(current_limit * 0.8))
            if not _injected_soft_hint and round_idx >= soft_threshold:
                remaining = current_limit - round_idx
                _inject_user_hint(
                    messages,
                    f"⚠️ 提示：你已完成 {round_idx} 轮探索，当前软上限 {current_limit} 轮，剩余约 {remaining} 轮。\n"
                    f"请评估：**现有信息是否足够覆盖 5 大章节**？\n"
                    f"  - 若足够 → 输出完整的 5 章 Markdown 报告（一级标题 `# 项目审查报告`）\n"
                    f"  - 若不足 → 继续探索缺失部分（但要规划好剩余轮次）\n"
                    f"\n"
                    f"**5 章是强制的**：1) 项目概览 / 2) 目录结构 / 3) 模块与代码详解 / "
                    f"4) 环境配置说明 / 5) 维护建议。\n"
                    f"**信息不足的章节必须明确标注「因 XX 限制未完全覆盖」，但章节本身必须出现，不得省略**。\n"
                    f"如果报告写不到 5 章，会被退回重写——请务必一次写完整。",
                )
                _injected_soft_hint = True
                _emit("system", f"[审查报告] 第 {round_idx} 轮：注入软引导提示。")

            # ---------- 卡死检测：连续 3 轮相同 tool_calls ----------
            if round_idx >= 5 and _detect_repeated_tool_calls(messages, last_n=3):
                if _stuck_injection_count < 2:
                    _inject_user_hint(
                        messages,
                        "⚠️ 检测到你最近 3 轮执行了**完全相同的工具调用**，可能陷入循环。\n"
                        "请**立即停止重复调用**：换一个探索方向，或基于已有信息直接输出报告。\n"
                        "如果信息已足够，请输出完整的 5 章报告。",
                    )
                    _stuck_injection_count += 1
                    _emit("system",
                          f"[审查报告] 第 {round_idx} 轮：检测到循环，注入干预提示。")

            # ---------- 调用 LLM ----------
            response = send_fn(messages, tools=tools)
            msg = response.choices[0].message
            msg_dict = _msg_to_dict(msg)

            # ---------- 兜底清洗 #2 ----------
            _ensure_tool_calls_type([msg_dict])

            messages.append(msg_dict)

            tool_calls = msg_dict.get("tool_calls") or []
            if not tool_calls:
                content = (msg_dict.get("content") or "").strip()
                if content:
                    # ★ 关键改动：完整性校验
                    is_complete, missing = _validate_report_sections(content)
                    if is_complete:
                        final_report = content
                        _emit("system",
                              f"[审查报告] 第 {round_idx + 1} 轮：LLM 输出完整 5 章报告。")
                        break
                    else:
                        # ★ 报告不完整 → 不退出，注入补充提示继续
                        _incomplete_report_retries += 1
                        if _incomplete_report_retries > 3:
                            # 连续 3 次不完整 → 接受现状（避免无限重试）
                            final_report = content
                            _emit("system",
                                  f"[审查报告] 第 {round_idx + 1} 轮：重试 {_incomplete_report_retries} 次后"
                                  f"仍缺章节（{missing}），接受现状。")
                            break
                        _inject_user_hint(
                            messages,
                            f"⚠️ 你刚才输出的报告**缺少以下章节**：{', '.join(missing)}。\n"
                            f"\n"
                            f"**必须包含完整的 5 章**：\n"
                            f"  1) 项目概览  2) 目录结构  3) 模块与代码详解  4) 环境配置说明  5) 维护建议\n"
                            f"\n"
                            f"请采取以下任一策略：\n"
                            f"  a) 如果只是**忘了写章节标题**→ 直接重写完整报告（带上 5 章标题）\n"
                            f"  b) 如果某章**信息确实不足**→ 在报告中明确写出该章节标题 + 「因 XX 限制未完全覆盖」\n"
                            f"  c) 如果还**缺信息** → 继续调用只读工具补充探索（但要在剩余轮次内完成）\n"
                            f"\n"
                            f"**必须一次输出完整 5 章，不得省略任何章节。**",
                        )
                        _emit("system",
                              f"[审查报告] 第 {round_idx + 1} 轮：报告不完整（缺 {missing}），"
                              f"注入补充提示继续（重试 {_incomplete_report_retries}/3）。")
                        round_idx += 1
                        continue   # ★ 不 break，继续循环
                # content 为空 → 无 tool_calls 也无内容，视为异常，继续
                continue

            _emit("system",
                  f"[审查报告] 第 {round_idx + 1} 轮：执行 {len(tool_calls)} 个工具调用…")

            for tc in tool_calls:
                tc_id = tc.get("id", "")
                fn = tc.get("function") or {}
                name = fn.get("name", "")
                args_str = fn.get("arguments", "{}")
                try:
                    args = json.loads(args_str) if isinstance(args_str, str) else (args_str or {})
                except Exception:
                    args = {}

                try:
                    result = tool_executor(name, args)
                except Exception as e:
                    result = f"Error: {type(e).__name__}: {e}"

                if isinstance(result, str) and len(result) > 20000:
                    result = result[:20000] + "\n... (truncated)"

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc_id,
                    "content": result,
                })

            round_idx += 1

        # ---------- 达到绝对上限兜底：强制输出（tools=[]） ----------
        if not final_report:
            _emit("system",
                  f"[审查报告] 达到绝对上限 ({absolute_max_rounds})，强制 LLM 收尾输出…")
            final_report = _extract_best_final_report(messages)

            if not final_report:
                messages.append({
                    "role": "user",
                    "content": (
                        "已达到绝对探索上限。**请立即停止调用工具**，"
                        "基于已收集的信息输出完整的 5 章 Markdown 审查报告：\n"
                        "1) 项目概览  2) 目录结构  3) 模块与代码详解  4) 环境配置说明  5) 维护建议。\n"
                        "即使有章节信息不足，也要明确标注「因轮次/信息限制未完全覆盖」，**不得省略章节**。"
                    ),
                })
                try:
                    force_response = send_fn(messages, tools=[])
                    force_msg = force_response.choices[0].message
                    force_content = getattr(force_msg, "content", "") or ""
                    if force_content.strip():
                        final_report = force_content.strip()
                        _emit("system", "[审查报告] 强制输出成功。")
                except Exception as e:
                    _emit("system", f"[审查报告] 强制输出失败：{e}")

        if not final_report:
            _emit("system", "[审查报告] 未生成有效报告，跳过落盘。")
            return None

        # ---------- 落盘：Markdown ----------
        if md_output_path is None:
            md_output_path = workspace / "项目审查报告.md"
        md_output_path.parent.mkdir(parents=True, exist_ok=True)
        md_output_path.write_text(final_report, encoding="utf-8")
        _emit("system", f"[审查报告] Markdown 已保存：{md_output_path}")

        # ---------- 落盘：Word ----------
        if docx_output_path is None:
            docx_output_path = workspace / "项目审查报告.docx"
        docx_path: Optional[Path]
        if markdown_to_docx(final_report, docx_output_path):
            docx_path = docx_output_path
            _emit("system", f"[审查报告] Word 已保存：{docx_output_path}")
        else:
            docx_path = None
            _emit("system",
                  "[审查报告] Word 生成失败（可尝试 `pip install python-docx` 后重试）。")

        return {
            "md_path": md_output_path,
            "docx_path": docx_path,
            "report_text": final_report,
        }

    except Exception as e:
        _emit("system", f"[审查报告] 生成失败：{type(e).__name__}: {e}")
        return None