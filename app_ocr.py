
import sys
import requests
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit, QLabel, QProgressBar, QFileDialog,
    QSplitter, QMessageBox, QScrollArea
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QPoint
from PyQt6.QtGui import QPixmap, QFont, QClipboard, QPainter  

class PanZoomLabel(QLabel):
    def __init__(self):
        super().__init__()
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("background: white; border: 2px solid #333; border-radius: 10px;")
        self.setMinimumSize(400, 300)
        
        self.pixmap = QPixmap()
        self.scale_factor = 1.0
        self.pan_offset = QPoint(0, 0)
        self.last_pos = None
        self.setMouseTracking(True)

    def setPixmap(self, pixmap):
        self.pixmap = pixmap
        self.scale_factor = 1.0
        self.pan_offset = QPoint(0, 0)
        self.update_display()

    def update_display(self):
        if self.pixmap.isNull():
            return
            
        scaled_size = self.pixmap.size() * self.scale_factor
        scaled_pixmap = self.pixmap.scaled(
            scaled_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        
        result = QPixmap(self.size())
        result.fill(Qt.GlobalColor.transparent)
        painter = QPainter(result)
        offset = self.pan_offset + QPoint(
            (self.width() - scaled_pixmap.width()) // 2,
            (self.height() - scaled_pixmap.height()) // 2
        )
        painter.drawPixmap(offset, scaled_pixmap)
        painter.end()
        
        super().setPixmap(result)

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        old_factor = self.scale_factor
        
        if delta > 0:
            self.scale_factor *= 1.25
        else:
            self.scale_factor *= 0.8
            
        self.scale_factor = max(0.3, min(self.scale_factor, 15.0))
        
        if old_factor != self.scale_factor:
            pos = event.position()
            self.pan_offset = QPoint(
                int(pos.x() - (pos.x() - self.pan_offset.x()) * (self.scale_factor / old_factor)),
                int(pos.y() - (pos.y() - self.pan_offset.y()) * (self.scale_factor / old_factor))
            )
        
        self.update_display()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.last_pos = event.position().toPoint()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)

    def mouseMoveEvent(self, event):
        if self.last_pos is not None:
            delta = event.position().toPoint() - self.last_pos
            self.pan_offset += delta
            self.last_pos = event.position().toPoint()
            self.update_display()

    def mouseReleaseEvent(self, event):
        self.last_pos = None
        self.setCursor(Qt.CursorShape.ArrowCursor)

    def resizeEvent(self, event):
        self.update_display()
        super().resizeEvent(event)


class Worker(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, url, image_path):
        super().__init__()
        self.url = url
        self.image_path = image_path

    def run(self):
        try:
            self.progress.emit(20)
            with open(self.image_path, "rb") as f:
                files = {"file": f}
                self.progress.emit(50)
                r = requests.post(self.url, files=files, timeout=120)
                self.progress.emit(90)

            if r.status_code == 200:
                result = r.json()
                if result.get("success"):
                    self.finished.emit(result["latex"])
                else:
                    self.error.emit(f"Server Error: {result.get('error', 'Unknown')}")
            else:
                self.error.emit(f"HTTP {r.status_code}: {r.text[:200]}")
        except Exception as e:
            self.error.emit(f"Connection failed: {str(e)}")
        finally:
            self.progress.emit(100)


class MathOCRApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MathOCR Pro - Image to LaTeX")
        self.resize(1250, 780)
        self.setAcceptDrops(True)
        self.image_path = None

        
        self.API_URL = "https://briana-unwinded-george.ngrok-free.dev/latex"

        self.setup_ui()

    def setup_ui(self):
        widget = QWidget()
        self.setCentralWidget(widget)
        layout = QVBoxLayout(widget)

        title = QLabel("MathOCR Pro - Convert Math Image to LaTeX")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #00ff88; padding: 20px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        drop_area = QLabel("Drag & Drop Image Here\nor Click Browse Button")
        drop_area.setStyleSheet("background: #2d2d2d; color: #ccc; font-size: 20px; border: 3px dashed #555; border-radius: 15px; padding: 80px; margin: 15px;")
        drop_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drop_label = drop_area
        layout.addWidget(drop_area)

        btn_layout = QHBoxLayout()
        browse_btn = QPushButton("Browse Image")
        start_btn = QPushButton("Start Processing")
        start_btn.setEnabled(False)
        self.start_btn = start_btn

        browse_btn.clicked.connect(self.browse_image)
        start_btn.clicked.connect(self.start_processing)

        browse_btn.setStyleSheet("padding: 16px 40px; font-weight: bold; background: #444; color: white; border-radius: 12px;")
        start_btn.setStyleSheet("padding: 16px 40px; font-weight: bold; background: #00ff88; color: black; border-radius: 12px;")

        btn_layout.addWidget(browse_btn)
        btn_layout.addWidget(start_btn)
        layout.addLayout(btn_layout)

        self.progress = QProgressBar()
        self.progress.setStyleSheet("height: 40px; font-size: 16px; border-radius: 12px;")
        layout.addWidget(self.progress)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        
        left = QWidget()
        left_layout = QVBoxLayout(left)
        top_left = QHBoxLayout()
        top_left.addWidget(QLabel("<b>LaTeX Output:</b>"))
        copy_btn = QPushButton("Copy LaTeX")
        copy_btn.setStyleSheet("background: #00ff88; color: black; padding: 10px 25px; border-radius: 10px; font-weight: bold;")
        copy_btn.clicked.connect(self.copy_latex)
        top_left.addWidget(copy_btn)
        top_left.addStretch()
        left_layout.addLayout(top_left)

        self.latex_output = QTextEdit()
        self.latex_output.setFont(QFont("Consolas", 15))
        self.latex_output.setStyleSheet("background: #1e1e1e; color: #00ff88; padding: 15px; border-radius: 12px;")
        left_layout.addWidget(self.latex_output)

        
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.addWidget(QLabel("<b>Equation Preview (Mouse Wheel = Zoom, Click+Drag = Move):</b>"))

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: #111;")

        self.preview_label = PanZoomLabel()
        scroll.setWidget(self.preview_label)
        right_layout.addWidget(scroll)

        render_btn = QPushButton("Refresh Preview")
        render_btn.clicked.connect(self.render_equation)
        render_btn.setStyleSheet("background: #00ff88; color: black; padding: 14px; font-weight: bold; border-radius: 12px;")
        right_layout.addWidget(render_btn)

        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([520, 720])
        layout.addWidget(splitter)

        self.setStyleSheet("""
            QWidget {background: #1a1a1a; color: white; font-family: Segoe UI;}
            QScrollBar:vertical {background: #333; width: 14px; border-radius: 7px;}
            QScrollBar::handle:vertical {background: #666; border-radius: 7px;}
        """)

    def copy_latex(self):
        latex = self.latex_output.toPlainText().strip()
        if latex:
            QApplication.clipboard().setText(latex)
            QMessageBox.information(self, "Copied!", "LaTeX copied to clipboard!")

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        path = event.mimeData().urls()[0].toLocalFile()
        if path.lower().endswith(('png', 'jpg', 'jpeg', 'bmp', 'webp')):
            self.load_image(path)

    def browse_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Math Image", "", "Images (*.png *.jpg *.jpeg *.bmp *.webp)")
        if path:
            self.load_image(path)

    def load_image(self, path):
        self.image_path = path
        name = path.split('/')[-1].split('\\')[-1]
        self.drop_label.setText(f"Selected: {name}")
        self.start_btn.setEnabled(True)

    def start_processing(self):
        if not self.image_path:
            return
        self.start_btn.setEnabled(False)
        self.progress.setValue(0)
        self.latex_output.clear()
        self.preview_label.clear()

        self.worker = Worker(self.API_URL, self.image_path)
        self.worker.progress.connect(self.progress.setValue)
        self.worker.finished.connect(self.on_success)
        self.worker.error.connect(self.on_error)
        self.worker.start()

    def on_success(self, latex):
        self.latex_output.setText(latex)
        self.progress.setValue(100)
        self.start_btn.setEnabled(True)
        self.render_equation()
        QMessageBox.information(self, "Success!", "Conversion completed successfully!")

    def on_error(self, msg):
        self.progress.setValue(0)
        self.start_btn.setEnabled(True)
        QMessageBox.critical(self, "Error", msg)

    def render_equation(self):
        latex = self.latex_output.toPlainText().strip()
        if not latex:
            return
        if not latex.startswith("$"):
            latex = f"$${latex}$$"

        url = f"https://latex.codecogs.com/png.image?\\dpi{{500}}\\Huge\\bg_white{latex}"
        try:
            data = requests.get(url, timeout=15).content
            pixmap = QPixmap()
            pixmap.loadFromData(data)
            if not pixmap.isNull():
                self.preview_label.setPixmap(pixmap)
            else:
                self.preview_label.setText("Render failed")
        except:
            self.preview_label.setText("No internet connection for preview")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MathOCRApp()
    window.show()
    sys.exit(app.exec())