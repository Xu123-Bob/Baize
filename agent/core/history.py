# agent/core/history.py
"""
会话历史的核心操作：清洗悬空 tool 消息、token 估算、两级压缩。
所有依赖外部副作用（LLM 调用、磁盘写入、hooks）的都通过参数注入，
方便单测和替换实现。
"""
from __future__ import annotations
import json
import re
import time
from pathlib import Path
from typing import Callable, Optional


# ==================== Token 估算 ====================

# 中英文混排的字符→token 换算系数（经验值）
_CJK_RE = re.compile(r'[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]')

def _count_cjk(s: str) -> int:
    """统计字符串中的中日韩字符数。（惰性迭代，避免大字符串分配列表）。"""
    return sum(1 for _ in _CJK_RE.finditer(s))

def _msg_to_dict(msg) -> dict:
    """把 OpenAI 响应对象或 dict 统一转成 dict。"""
    if isinstance(msg, dict):
        return msg
    d = {"role": getattr(msg, "role", "")}
    if hasattr(msg, "content"):
        d["content"] = getattr(msg, "content")
    if hasattr(msg, "tool_calls") and getattr(msg, "tool_calls"):
        d["tool_calls"] = [
            {
                "id": t.id,
                "type": "function",   # ★ 新增这一行
                "function": {
                    "name": t.function.name,
                    "arguments": t.function.arguments,
                },
            }
            for t in msg.tool_calls
        ]
    if hasattr(msg, "tool_call_id"):
        d["tool_call_id"] = getattr(msg, "tool_call_id")
    return d


def estimate_tokens(messages: list) -> int:
    """
    快速估算：按字符类型加权，误差 ±20%。
    比 tiktoken 快约 1000 倍，用于触发压缩阈值足够。
    """
    total_chars = 0
    cjk_chars = 0
    for m in messages:
        d = _msg_to_dict(m)
        # 只统计 content 和 tool_calls.arguments 的字符
        content = d.get("content") or ""
        if isinstance(content, str):
            total_chars += len(content)
            cjk_chars += _count_cjk(content)
        for tc in d.get("tool_calls") or []:
            args = (tc.get("function") or {}).get("arguments", "")
            if isinstance(args, str):
                total_chars += len(args)
                cjk_chars += _count_cjk(args)

    # 中文字符 ~1.5 字符/token，其余 ~3.5 字符/token
    non_cjk = total_chars - cjk_chars
    return int(cjk_chars / 1.5 + non_cjk / 3.5) + len(messages) * 4


# ==================== 悬空 tool 消息清洗 ====================
def sanitize_history(messages: list) -> list:
    """
    修复悬空的 tool_calls / tool results：
      - assistant 带 tool_calls，但后面没有对应 tool 结果 → 丢弃该调用
      - tool 结果前面没有对应 tool_calls → 丢弃该结果

    ⚠️ 副作用：
        通过 `messages[:] = cleaned` 原地替换列表内容，
        原列表对象本身不变，但内容会被替换。
        返回的也是同一个 messages 对象（便于链式调用）。

    ⚠️ 调用方警告：
        如果你持有 messages 的引用，调用此函数后该引用看到的内容也会变。
        如果你需要保留原始状态，请先 `copy.deepcopy(messages)`。

    ⚠️ 幂等性：
        对同一 messages 重复调用是安全的——第二次调用不会做任何修改。
    """
    called_ids: set = set()
    for m in messages:
        if isinstance(m, dict) and m.get("role") == "assistant" and m.get("tool_calls"):
            for tc in m["tool_calls"]:
                if isinstance(tc, dict) and tc.get("id") is not None:
                    called_ids.add(str(tc["id"]))

    answered_ids: set = set()
    for m in messages:
        if isinstance(m, dict) and m.get("role") == "tool":
            tcid = m.get("tool_call_id")
            if tcid is not None:
                answered_ids.add(str(tcid))

    cleaned = []
    for m in messages:
        if not isinstance(m, dict):
            cleaned.append(m)
            continue
        role = m.get("role")
        if role == "assistant" and m.get("tool_calls"):
            kept = [tc for tc in m["tool_calls"]
                    if str((tc or {}).get("id", "")) in answered_ids]
            if not kept and not m.get("content"):
                continue
            new_m = dict(m)
            if kept:
                new_m["tool_calls"] = kept
            else:
                new_m.pop("tool_calls", None)
            cleaned.append(new_m)
        elif role == "tool":
            if str(m.get("tool_call_id", "")) in called_ids:
                cleaned.append(m)
        else:
            cleaned.append(m)

    messages[:] = cleaned
    return messages


# ==================== 一级压缩：截断旧工具结果 ====================
def micro_compact(messages: list, keep_recent: int = 10) -> list:
    """
    把较早的工具结果替换为简短占位符，只保留最近 keep_recent 个。
    直接修改 messages。
    """
    tool_results: list[tuple[int, dict]] = []
    for idx, msg in enumerate(messages):
        if isinstance(msg, dict) and msg.get("role") == "tool" \
                and isinstance(msg.get("content"), str):
            tool_results.append((idx, msg))

    if len(tool_results) <= keep_recent:
        return messages

    # 构建 tool_call_id -> tool_name 映射
    tool_name_map: dict[str, str] = {}
    for msg in messages:
        if not isinstance(msg, dict) or msg.get("role") != "assistant":
            continue
        for tc in msg.get("tool_calls") or []:
            if isinstance(tc, dict):
                tcid = tc.get("id")
                tname = (tc.get("function") or {}).get("name")
                if tcid and tname:
                    tool_name_map[str(tcid)] = str(tname)

    for _, result in tool_results[:-keep_recent]:
        content = result.get("content")
        if isinstance(content, str) and len(content) > 200:
            tname = tool_name_map.get(str(result.get("tool_call_id", "")), "unknown")
            result["content"] = (
                f"[Previous: used {tname}, result truncated]\n{content[:200]}..."
            )
    return messages


