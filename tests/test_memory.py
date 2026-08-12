"""Memory 单元测试。"""

import json
import pytest

from fastagent.memory import InMemoryMemory, JSONFileMemory
from fastagent.types import Message, Role


def test_add_and_history_preserves_order():
    memory = InMemoryMemory()
    memory.add(Message(role=Role.USER, content="第一条"))
    memory.add(Message(role=Role.ASSISTANT, content="第二条"))

    history = memory.history()

    assert [m.content for m in history] == ["第一条", "第二条"]


def test_max_messages_truncates_oldest():
    memory = InMemoryMemory(max_messages=2)
    memory.add(Message(role=Role.USER, content="1"))
    memory.add(Message(role=Role.USER, content="2"))
    memory.add(Message(role=Role.USER, content="3"))

    history = memory.history()

    assert [m.content for m in history] == ["2", "3"]


def test_clear_empties_history():
    memory = InMemoryMemory()
    memory.add(Message(role=Role.USER, content="x"))
    memory.clear()

    assert memory.history() == []


def test_history_returns_copy_not_reference():
    memory = InMemoryMemory()
    memory.add(Message(role=Role.USER, content="x"))

    history = memory.history()
    history.append(Message(role=Role.USER, content="y"))

    assert len(memory.history()) == 1


@pytest.mark.parametrize("max_messages", [0, -1, True])
def test_max_messages_must_be_positive(max_messages):
    with pytest.raises(ValueError, match="正整数"):
        InMemoryMemory(max_messages=max_messages)


# ── JSONFileMemory 测试 ────────────────────────────────────────────────────


def test_json_file_memory_persists_between_instances(tmp_path):
    filepath = tmp_path / "memory.jsonl"

    mem1 = JSONFileMemory(filepath)
    mem1.add(Message(role=Role.USER, content="持久化测试"))

    # 新建实例读取同一文件
    mem2 = JSONFileMemory(filepath)
    history = mem2.history()

    assert len(history) == 1
    assert history[0].content == "持久化测试"


def test_json_file_memory_max_messages_truncation(tmp_path):
    filepath = tmp_path / "memory.jsonl"

    memory = JSONFileMemory(filepath, max_messages=2)
    memory.add(Message(role=Role.USER, content="1"))
    memory.add(Message(role=Role.USER, content="2"))
    memory.add(Message(role=Role.USER, content="3"))

    history = memory.history()
    assert [m.content for m in history] == ["2", "3"]

    # 从文件重新加载，验证截断已持久化
    reloaded = JSONFileMemory(filepath)
    assert [m.content for m in reloaded.history()] == ["2", "3"]


def test_json_file_memory_clear(tmp_path):
    filepath = tmp_path / "memory.jsonl"

    memory = JSONFileMemory(filepath)
    memory.add(Message(role=Role.USER, content="x"))
    memory.clear()

    assert memory.history() == []

    # 重新加载确认文件也为空
    reloaded = JSONFileMemory(filepath)
    assert reloaded.history() == []


def test_json_file_memory_creates_parent_directory(tmp_path):
    nested = tmp_path / "sub" / "nested" / "memory.jsonl"

    memory = JSONFileMemory(nested)
    memory.add(Message(role=Role.USER, content="嵌套目录测试"))

    assert nested.exists()
    history = memory.history()
    assert len(history) == 1


def test_json_file_memory_empty_file_returns_empty_history(tmp_path):
    filepath = tmp_path / "nonexistent.jsonl"

    memory = JSONFileMemory(filepath)
    assert memory.history() == []


def test_json_file_memory_preserves_message_metadata(tmp_path):
    filepath = tmp_path / "memory.jsonl"

    memory = JSONFileMemory(filepath)
    memory.add(Message(role=Role.ASSISTANT, content="带角色测试"))

    # 直接用 json 读取验证 JSONL 格式
    with filepath.open("r", encoding="utf-8") as f:
        lines = f.readlines()

    assert len(lines) == 1
    data = json.loads(lines[0])
    assert data["role"] == "assistant"
    assert data["content"] == "带角色测试"
