
from datetime import datetime, timedelta
from alarm_clock import Alarm, AlarmState


class AlarmManager:

    def __init__(self, condition):
        self.alarms = {}
        self.next_id = 1
        self.condition = condition

    def add_alarm(self, scheduled_time, label):
        with self.condition:
            alarm = Alarm(
                id=self.next_id,
                scheduled_time=scheduled_time,
                label=label
            )

            self.alarms[self.next_id] = alarm
            self.next_id += 1

            self.condition.notify()
            return alarm

    def list_alarms(self):
        with self.condition:
            return list(self.alarms.values())

    def get_alarm(self, alarm_id):
        with self.condition:
            return self.alarms.get(alarm_id)

    def delete_alarm(self, alarm_id):
        with self.condition:
            if alarm_id not in self.alarms:
                return False

            del self.alarms[alarm_id]
            self.condition.notify()
            return True

    def acknowledge_alarm(self, alarm_id):
        with self.condition:
            alarm = self.alarms.get(alarm_id)

            if alarm is None:
                return False

            if alarm.state != AlarmState.RINGING:
                return False

            alarm.state = AlarmState.ACKNOWLEDGED
            alarm.next_notification = None

            self.condition.notify()
            return True
