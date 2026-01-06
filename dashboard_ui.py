from PyQt5 import QtWidgets, QtCore, QtGui

# ✅ IMPORTANT: widget harus ada file-nya (crypto_ticker_widget.py)
from crypto_ticker_widget import CryptoTickerWidget




class DashboardWindow(QtWidgets.QMainWindow):
    """
    Dashboard sederhana yang aman untuk import.
    Kamu bisa nambahin modul/tab kamu di sini.
    """

    def __init__(self, username: str = "USER"):
        super().__init__()
        self.username = username

        self.setWindowTitle("CRYPTO INSIGHT — DASHBOARD")
        self.resize(1200, 800)

        self._build_ui()
        self._apply_style()

    def _build_ui(self):
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)

        main_layout = QtWidgets.QVBoxLayout(central)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(12)

        # ===== Header =====
        header = QtWidgets.QFrame()
        header_layout = QtWidgets.QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)

        title = QtWidgets.QLabel(f"Welcome, {self.username}")
        title.setObjectName("Title")
        header_layout.addWidget(title)

        header_layout.addStretch()

        btn_logout = QtWidgets.QPushButton("Logout")
        btn_logout.clicked.connect(self.close)
        header_layout.addWidget(btn_logout)

        main_layout.addWidget(header)

        # ===== ✅ Ticker Widget (ini yang sebelumnya bikin error) =====
        self.ticker = CryptoTickerWidget()
        main_layout.addWidget(self.ticker)

        # ===== Tabs / Content =====
        tabs = QtWidgets.QTabWidget()
        main_layout.addWidget(tabs, 1)

        # Tab 1: Home
        home = QtWidgets.QWidget()
        home_layout = QtWidgets.QVBoxLayout(home)
        home_layout.addWidget(QtWidgets.QLabel("Dashboard ready ✅"))
        tabs.addTab(home, "Home")

        # Tab 2: Placeholder buat modul kamu
        module = QtWidgets.QWidget()
        module_layout = QtWidgets.QVBoxLayout(module)
        module_layout.addWidget(QtWidgets.QLabel("Taruh modul kamu di sini (Admin/Penerbit/User, dll)."))
        tabs.addTab(module, "Modules")

    def _apply_style(self):
        self.setStyleSheet("""
            QMainWindow { background: #0b0e14; color: #e6e6e6; }
            QLabel#Title { font-size: 22px; font-weight: 800; }
            QTabWidget::pane { border: 1px solid #333; background: #0b0e14; }
            QTabBar::tab {
                background: #111827; color: #cbd5e1;
                padding: 8px 14px; margin-right: 4px;
                border: 1px solid #334155;
                border-top-left-radius: 6px; border-top-right-radius: 6px;
            }
            QTabBar::tab:selected { background: #0f172a; color: #ffffff; }
            QPushButton {
                background: #111827; color: #ffffff;
                border: 1px solid #334155;
                padding: 8px 12px; border-radius: 6px;
            }
            QPushButton:hover { background: #0f172a; }
            #CryptoTickerWidget {
                border: 1px solid #334155;
                border-radius: 10px;
                background: #0f172a;
            }
        """)


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    w = DashboardWindow("Reza")
    w.show()
    sys.exit(app.exec_())
