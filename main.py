import sys
import os
import signal
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSystemTrayIcon, QStyle, QMenu,
    QStackedWidget, QTreeWidget, QTreeWidgetItem, QLineEdit, QSpinBox,
    QScrollArea, QFrame, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QFont, QAction, QColor
from engine import PomodoroEngine, TimerState, TaskItem
from history import load_history

STYLESHEET = """
QMainWindow { background-color: #0b0b0e; }
QWidget { font-family: 'Segoe UI', 'Inter', Arial, sans-serif; color: #dde1ea; }
QLabel { background: transparent; color: #dde1ea; }

/* LEFT PANEL */
QWidget#left_panel {
    background-color: #0f0f14;
    border-right: 1px solid #1c1c26;
}
QLabel#panel_title {
    color: #6366f1;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 2px;
}

/* TASK ROW */
QWidget#task_row_work {
    background-color: #13131a;
    border: 1px solid #252535;
    border-left: 3px solid #6366f1;
    border-radius: 7px;
}
QWidget#task_row_break {
    background-color: #13131a;
    border: 1px solid #252535;
    border-left: 3px solid #f59e0b;
    border-radius: 7px;
}

/* INPUTS */
QLineEdit, QSpinBox {
    background-color: #0d0d12;
    border: 1px solid #23233a;
    border-radius: 5px;
    padding: 4px 9px;
    color: #dde1ea;
    font-size: 12px;
    selection-background-color: #6366f1;
}
QLineEdit:focus, QSpinBox:focus { border-color: #6366f1; }
QSpinBox::up-button, QSpinBox::down-button {
    background: #1a1a28; border: none; width: 16px; border-radius: 2px;
}

/* BASE BUTTON */
QPushButton {
    background-color: #18181f;
    border: 1px solid #26263a;
    border-radius: 7px;
    padding: 8px 18px;
    font-weight: 600;
    color: #dde1ea;
    font-size: 13px;
}
QPushButton:hover { background-color: #21212e; border-color: #3c3c5a; }
QPushButton:pressed { background-color: #0f0f18; }
QPushButton:disabled { background-color: #0f0f14; color: #35354a; border-color: #18181f; }

/* ADD TASK / BREAK BUTTONS */
QPushButton#btn_add_task {
    background: transparent;
    border: 1px dashed #3d3f7a;
    color: #6366f1;
    font-size: 12px;
    padding: 6px 12px;
}
QPushButton#btn_add_task:hover { background: #141428; }

QPushButton#btn_add_break {
    background: transparent;
    border: 1px dashed #6b4e0a;
    color: #f59e0b;
    font-size: 12px;
    padding: 6px 12px;
}
QPushButton#btn_add_break:hover { background: #1a1408; }

/* LOAD BUTTON */
QPushButton#btn_load {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #4f46e5, stop:1 #7c3aed);
    border: none;
    border-radius: 7px;
    padding: 10px;
    font-size: 14px;
    font-weight: bold;
    color: #ffffff;
}
QPushButton#btn_load:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
    stop:0 #4338ca, stop:1 #6d28d9); }
QPushButton#btn_load:disabled { background: #1e1e30; color: #404060; }

/* DELETE ROW BUTTON */
QPushButton#btn_delete {
    background: transparent; border: none;
    color: #333348; font-size: 15px; padding: 2px 5px; border-radius: 4px;
}
QPushButton#btn_delete:hover { color: #ef4444; background: #200d0d; }

/* ACTION BUTTON (green) */
QPushButton#btn_action {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #059669, stop:1 #10b981);
    border: none; border-radius: 9px;
    font-size: 16px; font-weight: bold; padding: 14px 30px; color: white;
}
QPushButton#btn_action:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
    stop:0 #047857, stop:1 #059669); }
QPushButton#btn_action:disabled { background: #0f201a; color: #1e4034; border: none; }

/* PAUSE BUTTON */
QPushButton#btn_pause {
    background: #15151e; border: 1px solid #2e2e48;
    border-radius: 9px; font-size: 14px; font-weight: 600;
    padding: 14px 22px;
}
QPushButton#btn_pause:hover { background: #1c1c2c; border-color: #6366f1; color: #a5b4fc; }
QPushButton#btn_pause:disabled { background: #0f0f14; color: #2a2a3e; border-color: #1c1c26; }

/* FINISH EARLY BUTTON */
QPushButton#btn_skip {
    background: #180d0d; border: 1px solid #3a1414;
    border-radius: 9px; font-size: 14px; font-weight: 600;
    color: #ef4444; padding: 14px 22px;
}
QPushButton#btn_skip:hover { background: #23100f; border-color: #ef4444; }
QPushButton#btn_skip:disabled { background: #0f0f14; color: #2a1a1a; border-color: #1c1212; }

/* END DAY BUTTON */
QPushButton#btn_end_day {
    background: transparent; border: 1px solid #2a1515;
    border-radius: 6px; color: #5a2020; font-size: 12px; padding: 7px 16px;
}
QPushButton#btn_end_day:hover { border-color: #ef4444; color: #ef4444; background: #160a0a; }
QPushButton#btn_end_day:disabled { color: #251515; border-color: #1a0e0e; }

/* HISTORY BUTTON */
QPushButton#btn_history {
    background: transparent; border: 1px solid #1a2030;
    border-radius: 6px; color: #4a5568; font-size: 12px; padding: 7px 16px;
}
QPushButton#btn_history:hover { border-color: #3b82f6; color: #60a5fa; background: #090d14; }

/* BACK BUTTON */
QPushButton#btn_back {
    background: transparent; border: 1px solid #25253a;
    border-radius: 7px; color: #8892a4; padding: 8px 20px;
}
QPushButton#btn_back:hover { background: #15151e; border-color: #6366f1; }

/* SCROLLBARS */
QScrollBar:vertical {
    background: transparent; width: 5px; border-radius: 3px;
}
QScrollBar::handle:vertical {
    background: #252535; border-radius: 3px; min-height: 20px;
}
QScrollBar::handle:vertical:hover { background: #6366f1; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }

/* TREE (HISTORY) */
QHeaderView::section {
    background-color: #111118; color: #4a5568;
    padding: 8px 12px; border: none;
    border-bottom: 1px solid #1e1e2a;
    font-size: 10px; font-weight: bold; letter-spacing: 1.5px;
}
QTreeWidget {
    background-color: #0f0f14;
    border: 1px solid #1c1c28;
    border-radius: 10px;
    outline: none;
    color: #dde1ea;
}
QTreeWidget::item { padding: 7px 10px; border-bottom: 1px solid #16161f; }
QTreeWidget::item:selected { background: #1a1a2e; color: #a5b4fc; }
QTreeWidget::item:hover { background: #13131a; }
QTreeWidget::branch { background: transparent; }
"""

