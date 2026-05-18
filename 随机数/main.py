import sys
import random
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QLineEdit,
                             QTabWidget, QMessageBox, QFrame)
from PyQt6.QtCore import (Qt, QRectF, QPropertyAnimation, pyqtProperty,
                          QEasingCurve, QParallelAnimationGroup)
from PyQt6.QtGui import QPainter, QColor, QPen, QFont, QBrush


# ============================================================
#  1. 逻辑引擎 (纯逻辑，不依赖 GUI)
# ============================================================
class GeneratorEngine:
    """随机数生成核心逻辑，与界面完全解耦。"""

    @staticmethod
    def gen_int(start, end):
        return random.randint(min(start, end), max(start, end))

    @staticmethod
    def gen_float(start, end, precision=2):
        return round(random.uniform(start, end), precision)

    @staticmethod
    def gen_complex(re_range, im_range, precision=2):
        re = random.uniform(re_range[0], re_range[1])
        im = random.uniform(im_range[0], im_range[1])
        return complex(round(re, precision), round(im, precision))


# ============================================================
#  2. 核心绘图画布 (QPainter 渲染，支持动画与悬停提示)
# ============================================================
class GameCanvas(QFrame):
    """数字炸弹的视觉画布，负责整数的线段与复数的矩形绘制。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 400)
        self.setStyleSheet(
            "background-color: #ffffff; border: 2px solid #dcdde1; border-radius: 10px;"
        )
        self.setMouseTracking(True)

        self.mode = "INT"                     # "INT" | "COMPLEX"
        self.target = 0
        self._min_re, self._max_re = -100.0, 100.0
        self._min_im, self._max_im = -100.0, 100.0
        self._v_min_re, self._v_max_re = -100.0, 100.0   # 动画插值用
        self._v_min_im, self._v_max_im = -100.0, 100.0

        self.is_running = False
        self.hover_pos = None
        self.hover_val = None

    # -- 动画属性 -------------------------------------------------------
    @pyqtProperty(float)
    def v_min_re(self):
        return self._v_min_re

    @v_min_re.setter
    def v_min_re(self, v):
        self._v_min_re = v
        self.update()

    @pyqtProperty(float)
    def v_max_re(self):
        return self._v_max_re

    @v_max_re.setter
    def v_max_re(self, v):
        self._v_max_re = v
        self.update()

    @pyqtProperty(float)
    def v_min_im(self):
        return self._v_min_im

    @v_min_im.setter
    def v_min_im(self, v):
        self._v_min_im = v
        self.update()

    @pyqtProperty(float)
    def v_max_im(self):
        return self._v_max_im

    @v_max_im.setter
    def v_max_im(self, v):
        self._v_max_im = v
        self.update()

    # -- 公共接口 -------------------------------------------------------
    def update_range(self, n_min_re, n_max_re, n_min_im, n_max_im):
        """更新逻辑边界，带动画过渡。"""
        self._min_re, self._max_re = n_min_re, n_max_re
        self._min_im, self._max_im = n_min_im, n_max_im

        group = QParallelAnimationGroup(self)
        for prop, val in [
            ("v_min_re", n_min_re),
            ("v_max_re", n_max_re),
            ("v_min_im", n_min_im),
            ("v_max_im", n_max_im),
        ]:
            anim = QPropertyAnimation(self, prop.encode())
            anim.setDuration(700)
            anim.setEndValue(float(val))
            anim.setEasingCurve(QEasingCurve.Type.OutExpo)
            group.addAnimation(anim)
        group.start()

    # -- 绘图 -----------------------------------------------------------
    def paintEvent(self, event):
        if not self.is_running:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        padding = 60.0
        w = float(self.width() - 2 * padding)
        h = float(self.height() - 2 * padding)

        # 坐标映射
        def to_px_x(val):
            r = self._v_max_re - self._v_min_re
            return padding + (float(val) - self._v_min_re) / r * w if r != 0 else padding

        def to_px_y(val):
            r = self._v_max_im - self._v_min_im
            return (padding + h) - (float(val) - self._v_min_im) / r * h if r != 0 else padding

        # 背景网格
        painter.setPen(QPen(QColor(240, 240, 240), 1))
        view_w = self._v_max_re - self._v_min_re
        step = 20 if view_w > 100 else (10 if view_w > 20 else 2)
        step = max(step, 1)
        start = int(self._v_min_re // step * step)
        end = int(self._v_max_re // step * step + step)
        for val in range(start, end, int(step)):
            px = to_px_x(val)
            if padding <= px <= padding + w:
                painter.drawLine(int(px), int(padding), int(px), int(padding + h))

        if self.mode == "INT":
            # 线段
            y_mid = self.height() / 2.0
            x_start, x_end = to_px_x(self._min_re), to_px_x(self._max_re)

            painter.setPen(QPen(QColor("#ecf0f1"), 10, style=Qt.PenStyle.SolidLine,
                                cap=Qt.PenCapStyle.RoundCap))
            painter.drawLine(int(padding), int(y_mid), int(padding + w), int(y_mid))

            painter.setPen(QPen(QColor("#3498db"), 10, style=Qt.PenStyle.SolidLine,
                                cap=Qt.PenCapStyle.RoundCap))
            painter.drawLine(int(x_start), int(y_mid), int(x_end), int(y_mid))

            painter.setPen(QPen(QColor("#2c3e50")))
            painter.setFont(QFont("Arial", 10, QFont.Weight.Bold))
            painter.drawText(int(x_start) - 20, int(y_mid + 30), str(int(self._min_re)))
            painter.drawText(int(x_end) - 10, int(y_mid + 30), str(int(self._max_re)))

        elif self.mode == "COMPLEX":
            # 矩形
            x1, x2 = to_px_x(self._min_re), to_px_x(self._max_re)
            y1, y2 = to_px_y(self._min_im), to_px_y(self._max_im)
            rect = QRectF(x1, y2, x2 - x1, y1 - y2)

            painter.setPen(QPen(QColor("#e74c3c"), 2))
            painter.setBrush(QBrush(QColor(231, 76, 60, 60)))
            painter.drawRect(rect)

            painter.setPen(QPen(QColor("#c0392b")))
            painter.drawText(int(x1) - 40, int(rect.center().y()), str(int(self._min_re)))
            painter.drawText(int(x2) + 5, int(rect.center().y()), str(int(self._max_re)))
            painter.drawText(int(rect.center().x()), int(y2) - 10, f"{int(self._max_im)}i")
            painter.drawText(int(rect.center().x()), int(y1) + 20, f"{int(self._min_im)}i")

        # 悬停气泡
        if self.hover_pos and self.hover_val:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(44, 62, 80, 220))
            tw = painter.fontMetrics().boundingRect(self.hover_val).width()
            bubble = QRectF(self.hover_pos.x() + 15, self.hover_pos.y() - 35, tw + 15, 25)
            painter.drawRoundedRect(bubble, 5, 5)
            painter.setPen(Qt.GlobalColor.white)
            painter.drawText(bubble, Qt.AlignmentFlag.AlignCenter, self.hover_val)

    def mouseMoveEvent(self, event):
        if not self.is_running:
            return
        self.hover_pos = event.position()
        padding = 60.0
        w = float(self.width() - 2 * padding)
        h = float(self.height() - 2 * padding)
        lx = self._v_min_re + ((self.hover_pos.x() - padding) / w) * (
            self._v_max_re - self._v_min_re
        )
        ly = self._v_min_im + ((padding + h - self.hover_pos.y()) / h) * (
            self._v_max_im - self._v_min_im
        )
        if self.mode == "INT":
            self.hover_val = str(int(round(lx)))
        else:
            self.hover_val = f"{int(round(lx))}, {int(round(ly))}i"
        self.update()


# ============================================================
#  3. 数字炸弹游戏容器
# ============================================================
class DigitBombWidget(QWidget):
    """数字炸弹游戏：整数模式（线段）/ 复数模式（矩形点击）。"""

    def __init__(self):
        super().__init__()
        self.guess_count = 0
        self.canvas = GameCanvas()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # 范围输入
        range_layout = QHBoxLayout()
        self.min_in = QLineEdit("-100")
        self.max_in = QLineEdit("100")
        for inp in (self.min_in, self.max_in):
            inp.setFixedWidth(50)
            inp.setAlignment(Qt.AlignmentFlag.AlignCenter)

        range_layout.addStretch()
        range_layout.addWidget(QLabel("范围:"))
        range_layout.addWidget(self.min_in)
        range_layout.addWidget(QLabel("~"))
        range_layout.addWidget(self.max_in)
        range_layout.addStretch()

        # 状态
        self.status_label = QLabel("设置范围后选择模式开始")
        self.status_label.setStyleSheet(
            "color: #2c3e50; font-weight: bold; font-size: 14px;"
        )
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.count_label = QLabel("已猜次数: 0")
        self.count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 按钮
        btns = QHBoxLayout()
        b1 = QPushButton("模式: 整数")
        b2 = QPushButton("模式: 复数")
        for b in (b1, b2):
            b.setFixedHeight(35)
            b.setStyleSheet(
                "background: #2ecc71; color: white; border-radius: 5px; font-weight: bold;"
            )
            btns.addWidget(b)
        b1.clicked.connect(lambda: self.start_game("INT"))
        b2.clicked.connect(lambda: self.start_game("COMPLEX"))

        layout.addLayout(range_layout)
        layout.addWidget(self.status_label)
        layout.addWidget(self.count_label)
        layout.addLayout(btns)
        layout.addWidget(self.canvas)

    def start_game(self, mode):
        try:
            low, high = float(self.min_in.text()), float(self.max_in.text())
            if low >= high:
                raise ValueError
        except ValueError:
            QMessageBox.critical(self, "错误", "请设置正确的范围（最小 < 最大）")
            return

        self.guess_count = 0
        self.count_label.setText("已猜次数: 0")

        self.canvas.mode = mode
        self.canvas.is_running = True
        rng = [low, high, low, high]
        self.canvas._min_re, self.canvas._max_re = low, high
        self.canvas._min_im, self.canvas._max_im = low, high
        self.canvas._v_min_re, self.canvas._v_max_re = low, high
        self.canvas._v_min_im, self.canvas._v_max_im = low, high

        if mode == "INT":
            self.canvas.target = random.randint(int(low), int(high))
        else:
            self.canvas.target = complex(
                random.randint(int(low), int(high)),
                random.randint(int(low), int(high)),
            )

        self.status_label.setText("游戏开始！点击画布进行猜测")
        self.canvas.update()

    # -- 鼠标点击：猜测 / 收缩边界 -------------------------------------
    def mousePressEvent(self, event):
        if not self.canvas.is_running:
            return

        lp = self.canvas.mapFrom(self, event.pos())
        if not self.canvas.rect().contains(lp):
            return

        self.guess_count += 1
        self.count_label.setText(f"已猜次数: {self.guess_count}")

        padding = 60.0
        w = float(self.canvas.width() - 2 * padding)
        h = float(self.canvas.height() - 2 * padding)
        v = self.canvas

        click_re = round(
            v._v_min_re
            + ((lp.x() - padding) / w) * (v._v_max_re - v._v_min_re)
        )
        click_im = round(
            v._v_min_im
            + ((padding + h - lp.y()) / h) * (v._v_max_im - v._v_min_im)
        )

        n_re_min, n_re_max = v._min_re, v._max_re
        n_im_min, n_im_max = v._min_im, v._max_im

        if v.mode == "INT":
            if click_re == v.target:
                QMessageBox.warning(
                    self, "BOOM!",
                    f"点中了！炸弹是: {int(v.target)}\n总猜测次数: {self.guess_count}"
                )
                self.start_game("INT")
                return
            if click_re < v.target:
                n_re_min = click_re + 1
            else:
                n_re_max = click_re - 1
            if n_re_min == n_re_max:
                v.update_range(n_re_min, n_re_max, n_im_min, n_im_max)
                QMessageBox.critical(
                    self, "绝杀!",
                    f"只剩数字 {int(n_re_min)} 了！\n下一位玩家必炸！"
                )
                self.start_game("INT")
                return
        else:
            if click_re == v.target.real and click_im == v.target.imag:
                QMessageBox.warning(
                    self, "BOOM!",
                    f"命中炸弹: {int(v.target.real)}+{int(v.target.imag)}i\n"
                    f"总次数: {self.guess_count}"
                )
                self.start_game("COMPLEX")
                return
            if click_re < v.target.real:
                n_re_min = click_re + 1
            elif click_re > v.target.real:
                n_re_max = click_re - 1
            if click_im < v.target.imag:
                n_im_min = click_im + 1
            elif click_im > v.target.imag:
                n_im_max = click_im - 1

            if n_re_min == n_re_max and n_im_min == n_im_max:
                v.update_range(n_re_min, n_re_max, n_im_min, n_im_max)
                QMessageBox.critical(
                    self, "绝杀!",
                    f"坐标 {int(n_re_min)}+{int(n_im_min)}i 已被锁死！"
                )
                self.start_game("COMPLEX")
                return

        v.update_range(n_re_min, n_re_max, n_im_min, n_im_max)


# ============================================================
#  4. 主窗口
# ============================================================
class MainWindow(QMainWindow):
    """主窗口：选项卡式界面，随机数生成器 + 数字炸弹游戏。"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("高级随机数助手")
        self.resize(600, 850)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.init_generator_tab()
        self.tabs.addTab(DigitBombWidget(), "数字炸弹小游戏")

    def init_generator_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        self.res_label = QLabel("READY")
        self.res_label.setStyleSheet(
            "font-size: 32px; color: #2980b9; background: #f8f9fa;"
            " border-radius: 10px; padding: 30px;"
        )
        self.res_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        inputs = QHBoxLayout()
        self.low_in = QLineEdit("-100")
        self.high_in = QLineEdit("100")
        self.prec_in = QLineEdit("2")
        inputs.addWidget(QLabel("最小:"))
        inputs.addWidget(self.low_in)
        inputs.addWidget(QLabel("最大:"))
        inputs.addWidget(self.high_in)
        inputs.addWidget(QLabel("小数:"))
        inputs.addWidget(self.prec_in)

        btn_box = QHBoxLayout()
        b_int = QPushButton("生成整数")
        b_float = QPushButton("生成小数")
        b_comp = QPushButton("生成复数")
        for b in (b_int, b_float, b_comp):
            b.setStyleSheet(
                "background: #3498db; color: white; padding: 10px;"
                " font-weight: bold; border-radius: 5px;"
            )
            btn_box.addWidget(b)

        b_int.clicked.connect(lambda: self.generate("INT"))
        b_float.clicked.connect(lambda: self.generate("FLOAT"))
        b_comp.clicked.connect(lambda: self.generate("COMPLEX"))

        layout.addStretch()
        layout.addWidget(self.res_label)
        layout.addLayout(inputs)
        layout.addLayout(btn_box)
        layout.addStretch()

        self.tabs.addTab(widget, "随机数生成器")

    def generate(self, mode):
        try:
            low = float(self.low_in.text())
            high = float(self.high_in.text())
            prec = int(self.prec_in.text())
            engine = GeneratorEngine()
            if mode == "INT":
                res = engine.gen_int(int(low), int(high))
            elif mode == "FLOAT":
                res = engine.gen_float(low, high, prec)
            else:
                res = engine.gen_complex((low, high), (low, high), prec)
            self.res_label.setText(str(res).replace("(", "").replace(")", ""))
        except Exception:
            QMessageBox.critical(self, "错误", "输入格式不正确")


# ============================================================
#  入口
# ============================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
