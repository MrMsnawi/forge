import sys
import signal
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
from ui.app import PomodoroApp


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