def format_time(seconds: int) -> str:
    m = seconds // 60
    s = seconds % 60
    return f"{m:02d}:{s:02d}"


class TaskRow(QWidget):
    """A single task/break row in the plan builder."""
    def __init__(self, is_break=False, on_delete=None, parent=None):
        super().__init__(parent)
        self.is_break = is_break
        self.on_delete = on_delete
        self.setObjectName("task_row_break" if is_break else "task_row_work")
        self.setFixedHeight(46)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 8, 5)
        layout.setSpacing(7)

        # Type label
        type_lbl = QLabel("🟡 Break" if is_break else "🔵 Task")
        type_lbl.setFixedWidth(60)
        type_lbl.setStyleSheet(
            f"color: {'#f59e0b' if is_break else '#6366f1'}; font-size: 11px; font-weight: bold; background: transparent;"
        )
        layout.addWidget(type_lbl)

        # Name
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Break" if is_break else "Task name...")
        self.name_input.setFixedHeight(28)
        layout.addWidget(self.name_input, stretch=2)

        # Hours
        self.hours = QSpinBox()
        self.hours.setRange(0, 12)
        self.hours.setSuffix("h")
        self.hours.setFixedSize(56, 28)
        layout.addWidget(self.hours)

        # Minutes
        self.mins = QSpinBox()
        self.mins.setRange(0, 59)
        self.mins.setValue(30)
        self.mins.setSuffix("m")
        self.mins.setFixedSize(56, 28)
        layout.addWidget(self.mins)

        # Delete
        btn_del = QPushButton("✕")
        btn_del.setObjectName("btn_delete")
        btn_del.setFixedSize(26, 26)
        btn_del.clicked.connect(self._delete)
        layout.addWidget(btn_del)

    def _delete(self):
        if self.on_delete:
            self.on_delete(self)

    def to_task_item(self) -> TaskItem:
        total = self.hours.value() * 3600 + self.mins.value() * 60
        name = self.name_input.text().strip() or ("Break" if self.is_break else "Task")
        return TaskItem(name=name, total_duration_sec=total,
                        remaining_duration_sec=total, is_break=self.is_break)


class PlanBuilderPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("left_panel")
        self._rows: list[TaskRow] = []

        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 22, 16, 20)
        outer.setSpacing(12)

        # Title
        title = QLabel("PLAN BUILDER")
        title.setObjectName("panel_title")
        outer.addWidget(title)

        # Scroll area for rows
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._rows_container = QWidget()
        self._rows_layout = QVBoxLayout(self._rows_container)
        self._rows_layout.setContentsMargins(0, 0, 4, 0)
        self._rows_layout.setSpacing(5)
        self._rows_layout.addStretch()
        self.scroll.setWidget(self._rows_container)
        outer.addWidget(self.scroll)

        # Add-row buttons
        add_row = QHBoxLayout()
        btn_task = QPushButton("+ Work Task")
        btn_task.setObjectName("btn_add_task")
        btn_task.clicked.connect(lambda: self.add_row(is_break=False))
        btn_break = QPushButton("+ Break")
        btn_break.setObjectName("btn_add_break")
        btn_break.clicked.connect(lambda: self.add_row(is_break=True))
        add_row.addWidget(btn_task)
        add_row.addWidget(btn_break)
        outer.addLayout(add_row)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #1c1c28; max-height: 1px; background: #1c1c28;")
        outer.addWidget(sep)

        self.btn_load = QPushButton("▶  Load Plan")
        self.btn_load.setObjectName("btn_load")
        outer.addWidget(self.btn_load)

    def add_row(self, is_break=False):
        row = TaskRow(is_break=is_break, on_delete=self.remove_row)
        self._rows.append(row)
        self._rows_layout.insertWidget(self._rows_layout.count() - 1, row)

    def remove_row(self, row: TaskRow):
        if row in self._rows:
            self._rows.remove(row)
            self._rows_layout.removeWidget(row)
            row.deleteLater()

    def build_plan(self) -> list[TaskItem]:
        items = []
        for row in self._rows:
            item = row.to_task_item()
            if item.total_duration_sec > 0:
                items.append(item)
        return items


class TaskPopup(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        layout = QHBoxLayout(self)
        layout.setSizeConstraint(QHBoxLayout.SizeConstraint.SetFixedSize)
        layout.setContentsMargins(14, 7, 14, 7)
        layout.setSpacing(14)

        self.label = QLabel("Task")
        self.label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        layout.addWidget(self.label)

        sep = QLabel("·")
        sep.setStyleSheet("color: #33334a; background: transparent;")
        layout.addWidget(sep)

        self.timer_label = QLabel("00:00")
        self.timer_label.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self.timer_label.setStyleSheet("color: #6366f1; background: transparent;")
        layout.addWidget(self.timer_label)

        self.setStyleSheet(
            "background-color: #0f0f16; color: #dde1ea;"
            "border: 1px solid #2a2a3c; border-radius: 9px;"
        )
        self._drag_pos = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self._drag_pos:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None

    def show_task(self, name: str):
        self.label.setText(name)
        if not self.isVisible():
            screen = QApplication.primaryScreen().geometry()
            self.adjustSize()
            self.move(screen.width() - self.sizeHint().width() - 20, 40)
        self.show()

    def update_timer(self, time_str: str):
        self.timer_label.setText(time_str)


class PomodoroApp(QMainWindow):
    def __init__(self):
        super().__init__()
        pygame.mixer.init()
        try:
            self.snd_work_done = pygame.mixer.Sound("work_done.wav")
            self.snd_break_done = pygame.mixer.Sound("break_done.wav")
            self.snd_start = pygame.mixer.Sound("work_start.wav")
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

        # Left: Plan Builder
        self.builder = PlanBuilderPanel()
        self.builder.setFixedWidth(305)
        self.builder.btn_load.clicked.connect(self.load_plan)
        h.addWidget(self.builder)

        # Right: stacked pages
        self.stacked = QStackedWidget()
        h.addWidget(self.stacked)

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
        self.task_list = QListWidget()
        self.task_list.setFlow(QListWidget.Flow.LeftToRight)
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
        """)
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

    def load_plan(self):
        plan = self.builder.build_plan()
        if not plan:
            return
        self.engine.load_plan(plan)
        self.task_list.clear()
        for t in plan:
            suffix = "  ·  " + format_time(t.total_duration_sec)
            label = ("⏸ " if t.is_break else "● ") + t.name + suffix
            self.task_list.addItem(label)
        self.btn_action.setEnabled(True)
        self.btn_end_day.setEnabled(True)
        self.update_ui()
        if not self.qtimer.isActive():
            self.qtimer.start(1000)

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


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    signal.signal(signal.SIGINT, lambda *_: app.quit())
    sig_check = QTimer()
    sig_check.start(500)
    sig_check.timeout.connect(lambda: None)

    window = PomodoroApp()
    window.show()
    sys.exit(app.exec())
