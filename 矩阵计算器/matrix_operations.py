import sympy as sp


def perform_op(op_type, matrices, targets):
    try:
        A = matrices[targets[0]]
        if op_type == "add":
            return A + matrices[targets[1]]
        elif op_type == "mul":
            return A * matrices[targets[1]]
        elif op_type == "inv":
            return A.inv()
        elif op_type == "trans":
            return A.T
    except Exception as e:
        return str(e)
