
from dataclasses import dataclass
from datetime import datetime
from enum import Enum, auto


class AlarmState(Enum):
    SCHEDULED = auto()
    RINGING = auto()
    ACKNOWLEDGED = auto()


@dataclass
class Alarm:
    id: int
    scheduled_time: datetime
    label: str
    state: AlarmState = AlarmState.SCHEDULED
    next_notification: datetime = None
