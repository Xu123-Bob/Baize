# tests/test_skill_loader.py
import pytest
from pathlib import Path
from agent.Baize import SkillLoader   # 按你的实际导入路径调整


def _write_skill(root: Path, name: str, desc: str):
    d = root / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: {desc}\n---\nbody for {name}\n",
        encoding="utf-8",
    )


def test_builtin_priority(tmp_path):
    """用户技能不能覆盖内置同名技能。"""
    builtin_dir = tmp_path / "builtin"
    _write_skill(builtin_dir, "foo", "builtin desc")

    loader = SkillLoader(builtin_dir)

    user_dir = tmp_path / "user"
    _write_skill(user_dir, "foo", "user desc")   # 同名
    _write_skill(user_dir, "bar", "user bar")

    loader.load_user(user_dir)

    assert loader.skills["foo"]["source"] == "builtin"
    assert loader.skills["foo"]["meta"]["description"] == "builtin desc"
    assert loader.skills["bar"]["source"] == "user"


def test_reload_updates_same_name(tmp_path):
    """reload 时，同名用户技能应该被更新（这是旧代码的 bug）。"""
    builtin_dir = tmp_path / "builtin"
    builtin_dir.mkdir()
    loader = SkillLoader(builtin_dir)

    user_dir = tmp_path / "user"
    _write_skill(user_dir, "foo", "v1")
    loader.load_user(user_dir)
    assert loader.skills["foo"]["meta"]["description"] == "v1"

    # 用户更新技能
    _write_skill(user_dir, "foo", "v2")
    loader.load_user(user_dir)
    assert loader.skills["foo"]["meta"]["description"] == "v2"


def test_scan_failure_keeps_old_state(tmp_path, monkeypatch):
    """扫描中途抛异常时，旧的用户技能不应被清空。"""
    builtin_dir = tmp_path / "builtin"
    builtin_dir.mkdir()
    loader = SkillLoader(builtin_dir)

    user_dir = tmp_path / "user"
    _write_skill(user_dir, "foo", "v1")
    loader.load_user(user_dir)
    assert "foo" in loader.skills

    # 模拟扫描阶段抛异常
    original_rglob = Path.rglob
    def boom(self, pattern):
        if "user" in str(self):
            raise OSError("simulated disk error")
        return original_rglob(self, pattern)
    monkeypatch.setattr(Path, "rglob", boom)

    with pytest.raises(OSError):
        loader.load_user(user_dir)

    # 旧技能仍在（因为提交阶段从未执行）
    assert "foo" in loader.skills
    assert loader.skills["foo"]["meta"]["description"] == "v1"


def test_remove_when_dir_missing(tmp_path):
    """user_dir 不存在时，旧用户技能应被清空。"""
    builtin_dir = tmp_path / "builtin"
    _write_skill(builtin_dir, "builtin_skill", "builtin")
    loader = SkillLoader(builtin_dir)

    user_dir = tmp_path / "user"
    _write_skill(user_dir, "foo", "v1")
    loader.load_user(user_dir)
    assert "foo" in loader.skills

    # user_dir 被删掉
    import shutil
    shutil.rmtree(user_dir)
    loader.load_user(user_dir)

    assert "foo" not in loader.skills
    assert "builtin_skill" in loader.skills   # 内置不受影响