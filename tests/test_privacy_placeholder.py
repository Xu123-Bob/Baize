import re
import pytest
from agent.core.privacy import (
    PrivacySanitizer, MODE_STANDARD,
    _PLACEHOLDER_RE, PLACEHOLDER_OPEN, PLACEHOLDER_CLOSE,
)

def test_placeholder_is_unpredictable():
    """两个不同的手机号，占位符 token 必须不同。"""
    s = PrivacySanitizer(mode=MODE_STANDARD)
    out = s.sanitize_text("13812345678 和 13900001111")
    tokens = re.findall(r'«PZ_PHONE_([0-9a-f]{16})»', out)
    assert len(tokens) == 2
    assert tokens[0] != tokens[1]

def test_old_format_not_restored():
    """[[PHONE_1]] 不再被识别，不还原。"""
    s = PrivacySanitizer(mode=MODE_STANDARD)
    s.sanitize_text("13812345678")
    out = s.restore_text("[[PHONE_1]]")
    assert out == "[[PHONE_1]]"

def test_forged_new_format_not_restored():
    """伪造的新格式若不在映射中，原样返回。"""
    s = PrivacySanitizer(mode=MODE_STANDARD)
    fake = f"{PLACEHOLDER_OPEN}PHONE_0000000000000000{PLACEHOLDER_CLOSE}"
    assert s.restore_text(fake) == fake

def test_replay_after_rotation_fails():
    """new_session 后，旧占位符不再被还原。"""
    s = PrivacySanitizer(mode=MODE_STANDARD)
    sanitized = s.sanitize_text("13812345678")
    ph = re.search(r'«PZ_PHONE_[0-9a-f]{16}»', sanitized).group(0)
    assert s.restore_text(ph) == "13812345678"

    s.new_session()
    assert s.restore_text(ph) == ph   # 不还原

def test_neutralize_breaks_shape():
    """中和后，正则不再匹配。"""
    s = PrivacySanitizer(mode=MODE_STANDARD)
    text = s._neutralize_placeholders("「«PZ_PHONE_a3f8b2c1d4e5f6a7»」")
    assert not _PLACEHOLDER_RE.search(text)

def test_idempotent_sanitize():
    """对同一文本重复脱敏不产生重复占位符。"""
    s = PrivacySanitizer(mode=MODE_STANDARD)
    out1 = s.sanitize_text("13812345678")
    out2 = s.sanitize_text(out1)   # 再脱敏一次
    assert out1 == out2

def test_roundtrip_same_as_original():
    """原文 → 脱敏 → 还原 == 原文。"""
    s = PrivacySanitizer(mode=MODE_STANDARD)
    src = "手机 13812345678，邮箱 a@b.com"
    assert s.restore_text(s.sanitize_text(src)) == src