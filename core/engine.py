from enum import Enum
from dataclasses import dataclass
from typing import List, Optional, Callable


class TimerState(Enum):
    IDLE = "IDLE"
    WAITING_FOR_NEXT_TASK = "WAITING_FOR_NEXT_TASK"  # Ready to start a new task
    POMODORO_WORK = "POMODORO_WORK"  # Actively timing a work cycle
    WAITING_FOR_SHORT_BREAK = "WAITING_FOR_SHORT_BREAK"  # Prompts user to start break
    POMODORO_BREAK = "POMODORO_BREAK"  # Actively timing a short break
    WAITING_FOR_NEXT_CYCLE = "WAITING_FOR_NEXT_CYCLE"  # Prompts user to start next work cycle
    TASK_COMPLETE = "TASK_COMPLETE"  # Task time is up, ready for long break
    TASK_BREAK = "TASK_BREAK"  # Timing the major task break
    POMODORO_PAUSED = "POMODORO_PAUSED" # Timer is manually paused


@dataclass
class TaskItem:
    name: str # e.g. "cybersecurity" or "break between tasks"
    total_duration_sec: int
    remaining_duration_sec: int
    is_break: bool = False # If true, it's a scheduled break block, not work

from core.history import log_event

class PomodoroEngine:
    def __init__(self, work_cycle_sec: int = 25 * 60, short_break_sec: int = 5 * 60):
        self.work_cycle_sec = work_cycle_sec
        self.short_break_sec = short_break_sec

        self.plan: List[TaskItem] = []
        self.current_task_index: int = -1

        self.state: TimerState = TimerState.IDLE
        self.current_timer_sec: int = 0
        self.session_seconds_worked = 0

        # Callbacks for UI updates
        self.on_state_change: Optional[Callable[[TimerState], None]] = None
        self.on_tick: Optional[Callable[[], None]] = None

    def load_plan(self, plan: List[TaskItem]):
        self.plan = plan
        if self.plan:
            self.current_task_index = 0
            self._set_state(TimerState.WAITING_FOR_NEXT_TASK)
        else:
            self.current_task_index = -1
            self._set_state(TimerState.IDLE)

    def current_task(self) -> Optional[TaskItem]:
        if 0 <= self.current_task_index < len(self.plan):
            return self.plan[self.current_task_index]
        return None

    def _set_state(self, new_state: TimerState):
        task = self.current_task()
        task_name = task.name if task else "Unknown"

        # Logging logic
        if self.state == TimerState.POMODORO_WORK and new_state in [TimerState.WAITING_FOR_SHORT_BREAK, TimerState.TASK_COMPLETE]:
            log_event(task_name, "Finish Work", f"Worked {self.session_seconds_worked}s")
            self.session_seconds_worked = 0
        elif self.state == TimerState.POMODORO_BREAK and new_state in [TimerState.WAITING_FOR_NEXT_CYCLE]:
            log_event(task_name, "Finish Short Break")

        if new_state == TimerState.POMODORO_WORK and self.state not in [TimerState.POMODORO_PAUSED]:
            log_event(task_name, "Start Work")

        if new_state == TimerState.POMODORO_BREAK and self.state not in [TimerState.POMODORO_PAUSED]:
            log_event(task_name, "Start Short Break")

        if new_state == TimerState.TASK_BREAK and self.state not in [TimerState.POMODORO_PAUSED]:
            log_event(task_name, "Start Major Break")

        if self.state == TimerState.TASK_BREAK and new_state in [TimerState.WAITING_FOR_NEXT_TASK]:
             log_event(task_name, "Finish Major Break")

        self.state = new_state
        if self.on_state_change:
            self.on_state_change(new_state)

    def pause_timer(self):
        """Pauses the timer if it's currently running."""
        if self.state in [TimerState.POMODORO_WORK, TimerState.POMODORO_BREAK, TimerState.TASK_BREAK]:
            task = self.current_task()
            if task:
                log_event(task.name, "Pause")
            self.previous_running_state = self.state
            self._set_state(TimerState.POMODORO_PAUSED)

    def skip_current_step(self):
        """Skip the current task entirely and advance to next item in the plan."""
        task = self.current_task()
        if task:
            log_event(task.name, "Finish Early")

        if self.state in [TimerState.POMODORO_WORK, TimerState.POMODORO_PAUSED]:
            # Zero out the full task so it is considered complete
            task = self.current_task()
            if task:
                task.remaining_duration_sec = 0
            self.current_timer_sec = 0
            # Go directly to TASK_COMPLETE, which waits for user to start the task break
            self._set_state(TimerState.TASK_COMPLETE)
        elif self.state in [TimerState.WAITING_FOR_SHORT_BREAK, TimerState.POMODORO_BREAK]:
            self.current_timer_sec = 0
            self._set_state(TimerState.WAITING_FOR_NEXT_CYCLE)
        elif self.state in [TimerState.TASK_BREAK, TimerState.WAITING_FOR_NEXT_TASK]:
            self.current_timer_sec = 0
            self._set_state(TimerState.TASK_COMPLETE)

    def resume_timer(self):
        """Resumes the timer if it was paused."""
        if self.state == TimerState.POMODORO_PAUSED and hasattr(self, 'previous_running_state'):
            task = self.current_task()
            if task:
                log_event(task.name, "Resume")
            self._set_state(self.previous_running_state)

    def action_button_pressed(self):
        """Called when the user clicks the main action button (Start, Start Break, etc)"""
        if self.state == TimerState.WAITING_FOR_NEXT_TASK:
            task = self.current_task()
            if not task:
                return
            if task.is_break:
                # It's a major break
                self.current_timer_sec = task.remaining_duration_sec
                self._set_state(TimerState.TASK_BREAK)
            else:
                # It's a work task, start a pomodoro cycle
                self.current_timer_sec = min(self.work_cycle_sec, task.remaining_duration_sec)
                self._set_state(TimerState.POMODORO_WORK)

        elif self.state == TimerState.WAITING_FOR_SHORT_BREAK:
            self.current_timer_sec = self.short_break_sec
            self._set_state(TimerState.POMODORO_BREAK)

        elif self.state == TimerState.WAITING_FOR_NEXT_CYCLE:
            task = self.current_task()
            if task and task.remaining_duration_sec > 0:
                self.current_timer_sec = min(self.work_cycle_sec, task.remaining_duration_sec)
                self._set_state(TimerState.POMODORO_WORK)
            else:
                # Fallback, shouldn't really hit this if logic is sound
                self._set_state(TimerState.TASK_COMPLETE)

    def tick(self):
        """Called every second by the UI timer"""
        if self.state in [TimerState.POMODORO_WORK, TimerState.POMODORO_BREAK, TimerState.TASK_BREAK]:
            if self.current_timer_sec > 0:
                self.current_timer_sec -= 1

                # If working, we also decrement the task's total remaining time
                if self.state == TimerState.POMODORO_WORK:
                    self.session_seconds_worked += 1
                    task = self.current_task()
                    if task and task.remaining_duration_sec > 0:
                        task.remaining_duration_sec -= 1

            if self.current_timer_sec == 0:
                self._handle_timer_complete()

        if self.on_tick:
            self.on_tick()

    def _handle_timer_complete(self):
        if self.state == TimerState.POMODORO_WORK:
            task = self.current_task()
            if task and task.remaining_duration_sec <= 0:
                self._set_state(TimerState.TASK_COMPLETE)
            else:
                self._set_state(TimerState.WAITING_FOR_SHORT_BREAK)

        elif self.state == TimerState.POMODORO_BREAK:
            self._set_state(TimerState.WAITING_FOR_NEXT_CYCLE)

        elif self.state == TimerState.TASK_BREAK:
            self._advance_to_next_task()

    def acknowledge_task_complete(self):
        """User clicked 'Next' after finishing a task, moving to the next item in plan"""
        if self.state == TimerState.TASK_COMPLETE:
            self._advance_to_next_task()

    def switch_to_task(self, index: int):
        """Pause current work and switch to a different task in the plan."""
        if index < 0 or index >= len(self.plan):
            return
        if index == self.current_task_index and self.state != TimerState.TASK_COMPLETE:
            return

        # Log what we're leaving
        task = self.current_task()
        if task and self.state in [TimerState.POMODORO_WORK, TimerState.POMODORO_PAUSED,
                                   TimerState.POMODORO_BREAK, TimerState.TASK_BREAK,
                                   TimerState.WAITING_FOR_SHORT_BREAK,
                                   TimerState.WAITING_FOR_NEXT_CYCLE]:
            if self.state == TimerState.POMODORO_WORK and self.session_seconds_worked > 0:
                log_event(task.name, "Finish Work", f"Worked {self.session_seconds_worked}s (switched)")
            log_event(task.name, "Switch Away", f"{task.remaining_duration_sec}s remaining")
            self.session_seconds_worked = 0

        self.current_timer_sec = 0
        self.current_task_index = index

        new_task = self.current_task()
        if new_task:
            log_event(new_task.name, "Switch To", f"{new_task.remaining_duration_sec}s remaining")

        # Bypass _set_state logging by setting state directly, then notify
        self.state = TimerState.WAITING_FOR_NEXT_TASK
        if self.on_state_change:
            self.on_state_change(TimerState.WAITING_FOR_NEXT_TASK)

    def append_tasks(self, tasks: List[TaskItem]):
        """Add tasks to the end of the current plan without resetting."""
        self.plan.extend(tasks)
        # If idle with no plan, start pointing at the first new task
        if self.state == TimerState.IDLE and self.plan:
            self.current_task_index = len(self.plan) - len(tasks)
            self._set_state(TimerState.WAITING_FOR_NEXT_TASK)

    def _advance_to_next_task(self):
        self.current_task_index += 1
        if self.current_task_index < len(self.plan):
            self._set_state(TimerState.WAITING_FOR_NEXT_TASK)
        else:
            self._set_state(TimerState.IDLE) # All tasks done!
