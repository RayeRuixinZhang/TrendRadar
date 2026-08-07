# coding=utf-8
"""每日通知投递去重。

复用存储后端已有的 period_executions 表。远程模式下，该表位于当天的
news SQLite 数据库中，并由 RemoteStorageBackend 同步到 R2。
"""

from dataclasses import dataclass
from typing import Callable, Protocol


class ExecutionStorage(Protocol):
    def has_period_executed(self, date_str: str, period_key: str, action: str) -> bool: ...

    def record_period_execution(self, date_str: str, period_key: str, action: str) -> bool: ...


@dataclass
class DailyNotificationGuard:
    """以配置时区的自然日为单位记录一次成功通知。"""

    storage: ExecutionStorage
    date_provider: Callable[[], str]
    enabled: bool = True
    key: str = "daily_notification"

    ACTION = "push"

    def already_sent(self) -> bool:
        if not self.enabled:
            return False
        return self.storage.has_period_executed(
            self.date_provider(), self.key, self.ACTION
        )

    def mark_sent(self) -> bool:
        if not self.enabled:
            return True
        return self.storage.record_period_execution(
            self.date_provider(), self.key, self.ACTION
        )
