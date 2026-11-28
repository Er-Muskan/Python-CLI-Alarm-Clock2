
import threading
from datetime import datetime, timedelta

from alarm_manager import AlarmManager
from scheduler import Scheduler


def parse_alarm_time(time_string):

    try:
        parsed_time = datetime.strptime(time_string, "%H:%M")

        if parsed_time.strftime("%H:%M") != time_string:
            raise ValueError

        now = datetime.now()

        scheduled_time = now.replace(
            hour=parsed_time.hour,
            minute=parsed_time.minute,
            second=0,
            microsecond=0
        )

        if scheduled_time <= now:
            scheduled_time += timedelta(days=1)

        return scheduled_time

    except ValueError:
        raise ValueError("Invalid time. Use HH:MM (24-hour format).")


def main():

    condition = threading.Condition()

    manager = AlarmManager(condition)
    scheduler = Scheduler(manager, condition)

    scheduler_thread = threading.Thread(
        target=scheduler.run,
        name="AlarmScheduler",
        daemon=True
    )

    scheduler_thread.start()

    print("\n===== PYTHON ALARM CLOCK =====")
    print("ADD <HH:MM> <label>")
    print("LIST")
    print("DELETE <id>")
    print("ACK <id>")
    print("EXIT")

    try:

        while True:

            command = input("\nEnter command: ").strip()

            if not command:
                continue

            parts = command.split(maxsplit=2)
            action = parts[0].upper()

            if action == "ADD":

                if len(parts) < 3:
                    print("Usage: ADD HH:MM label")
                    continue

                try:
                    scheduled_time = parse_alarm_time(parts[1])

                    alarm = manager.add_alarm(
                        scheduled_time,
                        parts[2]
                    )

                    print(
                        f"Alarm {alarm.id} added for "
                        f"{alarm.scheduled_time}"
                    )

                except ValueError as error:
                    print(error)

            elif action == "LIST":

                alarms = manager.list_alarms()

                if not alarms:
                    print("No alarms found.")
                    continue

                for alarm in alarms:
                    print(
                        f"ID: {alarm.id} | "
                        f"Time: {alarm.scheduled_time} | "
                        f"Label: {alarm.label} | "
                        f"State: {alarm.state.name}"
                    )

            elif action == "DELETE":

                if len(parts) != 2 or not parts[1].isdigit():
                    print("Usage: DELETE <id>")
                    continue

                if manager.delete_alarm(int(parts[1])):
                    print("Alarm deleted.")
                else:
                    print("Alarm not found.")

            elif action == "ACK":

                if len(parts) != 2 or not parts[1].isdigit():
                    print("Usage: ACK <id>")
                    continue

                if manager.acknowledge_alarm(int(parts[1])):
                    print("Alarm acknowledged.")
                else:
                    print("Alarm not found or not ringing.")

            elif action == "EXIT":
                print("Shutting down...")
                break

            else:
                print("Unknown command.")

    except (KeyboardInterrupt, EOFError):
        print("\nShutting down...")

    finally:
        scheduler.stop()
        scheduler_thread.join(timeout=5)

        if scheduler_thread.is_alive():
            print("Warning: scheduler thread did not terminate.")
        else:
            print("Scheduler stopped successfully.")


if __name__ == "__main__":
    main()
