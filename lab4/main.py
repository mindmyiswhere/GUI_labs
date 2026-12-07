import os
import sys
from datetime import datetime
from PyQt5.QtCore import QObject, QTimer, pyqtSignal, pyqtSlot
from PyQt5.QtGui import QImage
from PyQt5.QtWidgets import QApplication
from PyQt5.QtQml import QQmlApplicationEngine


class Interface(QObject):
    saveRequested = pyqtSignal()

    def __init__(self):
        super().__init__()

        self._save_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "saves"
        )
        if not os.path.exists(self._save_dir):
            os.makedirs(self._save_dir)
            print(f"[Interface] Создана папка: {self._save_dir}")

        self._save_counter = 0

        self.timer = QTimer(self)
        self.timer.setInterval(5000)
        self.timer.timeout.connect(self.saveRequested.emit)
        self.timer.start()
        print(f"[Interface] Автосохранение запущено (каждые 5000 мс)")

    @pyqtSlot(QImage)
    def save_image(self, image):
        if image is None or image.isNull():
            print("[Interface] Получен пустой QImage")
            return

        self._save_counter += 1
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(
            self._save_dir,
            f"canvas_{timestamp}_{self._save_counter:04d}.png"
        )

        if image.save(filename, "PNG"):
            print(f"[Interface] Сохранено: {filename}")
        else:
            print(f"[Interface] Ошибка сохранения: {filename}")


if __name__ == "__main__":
    app = QApplication(sys.argv)

    interface = Interface()
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("_backend", interface)

    qml_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "mainWindow.qml"
    )
    engine.load(qml_path)

    if not engine.rootObjects():
        print("Ошибка: Не удалось загрузить QML-файл!")
        sys.exit(-1)

    sys.exit(app.exec())