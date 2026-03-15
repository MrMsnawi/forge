import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSystemTrayIcon, QStyle, QMenu,
    QStackedWidget, QTreeWidget, QTreeWidgetItem, QListWidget, QSplitter
)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QFont, QAction, QColor

from core.engine import PomodoroEngine, TimerState
from core.history import load_history
from ui.styles import STYLESHEET
from ui.widgets import PlanBuilderPanel, format_time
from ui.popup import TaskPopup

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "sounds")


class ScrollableTaskList(QListWidget):
    """QListWidget that scrolls horizontally via mouse wheel and click-drag."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._drag_active = False
        self._drag_start_x = 0
        self._scroll_start = 0

    def wheelEvent(self, event):
        step = event.angleDelta().y() // 4
        self.horizontalScrollBar().setValue(
            self.horizontalScrollBar().value() - step
        )
        event.accept()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton:
            self._drag_active = True
            self._drag_start_x = event.position().x()
            self._scroll_start = self.horizontalScrollBar().value()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_active:
            delta = int(self._drag_start_x - event.position().x())
            self.horizontalScrollBar().setValue(self._scroll_start + delta)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton and self._drag_active:
            self._drag_active = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
        else:
            super().mouseReleaseEvent(event)


class PomodoroApp(QMainWindow):
    def __init__(self):
        super().__init__()
        pygame.mixer.init()
        try:
            self.snd_work_done = pygame.mixer.Sound(os.path.join(ASSETS_DIR, "work_done.wav"))
            self.snd_break_done = pygame.mixer.Sound(os.path.join(ASSETS_DIR, "break_done.wav"))
            self.snd_start = pygame.mixer.Sound(os.path.join(ASSETS_DIR, "work_start.wav"))
        except Exception:
            self.snd_work_done = self.snd_break_done = self.snd_start = None

        self.popup = TaskPopup()
        self.engine = PomodoroEngine(work_cycle_sec=25 * 60, short_break_sec=5 * 60)
        self.engine.on_tick = self.update_ui
        self.engine.on_state_change = self.handle_state_change

        self.setWindowTitle("Pomodoro Day Planner")
        self.setMinimumSize(900, 580)
        self.resize(1100, 660)
        self.setStyleSheet(STYLESHEET)

        self._build_ui()
        self.setup_tray()

        self.qtimer = QTimer(self)
        self.qtimer.timeout.connect(self.engine.tick)

    # ─────────────────────── UI CONSTRUCTION ───────────────────────

    def _build_ui(self):
        root = QWidget()
        root.setObjectName("main_bg")
        self.setCentralWidget(root)

        h = QHBoxLayout(root)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(2)
        splitter.setStyleSheet("QSplitter::handle { background: #1c1c26; }")

        # Left: Plan Builder
        self.builder = PlanBuilderPanel()
        self.builder.setMinimumWidth(250)
        self.builder.btn_load.clicked.connect(self.load_plan)
        splitter.addWidget(self.builder)

        # Right: stacked pages
        self.stacked = QStackedWidget()
        splitter.addWidget(self.stacked)

        splitter.setSizes([305, 795])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        h.addWidget(splitter)

        self.stacked.addWidget(self._build_timer_page())   # index 0
        self.stacked.addWidget(self._build_history_page()) # index 1

    def _build_timer_page(self) -> QWidget:
        page = QWidget()
        v = QVBoxLayout(page)
        v.setContentsMargins(44, 32, 44, 24)
        v.setSpacing(0)

        # Section label
        sec_lbl = QLabel("TODAY'S PLAN")
        sec_lbl.setObjectName("panel_title")
        v.addWidget(sec_lbl)
        v.addSpacing(10)

        # Task pill list
        self.task_list = ScrollableTaskList()
        self.task_list.setFlow(QListWidget.Flow.LeftToRight)
        self.task_list.setWrapping(False)
        self.task_list.setFixedHeight(52)
        self.task_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.task_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.task_list.setStyleSheet("""
            QListWidget { background: transparent; border: none; outline: none; }
            QListWidget::item {
                background: #13131a; border: 1px solid #22223a; border-radius: 18px;
                padding: 5px 16px; margin-right: 8px; color: #7879a8; font-size: 12px;
            }
            QListWidget::item:selected {
                background: #1e1e36; border-color: #6366f1; color: #e2e8f0;
            }
            QListWidget::item:hover {
                border-color: #4a4a7a; color: #a5b4fc; cursor: pointer;
            }
        """)
        self.task_list.itemClicked.connect(self.switch_task_clicked)
        v.addWidget(self.task_list)
        v.addSpacing(36)

        # Task name
        self.lbl_task = QLabel("Add tasks and load your plan →")
        self.lbl_task.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_task.setFont(QFont("Segoe UI", 19, QFont.Weight.Bold))
        self.lbl_task.setStyleSheet("color: #dde1ea;")
        v.addWidget(self.lbl_task)

        v.addSpacing(6)

        # Status badge
        self.lbl_status = QLabel("IDLE")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_status.setFont(QFont("Segoe UI", 11))
        self.lbl_status.setStyleSheet("color: #35354a; letter-spacing: 3px;")
        v.addWidget(self.lbl_status)

        v.addSpacing(6)

        # Big clock
        self.lbl_timer = QLabel("00:00")
        self.lbl_timer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_timer.setFont(QFont("Segoe UI", 88, QFont.Weight.Bold))
        self.lbl_timer.setStyleSheet("color: #ffffff; letter-spacing: -3px;")
        v.addWidget(self.lbl_timer)

        v.addSpacing(32)

        # Control buttons
        ctrl = QHBoxLayout()
        ctrl.setSpacing(12)
        ctrl.addStretch()

        self.btn_action = QPushButton("Start Task")
        self.btn_action.setObjectName("btn_action")
        self.btn_action.setFixedSize(190, 54)
        self.btn_action.clicked.connect(self.action_clicked)
        self.btn_action.setEnabled(False)
        ctrl.addWidget(self.btn_action)

        self.btn_pause = QPushButton("Pause")
        self.btn_pause.setObjectName("btn_pause")
        self.btn_pause.setFixedSize(110, 54)
        self.btn_pause.clicked.connect(self.pause_clicked)
        self.btn_pause.setEnabled(False)
        ctrl.addWidget(self.btn_pause)

        self.btn_skip = QPushButton("Finish Early")
        self.btn_skip.setObjectName("btn_skip")
        self.btn_skip.setFixedSize(130, 54)
        self.btn_skip.clicked.connect(self.skip_clicked)
        self.btn_skip.setEnabled(False)
        ctrl.addWidget(self.btn_skip)

        ctrl.addStretch()
        v.addLayout(ctrl)

        v.addStretch()

        # Bottom bar
        bot = QHBoxLayout()
        self.btn_end_day = QPushButton("⏹  End Day")
        self.btn_end_day.setObjectName("btn_end_day")
        self.btn_end_day.clicked.connect(self.end_day)
        self.btn_end_day.setEnabled(False)
        bot.addWidget(self.btn_end_day)
        bot.addStretch()
        self.btn_history = QPushButton("📋  History")
        self.btn_history.setObjectName("btn_history")
        self.btn_history.clicked.connect(self.show_history)
        bot.addWidget(self.btn_history)
        v.addLayout(bot)

        return page

    def _build_history_page(self) -> QWidget:
        page = QWidget()
        v = QVBoxLayout(page)
        v.setContentsMargins(44, 32, 44, 24)
        v.setSpacing(14)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("Work History")
        title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        hdr.addWidget(title)
        hdr.addStretch()
        btn_back = QPushButton("← Back to  Timer")
        btn_back.setObjectName("btn_back")
        btn_back.clicked.connect(lambda: self.stacked.setCurrentIndex(0))
        hdr.addWidget(btn_back)
        v.addLayout(hdr)

        hint = QLabel("Click a day to expand its detailed activity log")
        hint.setStyleSheet("color: #2e3040; font-size: 12px;")
        v.addWidget(hint)

        self.history_tree = QTreeWidget()
        self.history_tree.setHeaderLabels(["Time", "Task", "Event", "Details"])
        self.history_tree.setColumnWidth(0, 90)
        self.history_tree.setColumnWidth(1, 200)
        self.history_tree.setColumnWidth(2, 160)
        self.history_tree.setAnimated(True)
        self.history_tree.setRootIsDecorated(True)
        v.addWidget(self.history_tree)

        return page

    # ─────────────────────── SYSTEM TRAY ───────────────────────

    def setup_tray(self):
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon))
        menu = QMenu()
        menu.addAction(QAction("Show", self, triggered=self.show))
        menu.addAction(QAction("Quit", self, triggered=QApplication.instance().quit))
        self.tray.setContextMenu(menu)
        self.tray.show()
        self.tray.activated.connect(self._tray_clicked)

    def _tray_clicked(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.isVisible():
                self.hide()
            else:
                self.show()
                self.activateWindow()

    def closeEvent(self, event):
        self.popup.close()
        QApplication.instance().quit()
        event.accept()

    # ─────────────────────── PLAN LOADING ───────────────────────

    def _is_plan_active(self):
        return self.engine.state != TimerState.IDLE or len(self.engine.plan) > 0

    def _update_load_button(self):
        if self._is_plan_active():
            self.builder.btn_load.setText("+  Add to Plan")
        else:
            self.builder.btn_load.setText("▶  Load Plan")

    def load_plan(self):
        plan = self.builder.build_plan()
        if not plan:
            return

        if self._is_plan_active():
            # Append to running plan without resetting
            self.engine.append_tasks(plan)
            for t in plan:
                suffix = "  ·  " + format_time(t.total_duration_sec)
                label = ("⏸ " if t.is_break else "● ") + t.name + suffix
                self.task_list.addItem(label)
        else:
            # Fresh load
            self.engine.load_plan(plan)
            self.task_list.clear()
            for t in plan:
                suffix = "  ·  " + format_time(t.total_duration_sec)
                label = ("⏸ " if t.is_break else "● ") + t.name + suffix
                self.task_list.addItem(label)

        # Clear builder rows after loading
        for row in list(self.builder._rows):
            self.builder.remove_row(row)

        self.btn_action.setEnabled(True)
        self.btn_end_day.setEnabled(True)
        self._update_load_button()
        self.update_ui()
        if not self.qtimer.isActive():
            self.qtimer.start(1000)

    # ─────────────────────── TASK SWITCHING ───────────────────────

    def switch_task_clicked(self, item):
        index = self.task_list.row(item)
        if index == self.engine.current_task_index:
            return
        # Only allow switching when a plan is active
        if self.engine.state == TimerState.IDLE:
            return
        self.engine.switch_to_task(index)
        self.update_ui()

    # ─────────────────────── BUTTON HANDLERS ───────────────────────

    def action_clicked(self):
        if self.engine.state == TimerState.TASK_COMPLETE:
            self.engine.acknowledge_task_complete()
        else:
            self.engine.action_button_pressed()
        self.update_ui()

    def pause_clicked(self):
        if self.engine.state == TimerState.POMODORO_PAUSED:
            self.engine.resume_timer()
        else:
            self.engine.pause_timer()
        self.update_ui()

    def skip_clicked(self):
        self.engine.skip_current_step()
        self.update_ui()

    def end_day(self):
        """Terminate the entire day's plan immediately."""
        self.qtimer.stop()
        self.popup.hide()
        self.engine.load_plan([])
        self.task_list.clear()
        self.lbl_task.setText("Day ended. Great work!")
        self.lbl_status.setText("IDLE")
        self.lbl_timer.setText("00:00")
        self.btn_action.setEnabled(False)
        self.btn_pause.setEnabled(False)
        self.btn_skip.setEnabled(False)
        self.btn_end_day.setEnabled(False)
        self.btn_pause.setText("Pause")
        self._update_load_button()
        self.setWindowTitle("Pomodoro Day Planner")
        self.tray.setToolTip("Pomodoro Day Planner")

    # ─────────────────────── HISTORY ───────────────────────

    def show_history(self):
        history = load_history()
        self.history_tree.clear()
        if not history:
            item = QTreeWidgetItem(self.history_tree, ["", "No history yet.", "", ""])
            item.setForeground(1, QColor("#35354a"))
        else:
            for day in sorted(history.keys(), reverse=True):
                display = day
                if "(" not in day:
                    try:
                        from datetime import datetime
                        dt = datetime.strptime(day, "%Y-%m-%d")
                        display = dt.strftime("%A, %B %d %Y")
                    except Exception:
                        pass
                day_item = QTreeWidgetItem(self.history_tree, [display, "", "", ""])
                day_item.setFont(0, QFont("Segoe UI", 13, QFont.Weight.Bold))
                day_item.setForeground(0, QColor("#6366f1"))
                day_item.setExpanded(False)  # Collapsed by default

                events = history.get(day, [])
                if isinstance(events, list):
                    for ev in events:
                        if isinstance(ev, dict):
                            child = QTreeWidgetItem(day_item, [
                                ev.get("time", ""),
                                ev.get("task", ""),
                                ev.get("event", ""),
                                ev.get("details", "")
                            ])
                            child.setForeground(0, QColor("#4a5568"))
                            child.setForeground(1, QColor("#94a3b8"))
                            # Color-code event type
                            ev_type = ev.get("event", "")
                            if "Work" in ev_type or "Start" in ev_type:
                                child.setForeground(2, QColor("#10b981"))
                            elif "Pause" in ev_type:
                                child.setForeground(2, QColor("#f59e0b"))
                            elif "Finish" in ev_type or "Skip" in ev_type:
                                child.setForeground(2, QColor("#ef4444"))
                            elif "Break" in ev_type:
                                child.setForeground(2, QColor("#6366f1"))
        self.stacked.setCurrentIndex(1)

    # ─────────────────────── AUDIO ───────────────────────

    def play_sound(self, state: TimerState):
        if state in (TimerState.POMODORO_WORK, TimerState.POMODORO_BREAK, TimerState.TASK_BREAK):
            if self.snd_start:
                self.snd_start.play()
        elif state == TimerState.WAITING_FOR_SHORT_BREAK:
            if self.snd_work_done:
                self.snd_work_done.play()
        elif state in (TimerState.WAITING_FOR_NEXT_CYCLE,
                       TimerState.WAITING_FOR_NEXT_TASK,
                       TimerState.TASK_COMPLETE):
            if self.snd_break_done:
                self.snd_break_done.play()

    # ─────────────────────── STATE HANDLING ───────────────────────

    def handle_state_change(self, new_state: TimerState):
        self.play_sound(new_state)
        popup_states = (TimerState.POMODORO_WORK, TimerState.POMODORO_BREAK,
                        TimerState.TASK_BREAK, TimerState.POMODORO_PAUSED)
        if new_state in popup_states:
            task = self.engine.current_task()
            if task:
                mode = {
                    TimerState.POMODORO_WORK: "Work",
                    TimerState.POMODORO_BREAK: "Break",
                    TimerState.TASK_BREAK: "Break",
                    TimerState.POMODORO_PAUSED: "Paused"
                }.get(new_state, "")
                self.popup.show_task(f"{task.name}  [{mode}]")
        else:
            self.popup.hide()

        notify_states = (TimerState.WAITING_FOR_SHORT_BREAK,
                         TimerState.WAITING_FOR_NEXT_CYCLE,
                         TimerState.WAITING_FOR_NEXT_TASK,
                         TimerState.TASK_COMPLETE)
        if new_state in notify_states:
            self.tray.showMessage("Pomodoro Planner",
                                  f"Timer done — {new_state.value}",
                                  QSystemTrayIcon.MessageIcon.Information, 5000)

    def update_ui(self):
        task = self.engine.current_task()
        st = self.engine.state
        time_str = format_time(self.engine.current_timer_sec)

        self.lbl_timer.setText(time_str)

        if task:
            rem = format_time(task.remaining_duration_sec)
            self.lbl_task.setText(f"{task.name}  ·  {rem} remaining")
            for i in range(self.task_list.count()):
                self.task_list.item(i).setSelected(i == self.engine.current_task_index)
                # Update pill labels with current remaining time
                if i < len(self.engine.plan):
                    t = self.engine.plan[i]
                    suffix = "  ·  " + format_time(t.remaining_duration_sec)
                    label = ("⏸ " if t.is_break else "● ") + t.name + suffix
                    self.task_list.item(i).setText(label)
            # Auto-scroll to keep active task visible
            active_item = self.task_list.item(self.engine.current_task_index)
            if active_item:
                self.task_list.scrollToItem(active_item)
        else:
            self.lbl_task.setText("No active task")

        # Map state → (status_text, color, action_label, action_en, pause_en, skip_en)
        UI_MAP = {
            TimerState.IDLE:
                ("IDLE", "#35354a", "Start", False, False, False),
            TimerState.WAITING_FOR_NEXT_TASK:
                ("READY", "#6366f1", "Start Next Task", True, False, False),
            TimerState.POMODORO_WORK:
                ("WORK CYCLE", "#10b981", "Working…", False, True, True),
            TimerState.WAITING_FOR_SHORT_BREAK:
                ("CYCLE DONE", "#f59e0b", "Start Short Break", True, False, True),
            TimerState.POMODORO_BREAK:
                ("SHORT BREAK", "#818cf8", "On Break…", False, True, True),
            TimerState.WAITING_FOR_NEXT_CYCLE:
                ("BREAK DONE", "#4a5568", "Start Next Cycle", True, False, False),
            TimerState.TASK_COMPLETE:
                ("TASK DONE  ✓", "#10b981", "Next Task →", True, False, False),
            TimerState.TASK_BREAK:
                ("MAJOR BREAK", "#f59e0b", "On Break…", False, True, True),
            TimerState.POMODORO_PAUSED:
                ("⏸  PAUSED", "#35354a", "Paused", False, True, True),
        }
        row = UI_MAP.get(st, ("—", "#444", "—", False, False, False))
        status_txt, color, action_txt, act_en, pause_en, skip_en = row

        self.lbl_status.setText(status_txt)
        self.lbl_status.setStyleSheet(
            f"color: {color}; letter-spacing: 3px; font-size: 11px;"
        )
        self.btn_action.setText(action_txt)
        self.btn_action.setEnabled(act_en)
        self.btn_pause.setEnabled(pause_en)
        self.btn_pause.setText("Resume" if st == TimerState.POMODORO_PAUSED else "Pause")
        self.btn_skip.setEnabled(skip_en)

        task_name = task.name if task else "—"
        self.setWindowTitle(f"[{time_str}] {task_name} · Pomodoro")
        self.tray.setToolTip(f"[{time_str}] {task_name}")
        if self.popup.isVisible():
            self.popup.update_timer(time_str)