# ==================== 二级压缩：整段摘要 ====================
def auto_compact(
    messages: list,
    *,
    send_fn: Callable,
    transcript_dir: Path,
    hook_trigger: Optional[Callable] = None,
    callback: Optional[Callable] = None,
    redact_messages_fn: Optional[Callable[[list], list]] = None,
) -> list:
    """
    把对话压缩为一段摘要，并把完整对话落盘到 transcript_dir。

    参数（全部显式注入，便于测试与复用）：
      send_fn        : (messages, tools) -> response 的 LLM 调用
      transcript_dir : 转写文件落盘目录
      hook_trigger   : 可选，(event_name, payload) -> Any 的钩子触发器
      callback       : 可选，进度回调 (level, data)
    """
    def _emit(level: str, content: str):
        if callback:
            callback(level, {"content": content})
        else:
            print(content)

    _emit("system", "[压缩] 开始压缩对话上下文...")
    # ---------- 1) 拆分 system 消息与非 system 消息 ----------
    system_msgs = [m for m in messages
                   if (m.get("role") if isinstance(m, dict)
                       else getattr(m, "role", None)) == "system"]
    other_msgs = [m for m in messages
                  if (m.get("role") if isinstance(m, dict)
                      else getattr(m, "role", None)) != "system"]
    # ---------- 2) 落盘 transcript（含可选脱敏）----------
    transcript_dir.mkdir(parents=True, exist_ok=True)
    transcript_path = transcript_dir / f"transcript_{int(time.time())}.jsonl"
    # 2.1) 若注入了脱敏函数，则对消息列表做一次脱敏（返回新列表）
    #      注意：脱敏失败时必须拒绝写出明文，绝不能"降级到明文落盘"
    disk_messages = messages
    redact_failed = False
    if redact_messages_fn is not None:
        try:
            disk_messages = redact_messages_fn(messages)
            # 防御性检查：脱敏函数应返回 list
            if not isinstance(disk_messages, list):
                raise TypeError(
                    f"redact_messages_fn 返回类型错误：{type(disk_messages).__name__}，期望 list"
                )
        except Exception as e:
            redact_failed = True
            disk_messages = None
            _emit("system",
                  f"[压缩] 落盘脱敏失败：{e}，跳过 transcript 写入（不写明文）。")
    # 2.2) 写盘（仅在未失败时）

    if not redact_failed and disk_messages is not None:
        # 只有成功才写
        try:
            with open(transcript_path, "w", encoding="utf-8") as f:
                for msg in disk_messages:
                    f.write(json.dumps(_msg_to_dict(msg), default=str) + "\n")
            _emit("system", f"[transcript saved: {transcript_path}]")
        except Exception as e:
            # 写盘失败不阻断压缩流程，只是没有 transcript 文件
            _emit("system", f"[压缩] transcript 写入失败：{e}，继续压缩。")
            transcript_path = None
    else:
        # 脱敏失败 → 不写盘；后续摘要里也不应引用 transcript 路径
        transcript_path = None   # 标记为"未保存"，避免后续引用一个不存在的路径
    # ---------- 3) 构造摘要请求 ----------
    conversation_text = json.dumps(
        [_msg_to_dict(m) for m in other_msgs], default=str
    )[:80000]
    summary_prompt = f"""Summarize this conversation for continuity. Include:
1) What was accomplished, 2) Current state, 3) Key decisions made.
Be concise but preserve critical details.

{conversation_text}
"""
    # ---------- 4) 调用 LLM 生成摘要 ----------
    _emit("system", "[压缩] 正在请求 LLM 生成摘要...")
    try:
        response = send_fn([{"role": "user", "content": summary_prompt}], tools=[])
        summary = response.choices[0].message.content
        _emit("system", "[压缩] 摘要生成完成。")
    except Exception as e:
        _emit("system", f"[压缩] 失败：{e}，跳过压缩。")
        return messages
    # ---------- 5) 组装新消息列表 ----------
    # transcript 路径可能为 None（脱敏失败/写盘失败），此时给出降级提示
    if transcript_path is not None:
        ref_line = f"[Conversation compressed. Transcript: {transcript_path}]"
    else:
        ref_line = "[Conversation compressed. Transcript: (not saved)]"

    new_messages = system_msgs + [
        {"role": "user",
        "content": f"{ref_line}\n\n{summary}"},
        {"role": "assistant",
        "content": "Understood. I have the context from the summary. Continuing.",
        "reasoning_content": ""},
    ]
    # ---------- 6) 触发钩子 + 返回 ----------
    if hook_trigger:
        hook_trigger("compact_end", new_messages)
    _emit("system", "[压缩] 上下文已替换为摘要，对话继续。")
    return new_messages