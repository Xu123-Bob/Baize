# tests/conftest.py
"""
pytest 全局配置。

⚠️ 关键时序约束：
    本文件的**模块级代码**在 pytest 收集任何 test_*.py **之前**执行。
    因此"打桩 build_client_and_model"必须写在模块级别——
    不能写成 fixture（fixture 要等收集结束、测试执行时才激活）。

为什么必须打桩：
    tests/test_skill_loader.py 在文件顶部就有
        from agent.Baize import SkillLoader
    这会触发 agent/Baize.py 顶层执行：
        client, DEFAULT_MODEL, ACTIVE_PROVIDER = build_client_and_model()
    而 build_client_and_model 在用户没配 API key 时会 sys.exit(0)，
    导致 pytest 收集阶段 INTERNALERROR。
"""
from unittest.mock import MagicMock

import sys

def main():
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass

# ============ 1. 模块级副作用隔离（必须在收集前完成）============

import agent.config as _config_mod

_fake_client = MagicMock(name="FakeOpenAIClient")
_fake_client.chat.completions.create = MagicMock(
    name="fake_create",
    side_effect=AssertionError(
        "测试不应真实调用 LLM API。"
        "请在测试中用 monkeypatch 替换 Baize.client.chat.completions.create。"
    ),
)


def _fake_build_client_and_model():
    """替身：不读 ~/.baize、不 sys.exit、不建真实 OpenAI client。"""
    return _fake_client, "fake-model", "fake-provider"


# 直接替换（注意：这是模块级别赋值，不是 fixture）
_config_mod.build_client_and_model = _fake_build_client_and_model


# ============ 2. 供测试使用的 fixture 和辅助函数 ============

import pytest


@pytest.fixture
def fake_client():
    """暴露 fake OpenAI client 给测试，便于 monkeypatch 其方法。"""
    return _fake_client


@pytest.fixture
def fake_response_factory():
    """构造形如 OpenAI ChatCompletion 的假响应对象。"""
    return _make_fake_response


def _make_fake_response(content: str = "", tool_calls=None):
    msg = MagicMock()
    msg.content = content
    msg.reasoning_content = None
    msg.tool_calls = tool_calls
    msg.model_dump.return_value = {
        "role": "assistant",
        "content": content,
        "tool_calls": tool_calls,
    }
    choice = MagicMock()
    choice.message = msg
    resp = MagicMock()
    resp.choices = [choice]
    resp.usage.total_tokens = 1
    return resp