import matplotlib.pyplot as plt
from io import BytesIO
from PyQt6.QtGui import QPixmap, QImage
import sympy as sp


def sympy_to_pixmap(sympy_obj, fontsize=14, dpi=150):
    """将 SymPy 对象或字典转换为 PyQt6 的 QPixmap (LaTeX 风格)"""
    try:
        if isinstance(sympy_obj, dict):
            latex_lines = []
            for k, v in sympy_obj.items():
                latex_lines.append(f"{k} = {sp.latex(v)}")
            latex_str = r"\quad ".join(latex_lines)
        else:
            latex_str = sp.latex(sympy_obj)

        fig = plt.figure(figsize=(0.1, 0.1))
        fig.text(0.5, 0.5, f"${latex_str}$",
                 fontsize=fontsize, ha='center', va='center')

        buf = BytesIO()
        fig.savefig(buf, format='png', dpi=dpi,
                    bbox_inches='tight', pad_inches=0.2, transparent=True)
        plt.close(fig)

        buf.seek(0)
        qimg = QImage.fromData(buf.getvalue())
        return QPixmap.fromImage(qimg)
    except Exception as e:
        print(f"LaTeX 渲染失败: {e}")
        return None
