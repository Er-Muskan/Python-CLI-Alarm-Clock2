
import unittest
import threading

from datetime import datetime, timedelta

from alarm_clock import AlarmState
from alarm_manager import AlarmManager
from scheduler import Scheduler
from main import parse_alarm_time


class AlarmClockTests(unittest.TestCase):

    def setUp(self):
        self.condition = threading.Condition()
        self.manager = AlarmManager(self.condition)
        self.scheduler = Scheduler(
            self.manager,
            self.condition
        )

    def test_add_alarm(self):
        alarm = self.manager.add_alarm(
            datetime.now() + timedelta(minutes=5),
            "Test alarm"
        )

        self.assertEqual(alarm.id, 1)
        self.assertEqual(alarm.state, AlarmState.SCHEDULED)

    def test_unique_ids(self):
        first = self.manager.add_alarm(
            datetime.now(), "First"
        )

        self.manager.delete_alarm(first.id)

        second = self.manager.add_alarm(
            datetime.now(), "Second"
        )

        self.assertEqual(second.id, 2)

    def test_delete_alarm(self):
        alarm = self.manager.add_alarm(
            datetime.now(), "Test"
        )

        self.assertTrue(self.manager.delete_alarm(alarm.id))
        self.assertFalse(self.manager.delete_alarm(alarm.id))

    def test_invalid_time(self):
        with self.assertRaises(ValueError):
            parse_alarm_time("25:90")

    def test_invalid_format(self):
        with self.assertRaises(ValueError):
            parse_alarm_time("9:30")

    def test_trigger_alarm(self):
        alarm = self.manager.add_alarm(
            datetime.now() - timedelta(seconds=1),
            "Wake up"
        )

        with self.condition:
            messages = self.scheduler.process_due_alarms(
                datetime.now()
            )

        self.assertEqual(alarm.state, AlarmState.RINGING)
        self.assertEqual(len(messages), 1)

    def test_acknowledge_alarm(self):
        alarm = self.manager.add_alarm(
            datetime.now() - timedelta(seconds=1),
            "Wake up"
        )

        with self.condition:
            self.scheduler.process_due_alarms(datetime.now())

        self.assertTrue(
            self.manager.acknowledge_alarm(alarm.id)
        )

        self.assertEqual(
            alarm.state,
            AlarmState.ACKNOWLEDGED
        )

    def test_acknowledge_non_ringing_alarm(self):
        alarm = self.manager.add_alarm(
            datetime.now() + timedelta(minutes=5),
            "Future alarm"
        )

        self.assertFalse(
            self.manager.acknowledge_alarm(alarm.id)
        )

    def test_multiple_due_alarms(self):
        now = datetime.now()

        self.manager.add_alarm(now, "First")
        self.manager.add_alarm(now, "Second")

        with self.condition:
            messages = self.scheduler.process_due_alarms(now)

        self.assertEqual(len(messages), 2)


if __name__ == "__main__":
    unittest.main()
