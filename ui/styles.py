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
