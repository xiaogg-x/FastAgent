"""Memory：维护 Agent 的会话上下文。"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from pathlib import Path

from .types import Message


class Memory(ABC):
    """记忆模块基类。"""

    @abstractmethod
    def add(self, message: Message) -> None:
        """写入一条消息。"""

    @abstractmethod
    def history(self) -> list[Message]:
        """读取当前记忆中的全部消息，按时间顺序返回。"""

    def clear(self) -> None:
        """清空记忆。默认不实现，由具体子类决定是否支持。"""
        raise NotImplementedError


class InMemoryMemory(Memory):
    """最简单的记忆实现：进程内列表，支持可选的最大长度截断（滑动窗口）。"""

    def __init__(self, max_messages: int | None = None) -> None:
        if max_messages is not None and (
            isinstance(max_messages, bool)
            or not isinstance(max_messages, int)
            or max_messages <= 0
        ):
            raise ValueError("max_messages 必须是正整数或 None")
        self._messages: list[Message] = []
        self._max_messages = max_messages

    def add(self, message: Message) -> None:
        self._messages.append(message)
        if self._max_messages is not None and len(self._messages) > self._max_messages:
            self._messages = self._messages[-self._max_messages :]

    def history(self) -> list[Message]:
        return list(self._messages)

    def clear(self) -> None:
        self._messages.clear()


class JSONFileMemory(Memory):
    """文件持久化记忆：将消息以 JSONL 格式（每行一个 JSON 对象）写入文件。

    支持可选的 ``max_messages`` 滑动窗口，每次 ``add()`` 自动落盘。
    """

    def __init__(
        self, filepath: str | Path, max_messages: int | None = None
    ) -> None:
        self._filepath = Path(filepath)
        self._max_messages = max_messages
        self._messages: list[Message] = []
        self._load()

    # ── 内部方法 ──────────────────────────────────────────────────────────

    def _load(self) -> None:
        """从 JSONL 文件加载已有消息（若存在）。"""
        if self._filepath.exists():
            with self._filepath.open("r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        data = json.loads(line)
                        self._messages.append(Message(**data))
        self._apply_truncation()

    def _save(self) -> None:
        """将全部消息写回 JSONL 文件。"""
        self._filepath.parent.mkdir(parents=True, exist_ok=True)
        with self._filepath.open("w", encoding="utf-8") as f:
            for msg in self._messages:
                json_str = json.dumps(msg.model_dump(), ensure_ascii=False)
                f.write(json_str + "\n")

    def _apply_truncation(self) -> None:
        """按 max_messages 截断最早的消息。"""
        if (
            self._max_messages is not None
            and len(self._messages) > self._max_messages
        ):
            self._messages = self._messages[-self._max_messages :]

    # ── Memory 接口 ───────────────────────────────────────────────────────

    def add(self, message: Message) -> None:
        self._messages.append(message)
        self._apply_truncation()
        self._save()

    def history(self) -> list[Message]:
        return list(self._messages)

    def clear(self) -> None:
        self._messages.clear()
        self._save()
