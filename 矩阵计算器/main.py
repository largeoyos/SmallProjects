import sys
from PyQt6.QtWidgets import *
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt
import sympy as sp
from matrix_manager import MatrixDefineDialog
import matrix_operations as ops
import matrix_decompositions as decomp
from latex_renderer import sympy_to_pixmap


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Matrix Lab Pro - 符号/数值双模工作站")
        self.resize(1150, 850)
        self.matrix_store = {}
        self.current_raw_res = None
        self.initUI()

    def initUI(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)

        # --- 左侧：仓库 ---
        left = QVBoxLayout()
        left.addWidget(QLabel("<b>矩阵仓库 (悬浮预览)</b>"))
        self.var_list = QListWidget()
        self.var_list.setMouseTracking(True)
        self.var_list.itemEntered.connect(self.show_preview)
        left.addWidget(self.var_list)

        btn_new = QPushButton("+ 定义新矩阵")
        btn_new.clicked.connect(self.add_matrix)
        btn_new.setStyleSheet("padding: 10px; font-weight: bold;")
        left.addWidget(btn_new)
        layout.addLayout(left, 1)

        # --- 右侧：主界面 ---
        right = QVBoxLayout()

        # 输出模式
        mode_box = QGroupBox("显示偏好")
        mode_layout = QHBoxLayout()
        self.radio_exact = QRadioButton("精确解 (符号 & 分数)")
        self.radio_approx = QRadioButton("近似解 (π/e带入数值, 变量化简)")
        self.radio_exact.setChecked(True)
        self.radio_exact.toggled.connect(self.refresh_display)
        self.radio_approx.toggled.connect(self.refresh_display)
        mode_layout.addWidget(self.radio_exact)
        mode_layout.addWidget(self.radio_approx)
        mode_box.setLayout(mode_layout)
        right.addWidget(mode_box)

        # 运算操作
        op_box = QGroupBox("核心运算")
        grid = QGridLayout()
        self.cb_a = QComboBox()
        self.cb_b = QComboBox()
        grid.addWidget(QLabel("选择 A:"), 0, 0)
        grid.addWidget(self.cb_a, 0, 1)
        grid.addWidget(QLabel("选择 B:"), 1, 0)
        grid.addWidget(self.cb_b, 1, 1)

        btn_configs = [
            ("A + B", "add"),
            ("A × B", "mul"),
            ("逆 A⁻¹", "inv"),
            ("转置 Aᵀ", "trans"),
        ]
        for i, (txt, cmd) in enumerate(btn_configs):
            b = QPushButton(txt)
            b.clicked.connect(lambda ch, c=cmd: self.do_op(c))
            grid.addWidget(b, i // 2, i % 2 + 2)
        op_box.setLayout(grid)
        right.addWidget(op_box)

        # 分解操作
        dec_box = QGroupBox("矩阵分解 (针对 A)")
        dec_layout = QHBoxLayout()
        for m in ["LU", "QR", "EIGEN", "SVD", "CONGRUENT"]:
            b = QPushButton(m)
            b.clicked.connect(lambda ch, mm=m: self.do_dec(mm))
            dec_layout.addWidget(b)
        dec_box.setLayout(dec_layout)
        right.addWidget(dec_box)

        # LaTeX 结果显示区域
        self.res_scroll = QScrollArea()
        self.res_scroll.setWidgetResizable(True)
        self.res_scroll.setStyleSheet(
            "background-color: white; border: 1px solid #ccc;"
        )
        self.res_label = QLabel()
        self.res_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.res_scroll.setWidget(self.res_label)

        right.addWidget(QLabel("计算结果 (LaTeX 渲染):"))
        right.addWidget(self.res_scroll)

        # 保存结果
        save_layout = QHBoxLayout()
        self.save_name = QLineEdit("ANS")
        btn_save = QPushButton("存入仓库")
        btn_save.clicked.connect(self.save_result)
        save_layout.addWidget(QLabel("保存当前结果为:"))
        save_layout.addWidget(self.save_name)
        save_layout.addWidget(btn_save)
        right.addLayout(save_layout)

        layout.addLayout(right, 3)

    def process_val(self, val):
        if self.radio_approx.isChecked():
            return sp.simplify(val).evalf(n=6)
        return val

    def refresh_display(self):
        if self.current_raw_res is None:
            return

        if isinstance(self.current_raw_res, str):
            self.res_label.setText(f"提示/错误: {self.current_raw_res}")
            return

        if isinstance(self.current_raw_res, dict):
            display_data = {}
            for k, v in self.current_raw_res.items():
                if hasattr(v, "applyfunc"):
                    display_data[k] = v.applyfunc(self.process_val)
                else:
                    display_data[k] = v
        elif hasattr(self.current_raw_res, "applyfunc"):
            display_data = self.current_raw_res.applyfunc(self.process_val)
        else:
            self.res_label.setText(str(self.current_raw_res))
            return

        pixmap = sympy_to_pixmap(display_data)
        if pixmap:
            self.res_label.setPixmap(pixmap)

    def show_preview(self, item):
        name = item.text()
        m = self.matrix_store.get(name)
        if m is not None:
            item.setToolTip(f"矩阵 [{name}] 内容:\n{sp.pretty(m, use_unicode=True)}")

    def add_matrix(self):
        suggested = (
            chr(65 + len(self.matrix_store))
            if len(self.matrix_store) < 26
            else f"M{len(self.matrix_store)}"
        )
        diag = MatrixDefineDialog(self, suggested)
        if diag.exec():
            name, m = diag.get_data()
            self.matrix_store[name] = m
            if name not in [
                self.var_list.item(i).text() for i in range(self.var_list.count())
            ]:
                self.var_list.addItem(name)
                self.cb_a.addItem(name)
                self.cb_b.addItem(name)
            self.current_raw_res = m
            self.refresh_display()

    def do_op(self, cmd):
        a = self.cb_a.currentText()
        b = self.cb_b.currentText()
        if not a:
            return
        res = ops.perform_op(cmd, self.matrix_store, [a, b])
        if isinstance(res, sp.Matrix):
            self.current_raw_res = res
            self.refresh_display()
        else:
            self.res_label.setText(f"错误: {res}")

    def do_dec(self, mode):
        a = self.cb_a.currentText()
        if not a:
            return
        res = decomp.decompose(mode, self.matrix_store[a])
        self.current_raw_res = res
        self.refresh_display()

    def save_result(self):
        name = self.save_name.text().strip()
        if not name or not isinstance(self.current_raw_res, sp.Matrix):
            QMessageBox.warning(self, "提示", "请确保结果是单个矩阵且变量名有效")
            return
        self.matrix_store[name] = self.current_raw_res
        if name not in [
            self.var_list.item(i).text() for i in range(self.var_list.count())
        ]:
            self.var_list.addItem(name)
            self.cb_a.addItem(name)
            self.cb_b.addItem(name)
        QMessageBox.information(self, "成功", f"矩阵 {name} 已存入仓库")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
