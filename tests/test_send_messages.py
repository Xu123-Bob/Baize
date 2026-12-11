# tests/test_send_messages.py
"""
send_messages 的副作用契约测试。

背景：send_messages 默认会就地调用 sanitize_history()，
清理悬空 tool_calls / tool 结果。这个副作用需要被锁定：
  - sanitize=True（默认） → messages 被就地修改
  - sanitize=False        → messages 完全不动
"""
import pytest


# ---------- 辅助 ----------

def _dangling_messages():
    """构造一段含悬空 tool_calls 的消息（assistant 无文本 + 无 tool 结果）。"""
    return [
        {"role": "system", "content": "you are a test"},
        {"role": "user", "content": "run something"},
        {
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {
                    "id": "call_dangling",
                    "function": {"name": "run_bash", "arguments": "{}"},
                }
            ],
        },
        # 故意不追加 tool 结果 → 悬空
    ]


# ---------- 测试 ----------

class TestSendMessagesSanitizeSideEffect:

    def test_sanitizes_by_default(self, monkeypatch, fake_response_factory):
        """默认 sanitize=True → messages 被就地修改（悬空 assistant 被丢弃）。"""
        from agent import Baize

        # 打桩底层 API 调用
        monkeypatch.setattr(
            Baize.client.chat.completions,
            "create",
            lambda *a, **kw: fake_response_factory("ok"),
        )

        messages = _dangling_messages()
        original_len = len(messages)

        Baize.send_messages(messages, tools=[])

        # 悬空的 assistant 被清理 → 长度变短
        assert len(messages) < original_len, \
            "sanitize=True 时应清理悬空 tool_calls"

    def test_no_sanitize_keeps_messages_untouched(self, monkeypatch, fake_response_factory):
        """sanitize=False → messages 完全不被改动。"""
        from agent import Baize

        monkeypatch.setattr(
            Baize.client.chat.completions,
            "create",
            lambda *a, **kw: fake_response_factory("ok"),
        )

        messages = _dangling_messages()
        # 深拷贝一份快照（因为 messages 里嵌套了 dict）
        import copy
        snapshot = copy.deepcopy(messages)

        Baize.send_messages(messages, tools=[], sanitize=False)

        # 内容完全一致
        assert messages == snapshot, \
            "sanitize=False 时不应修改 messages"

    def test_returns_response(self, monkeypatch, fake_response_factory):
        """基本功能：返回 fake response，不报错。"""
        from agent import Baize

        monkeypatch.setattr(
            Baize.client.chat.completions,
            "create",
            lambda *a, **kw: fake_response_factory("hello"),
        )

        messages = [{"role": "user", "content": "hi"}]
        resp = Baize.send_messages(messages, tools=[])

        assert resp.choices[0].message.content == "hello"

    def test_valid_pair_not_broken_by_sanitize(self, monkeypatch, fake_response_factory):
        """配对完整的 tool_calls 不应被 sanitize 破坏。"""
        from agent import Baize

        monkeypatch.setattr(
            Baize.client.chat.completions,
            "create",
            lambda *a, **kw: fake_response_factory("ok"),
        )

        messages = [
            {"role": "user", "content": "run"},
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {"id": "c1", "function": {"name": "run_bash", "arguments": "{}"}}
                ],
            },
            {"role": "tool", "tool_call_id": "c1", "content": "output"},
        ]
        original_len = len(messages)

        Baize.send_messages(messages, tools=[])

        assert len(messages) == original_len
        assert messages[1]["tool_calls"][0]["id"] == "c1"