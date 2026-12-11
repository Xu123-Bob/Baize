import pytest
from agent.core.privacy import PrivacySanitizer, MODE_STANDARD, MODE_STRICT


@pytest.fixture
def s_std():
    return PrivacySanitizer(mode=MODE_STANDARD)

@pytest.fixture
def s_strict():
    return PrivacySanitizer(mode=MODE_STRICT)


# ---------- phone_intl ----------
def test_phone_intl_matches(s_std):
    out = s_std.sanitize_text("国际号 +8613812345678")
    assert "«PZ_PHONE_" in out
    assert "8613812345678" not in out

def test_phone_intl_does_not_match_plain_digits(s_std):
    """普通数字串不应被误判为国际电话。"""
    out = s_std.sanitize_text("订单号 1234567890")
    assert "«PZ_PHONE_" not in out

def test_phone_intl_does_not_match_date(s_std):
    """日期不应被误判。"""
    out = s_std.sanitize_text("日期 +2024-01-01")
    assert "«PZ_PHONE_" not in out


# ---------- landline_cn ----------
def test_landline_cn(s_std):
    out = s_std.sanitize_text("公司电话 010-12345678")
    assert "«PZ_TEL_" in out
    assert "010-12345678" not in out


# ---------- passport_cn ----------
def test_passport_cn(s_std):
    out = s_std.sanitize_text("护照号 E12345678")
    assert "«PZ_PASSPORT_" in out


# ---------- bank_card_sep ----------
def test_bank_card_sep_with_luhn(s_std):
    # 有效 Luhn 卡号（4111 1111 1111 1111）
    out = s_std.sanitize_text("卡号 4111 1111 1111 1111")
    assert "«PZ_BANKCARD_" in out

def test_bank_card_sep_rejects_invalid_luhn(s_std):
    # 通过 Luhn 校验失败的卡号
    out = s_std.sanitize_text("编号 1234 5678 9012 3456")
    assert "«PZ_BANKCARD_" not in out


# ---------- mac ----------
def test_mac(s_std):
    out = s_std.sanitize_text("设备 MAC 00:1A:2B:3C:4D:5E")
    assert "«PZ_MAC_" in out


# ---------- strict only: id_hk_mo_tw ----------
def test_id_hk_mo_tw_only_in_strict(s_std, s_strict):
    text = "证件 A1234567"
    # standard 模式不应匹配
    out_std = s_std.sanitize_text(text)
    assert "«PZ_IDCARD_" not in out_std
    # strict 模式应匹配
    out_strict = s_strict.sanitize_text(text)
    assert "«PZ_IDCARD_" in out_strict


# ---------- strict only: address_cn ----------
def test_address_cn_only_in_strict(s_std, s_strict):
    text = "广东省深圳市南山区科技路1号"
    # standard 模式不应匹配
    out_std = s_std.sanitize_text(text)
    assert "«PZ_ADDRESS_" not in out_std
    # strict 模式应匹配
    out_strict = s_strict.sanitize_text(text)
    assert "«PZ_ADDRESS_" in out_strict

