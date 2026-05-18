import sys
from PyQt6.QtWidgets import *
import sympy as sp


class MatrixDefineDialog(QDialog):
    def __init__(self, parent=None, initial_name="A"):
        super().__init__(parent)
        self.setWindowTitle(f"定义矩阵 - {initial_name}")
        self.resize(500, 450)
        layout = QVBoxLayout(self)

        top = QHBoxLayout()
        self.name_input = QLineEdit(initial_name)
        self.rows = QSpinBox()
        self.rows.setRange(1, 20)
        self.rows.setValue(3)
        self.cols = QSpinBox()
        self.cols.setRange(1, 20)
        self.cols.setValue(3)
        top.addWidget(QLabel("名称:"))
        top.addWidget(self.name_input)
        top.addWidget(QLabel("行:"))
        top.addWidget(self.rows)
        top.addWidget(QLabel("列:"))
        top.addWidget(self.cols)

        btn_resize = QPushButton("调整网格")
        btn_resize.clicked.connect(self.update_grid)
        top.addWidget(btn_resize)
        layout.addLayout(top)

        self.table = QTableWidget(3, 3)
        layout.addWidget(self.table)

        tool_layout = QHBoxLayout()
        btn_identity = QPushButton("设为单位矩阵")
        btn_identity.clicked.connect(self.make_identity)
        tool_layout.addWidget(btn_identity)
        layout.addLayout(tool_layout)

        self.btn_save = QPushButton("确认并保存 (未填写处自动补0)")
        self.btn_save.clicked.connect(self.accept)
        self.btn_save.setStyleSheet(
            "background-color: #27ae60; color: white; font-weight: bold;"
        )
        layout.addWidget(self.btn_save)

    def update_grid(self):
        self.table.setRowCount(self.rows.value())
        self.table.setColumnCount(self.cols.value())

    def make_identity(self):
        r, c = self.rows.value(), self.cols.value()
        self.table.setRowCount(r)
        self.table.setColumnCount(c)
        for i in range(r):
            for j in range(c):
                self.table.setItem(
                    i, j, QTableWidgetItem("1" if i == j else "0")
                )

    def get_data(self):
        name = self.name_input.text().strip() or "M"
        data = []
        for i in range(self.table.rowCount()):
            row = []
            for j in range(self.table.columnCount()):
                item = self.table.item(i, j)
                if item is None or not item.text().strip():
                    val = sp.Integer(0)
                else:
                    try:
                        val = sp.sympify(item.text().strip())
                    except Exception:
                        val = sp.Integer(0)
                row.append(val)
            data.append(row)
        return name, sp.Matrix(data)
