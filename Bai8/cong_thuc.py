"""Nghiệp vụ tính giá khuyến mãi bằng công thức hậu tố."""
from dataclasses import dataclass
from timeit import timeit


@dataclass
class Shop:
    """Cửa hàng mẫu có ba sản phẩm và công thức giá gốc."""
    products: tuple = (("SP01", "Áo thun", 250_000), ("SP02", "Quần jean", 480_000), ("SP03", "Mũ lưỡi trai", 120_000))
    formula: str = "gia"


OPERATORS = {"+", "-", "*", "/"}
INVALID = "Invalid expression"
DIVIDE_BY_ZERO = "Division by zero"


def to_tokens(formula):
    """Tách biểu thức thành token theo khoảng trắng."""
    if not isinstance(formula, str):
        raise ValueError(INVALID)
    return formula.split()


def money(amount):
    """Định dạng tiền với dấu chấm phân cách hàng nghìn."""
    return f"{amount:,}".replace(",", ".")


def _operand(token, gia):
    """Đổi token thành số nguyên không âm hoặc báo biểu thức sai."""
    if token == "gia":
        return gia
    if token.isdecimal():
        return int(token)
    raise ValueError(INVALID)


def _calculate(left, right, operator):
    """Tính một phép toán, giữ đúng thứ tự toán hạng."""
    if operator == "+":
        return left + right
    if operator == "-":
        return left - right
    if operator == "*":
        return left * right
    if right == 0:
        raise ValueError(DIVIDE_BY_ZERO)
    return left // right


def eval_v1(formula, gia):
    """Giải pháp 1: rút gọn tại toán tử đầu tiên, O(n²) thời gian."""
    tokens = to_tokens(formula)
    if not tokens:
        raise ValueError(INVALID)
    while True:
        operator_index = -1
        for index, token in enumerate(tokens):
            if token in OPERATORS:
                operator_index = index
                break
            _operand(token, gia)
        if operator_index == -1:
            if len(tokens) != 1:
                raise ValueError(INVALID)
            return _operand(tokens[0], gia)
        if operator_index < 2:
            raise ValueError(INVALID)
        left = _operand(tokens[operator_index - 2], gia)
        right = _operand(tokens[operator_index - 1], gia)
        result = _calculate(left, right, tokens[operator_index])
        tokens[operator_index - 2:operator_index + 1] = [str(result)]


def eval_v2(formula, gia):
    """Giải pháp 2: duyệt một lượt bằng ngăn xếp, O(n) thời gian."""
    tokens = to_tokens(formula)
    if not tokens:
        raise ValueError(INVALID)
    stack = []
    for token in tokens:
        if token in OPERATORS:
            if len(stack) < 2:
                raise ValueError(INVALID)
            right = stack.pop()
            left = stack.pop()
            stack.append(_calculate(left, right, token))
        else:
            stack.append(_operand(token, gia))
    if len(stack) != 1:
        raise ValueError(INVALID)
    return stack[0]


def apply(formula, gia, evaluator=eval_v2):
    """Áp dụng công thức cho một giá gốc bằng bộ giải được chọn."""
    return evaluator(formula, gia)


def benchmark(sizes=(1000, 2000, 4000)):
    """Đo thời gian hai bộ giải với n phép cộng, trả mili giây."""
    rows = []
    for n in sizes:
        formula = "gia " + " ".join("1 +" for _ in range(n))
        gia = 1000
        ms_v1 = timeit(lambda: eval_v1(formula, gia), number=1) * 1000
        ms_v2 = timeit(lambda: eval_v2(formula, gia), number=1) * 1000
        rows.append((n, ms_v1, ms_v2))
    return rows
