# crypto_ticker_widget.py
from PyQt5 import QtWidgets, QtCore


class CryptoTickerWidget(QtWidgets.QFrame):
    """
    Simple Crypto Ticker Widget (safe placeholder).
    Kamu bisa upgrade nanti ambil harga real dari API.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("CryptoTickerWidget")
        self.setFrameShape(QtWidgets.QFrame.StyledPanel)

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)

        self.label = QtWidgets.QLabel("BTC: --   ETH: --   SOL: --")
        self.label.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(self.label)

        # demo animasi biar keliatan hidup (boleh hapus)
        self._tick = 0
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self._demo_update)
        self.timer.start(1500)

    def _demo_update(self):
        self._tick += 1
        self.label.setText(f"BTC: --   ETH: --   SOL: --   (tick {self._tick})")
