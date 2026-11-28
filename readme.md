# Python CLI Alarm Clock

A command-line Alarm Clock application built using Python's standard library. The application supports multiple alarms, concurrent scheduling, repeated notifications, and alarm acknowledgement.

## 1. Features

- Add alarms using 24-hour `HH:MM` format.
- Automatically schedule past-time alarms for the next day.
- List all existing alarms.
- Delete alarms using unique IDs.
- Acknowledge ringing alarms.
- Trigger multiple alarms independently.
- Repeat notifications every 30 seconds until acknowledged.
- Handle invalid commands and alarm IDs.
- Gracefully shut down the background scheduler.

## 2. Technology Stack

- **Language:** Python 3
- **Interface:** Command Line Interface (CLI)
- **Concurrency:** Python `threading`
- **Synchronization:** `threading.Condition`
- **Data Storage:** In-memory dictionary
- **Data Modeling:** Dataclasses and Enums
- **Testing:** unittest

No external dependencies or database are required.

## 3. Project Structure

```text
AlarmClock/
│
├── alarm_clock.py
├── alarm_manager.py
├── scheduler.py
├── main.py
├── test_alarm_clock.py
└── README.md
```

### Component Responsibilities

**alarm_clock.py**
- Defines the Alarm dataclass.
- Defines AlarmState enum: SCHEDULED, RINGING, ACKNOWLEDGED.

**alarm_manager.py**
- Manages alarms using an in-memory dictionary.
- Generates monotonically increasing unique IDs.
- Supports adding, listing, retrieving, deleting, and acknowledging alarms.
- Protects shared state using a threading.Condition.

**scheduler.py**
- Runs independently in a background thread.
- Finds the earliest upcoming alarm event.
- Handles scheduled alarms and repeat notifications.
- Uses Condition.wait() instead of continuous polling.
- Recalculates the next event when notified of changes.
- Supports graceful shutdown.

**main.py**
- Initializes the shared Condition.
- Creates and starts the scheduler thread.
- Processes user commands.
- Handles input validation and application shutdown.

**test_alarm_clock.py**
- Contains unit tests for core alarm functionality and validation scenarios.

## 4. Architecture and Engineering Decisions

### Dictionary-based storage

Alarms are stored as:

```python
self.alarms = {}
```

The alarm ID is used as the dictionary key, providing average O(1) lookup, insertion, and deletion.

A monotonically increasing counter ensures that deleted IDs are never reused during the application lifecycle.

### Dataclass and Enum

The Alarm dataclass provides a structured representation of alarm data.

AlarmState uses an Enum to restrict alarms to clearly defined lifecycle states:

- SCHEDULED
- RINGING
- ACKNOWLEDGED

### Background scheduler

The main thread handles CLI commands, while a separate background thread manages alarm scheduling.

This allows users to interact with the application while alarms are being monitored.

### Condition-based synchronization

A shared `threading.Condition` is injected into both AlarmManager and Scheduler.

The scheduler considers two types of upcoming events:

1. The next scheduled alarm.
2. The next notification time of an already ringing alarm.

It waits until the earliest event using `condition.wait(timeout=...)`.

When an alarm is added, deleted, or acknowledged, the manager notifies the scheduler so it can recalculate its next wake-up time.

This avoids unnecessary CPU usage caused by busy waiting.

### Graceful shutdown

When the user exits, the scheduler's running flag is updated and the condition is notified. The main thread then joins the scheduler thread.

## 5. How to Run

### Prerequisites

Python 3 installed.

### Start the application

```bash
python3 main.py
```

## 6. CLI Commands

| Command | Description |
|---|---|
| `ADD HH:MM label` | Add a new alarm |
| `LIST` | Display all alarms |
| `DELETE id` | Delete an alarm |
| `ACK id` | Acknowledge a ringing alarm |
| `EXIT` | Exit the application |

### Example

```text
===== PYTHON ALARM CLOCK =====

Enter command: ADD 18:30 Meeting
Alarm 1 added for 2026-11-28 18:30:00

Enter command: LIST

ID: 1 | Time: 2026-11-28 18:30:00 | Label: Meeting | State: SCHEDULED

Enter command: DELETE 1
Alarm deleted.
```

When an alarm rings, notifications repeat every 30 seconds until acknowledged.

## 7. Running Tests

Execute the unit tests using:

```bash
python3 -m unittest -v
```

Alternatively, if pytest is installed:

```bash
pytest -v
```

### Current Test Results

**9 tests passed successfully.**

The test suite covers:

- Alarm creation.
- Unique ID generation.
- Alarm deletion.
- Invalid time format handling.
- Invalid time values.
- Triggering an alarm.
- Triggering multiple alarms.
- Acknowledging a ringing alarm.
- Rejecting acknowledgement of a non-ringing alarm.

## 8. Limitations and Future Improvements

The current implementation intentionally prioritizes simplicity and the core requirements.

Potential improvements include:

- Persistent alarm storage.
- Timezone-aware scheduling.
- Audio notifications.
- More comprehensive concurrency and scheduler lifecycle tests.
- Deterministic clock injection for time-dependent testing.
- Handling application restarts and recovery of scheduled alarms.

## 9. Design Philosophy

The objective was to build a simple, maintainable application while demonstrating sound engineering decisions.

The implementation emphasizes:

- Separation of responsibilities.
- Thread-safe shared state.
- Efficient event-driven scheduling.
- Clear alarm lifecycle management.
- Input validation.
- Testability.
- Graceful resource management.

The solution uses Python's standard library and avoids unnecessary abstractions or external dependencies.