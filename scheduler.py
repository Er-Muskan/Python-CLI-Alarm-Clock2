
import threading
from datetime import datetime, timedelta
from alarm_clock import AlarmState


class Scheduler:

    def __init__(self, alarm_manager, condition):
        self.alarm_manager = alarm_manager
        self.condition = condition
        self.running = False

    def get_next_alarm(self):
        alarms = self.alarm_manager.alarms.values()

        next_events = []

        for alarm in alarms:

            if alarm.state == AlarmState.SCHEDULED:
                next_events.append(alarm.scheduled_time)

            elif alarm.state == AlarmState.RINGING:
                next_events.append(alarm.next_notification)

        if not next_events:
            return None

        return min(next_events)

    def process_due_alarms(self, current_time):
        messages = []

        for alarm in self.alarm_manager.alarms.values():

            if (
                    alarm.state == AlarmState.SCHEDULED
                    and alarm.scheduled_time <= current_time
            ):
                alarm.state = AlarmState.RINGING
                alarm.next_notification = (
                        current_time + timedelta(seconds=30)
                )

                messages.append(
                    f"ALARM {alarm.id}: {alarm.label}"
                )

            elif (
                    alarm.state == AlarmState.RINGING
                    and alarm.next_notification <= current_time
            ):
                alarm.next_notification = (
                        current_time + timedelta(seconds=30)
                )

                messages.append(
                    f"ALARM {alarm.id}: {alarm.label}"
                )

        return messages

    def run(self):

        with self.condition:
            self.running = True

        while True:

            messages = []

            with self.condition:

                if not self.running:
                    break

                next_event = self.get_next_alarm()

                if next_event is None:
                    self.condition.wait()
                    continue

                current_time = datetime.now()
                timeout = (next_event - current_time).total_seconds()

                if timeout > 0:
                    self.condition.wait(timeout=timeout)
                    continue

                messages = self.process_due_alarms(
                    datetime.now()
                )

            for message in messages:
                print(f"\n🔔 {message}")
                print("Use ACK <id> to stop this alarm.")

    def stop(self):

        with self.condition:
            self.running = False
            self.condition.notify_all()
