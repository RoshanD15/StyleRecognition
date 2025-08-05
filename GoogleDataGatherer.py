import sys
import os
import ctypes
import time
from PyQt5 import QtWidgets, QtGui, QtCore
from PIL import Image
import mss
import cv2
import numpy as np
import datetime
from tkinter import Tk, filedialog

def set_window_click_through(window_id, enable=True):
    GWL_EXSTYLE = -20
    WS_EX_LAYERED = 0x80000
    WS_EX_TRANSPARENT = 0x20
    hwnd = int(window_id)
    style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    if enable:
        style |= WS_EX_LAYERED | WS_EX_TRANSPARENT
    else:
        style &= ~WS_EX_TRANSPARENT
    ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)

def grab_screen_bbox(bbox):
    with mss.mss() as sct:
        monitor = {
            "left": bbox[0],
            "top": bbox[1],
            "width": bbox[2] - bbox[0],
            "height": bbox[3] - bbox[1]
        }
        sct_img = sct.grab(monitor)
        img = Image.frombytes("RGB", sct_img.size, sct_img.rgb)
        return img

class Toolbar(QtWidgets.QWidget):
    def __init__(self, overlay):
        super().__init__()
        self.overlay = overlay
        self.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint | QtCore.Qt.FramelessWindowHint)
        self.setStyleSheet("background: rgba(255,255,255,0.93); border-radius: 10px;")
        self.layout = QtWidgets.QVBoxLayout(self)
        self.layout.setContentsMargins(16, 16, 16, 16)
        self.layout.setSpacing(10)

        self.capture_btn = QtWidgets.QPushButton("Capture & Crop")
        self.capture_btn.setStyleSheet("font-size: 16px;")
        self.capture_btn.clicked.connect(self.overlay.capture_and_crop)
        self.layout.addWidget(self.capture_btn)

        self.folder_btn = QtWidgets.QPushButton("Choose Folder")
        self.folder_btn.setStyleSheet("font-size: 15px;")
        self.folder_btn.clicked.connect(self.overlay.choose_folder)
        self.layout.addWidget(self.folder_btn)

        self.adjust_btn = QtWidgets.QPushButton("Adjust Selection: ON")
        self.adjust_btn.setStyleSheet("font-size: 15px;")
        self.adjust_btn.clicked.connect(self.overlay.toggle_adjustment)
        self.layout.addWidget(self.adjust_btn)

        self.done_btn = QtWidgets.QPushButton("Done ✕")
        self.done_btn.setStyleSheet("font-size: 15px; background: #ff4d4d; color: white; border-radius: 8px;")
        self.done_btn.clicked.connect(self.close_all)
        self.layout.addWidget(self.done_btn)

        self.setFixedWidth(210)
        self.setFixedHeight(220)
        self._drag_active = False
        self._drag_pos = None

    def close_all(self):
        self.close()
        self.overlay.close()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self._drag_active = True
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
    def mouseMoveEvent(self, event):
        if self._drag_active and event.buttons() & QtCore.Qt.LeftButton:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()
    def mouseReleaseEvent(self, event):
        self._drag_active = False

