import sympy as sp


def decompose(mode, M):
    try:
        if mode == "LU":
            L, U, _ = M.LUdecomposition()
            return {"L": L, "U": U}
        elif mode == "QR":
            Q, R = M.QRdecomposition()
            return {"Q": Q, "R": R}
        elif mode == "EIGEN":
            P, D = M.diagonalize()
            return {"P": P, "D (Eigenvalues)": D}
        elif mode == "SVD":
            U, S, V = M.singular_value_decomposition()
            return {"U": U, "S": S, "V": V}
        elif mode == "CONGRUENT":
            if not M.is_symmetric():
                return "错误：合同标准型分解（LDL）仅适用于对称矩阵。"
            try:
                L, D = M.LDLdecomposition()
                return {"L (下三角)": L, "D (对角型)": D}
            except AttributeError:
                return "当前 SymPy 版本不支持 LDLdecomposition，请尝试更新 sympy。"
    except Exception as e:
        return f"分解失败 (可能不满足分解条件): {str(e)}"