class CropOverlay(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Capture with Projection Crop")
        self.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint | QtCore.Qt.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        screens = QtWidgets.QApplication.screens()
        if len(screens) > 1:
            screen = screens[1]
        else:
            screen = screens[0]
        screen_rect = screen.geometry()
        self.setGeometry(screen_rect)
        self.screen_offset = (screen_rect.left(), screen_rect.top())
        self.rect_start = QtCore.QPoint(200, 200)
        self.rect_end = QtCore.QPoint(600, 600)
        self.dragging = False
        self.offset = None
        self.setMouseTracking(True)
        self.crop_rect = QtCore.QRect(self.rect_start, self.rect_end)
        self.adjust_enabled = True
        self.output_dir = os.path.abspath("projection_crops")
        os.makedirs(self.output_dir, exist_ok=True)

        self.toolbar = Toolbar(self)
        self.toolbar.move(screen_rect.left() + 60, screen_rect.top() + 60)

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setOpacity(0.4)
        painter.fillRect(self.rect(), QtGui.QColor(0, 0, 0))
        painter.setOpacity(1.0)
        painter.setPen(QtGui.QPen(QtCore.Qt.red, 3))
        painter.drawRect(self.crop_rect)

    def mousePressEvent(self, event):
        if not self.adjust_enabled:
            return
        if self.crop_rect.contains(event.pos()):
            self.dragging = True
            self.offset = event.pos() - self.crop_rect.topLeft()
        else:
            self.crop_rect.setTopLeft(event.pos())
            self.crop_rect.setBottomRight(event.pos())
            self.dragging = True
            self.offset = None

    def mouseMoveEvent(self, event):
        if not self.adjust_enabled:
            return
        if self.dragging:
            if self.offset:
                diff = event.pos() - self.crop_rect.topLeft() - self.offset
                self.crop_rect.translate(diff)
            else:
                self.crop_rect.setBottomRight(event.pos())
            self.update()

    def mouseReleaseEvent(self, event):
        if not self.adjust_enabled:
            return
        self.dragging = False
        self.offset = None

    def toggle_adjustment(self):
        self.adjust_enabled = not self.adjust_enabled
        if self.adjust_enabled:
            self.toolbar.adjust_btn.setText("Adjust Selection: ON")
            self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, False)
            set_window_click_through(self.winId(), enable=False)
        else:
            self.toolbar.adjust_btn.setText("Adjust Selection: OFF")
            self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)
            set_window_click_through(self.winId(), enable=True)

    def choose_folder(self):
        Tk().withdraw()
        folder = filedialog.askdirectory(title="Choose output folder")
        if folder:
            self.output_dir = folder

    def capture_and_crop(self):
        self.hide()
        self.toolbar.hide()
        QtWidgets.QApplication.processEvents()
        time.sleep(0.15)
        rect = self.crop_rect.getRect()
        x, y, w, h = rect
        offset_x, offset_y = self.screen_offset
        if w <= 0 or h <= 0:
            QtWidgets.QMessageBox.warning(self.toolbar, "Error", "Invalid selection size!")
            self.showFullScreen()
            self.toolbar.show()
            return

        # Add timestamp for unique naming
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        base_name = f"capture_{timestamp}"

        # Use mss for capture
        img = grab_screen_bbox((x + offset_x, y + offset_y, x + offset_x + w, y + offset_y + h))
        img_np = np.array(img)
        img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)

        rows = 5  # Change to however many horizontal splits you want
        height, width = img_bgr.shape[:2]
        row_height = height // rows
        img_count = 0

        for row in range(rows):
            y1 = row * row_height
            y2 = (row + 1) * row_height if row < rows - 1 else height
            row_img = img_bgr[y1:y2, 0:width]

            # Projection-based vertical splitting
            gray = cv2.cvtColor(row_img, cv2.COLOR_BGR2GRAY)
            vertical_sum = np.sum(gray, axis=0)
            threshold = np.percentile(vertical_sum, 15)
            border_indices = np.where(vertical_sum < threshold)[0]

            splits = []
            last = -100
            for idx in border_indices:
                if idx - last > 10:
                    splits.append(idx)
                last = idx
            splits = [0] + splits + [row_img.shape[1]]

            for i in range(len(splits) - 1):
                left = splits[i]
                right = splits[i+1]
                if right - left > 50:
                    crop = row_img[:, left:right]
                    crop_rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
                    pil_img = Image.fromarray(crop_rgb)
                    if pil_img.mode == 'RGBA':
                        pil_img = pil_img.convert('RGB')
                    pil_img.save(os.path.join(self.output_dir, f"{base_name}_r{row}_c{img_count:02d}.jpg"))
                    img_count += 1

        QtWidgets.QMessageBox.information(self.toolbar, "Done!", f"Cropped {img_count} images to\n{self.output_dir}")
        self.showFullScreen()
        self.toolbar.show()

    def closeEvent(self, event):
        self.toolbar.close()
        event.accept()

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    overlay = CropOverlay()
    overlay.showFullScreen()
    overlay.toolbar.show()
    sys.exit(app.exec_())