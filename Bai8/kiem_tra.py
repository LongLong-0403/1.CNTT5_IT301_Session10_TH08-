"""Tự kiểm tra bài Haravan Promo Formula CLI bằng python kiem_tra.py."""
import subprocess
import sys
import threading
from pathlib import Path

from cong_thuc import INVALID, DIVIDE_BY_ZERO, Shop, apply, benchmark, eval_v1, eval_v2, money


def expect_error(function, formula, gia, message):
    """Kiểm tra thông báo lỗi của biểu thức."""
    try:
        function(formula, gia)
    except ValueError as error:
        assert str(error) == message, (formula, str(error), message)
    else:
        raise AssertionError(f"{formula!r} should raise ValueError")


def run_limited(task, seconds, message):
    """Chạy tác vụ có giới hạn thời gian."""
    result, errors = [], []

    def target():
        try:
            result.append(task())
        except BaseException as error:
            errors.append(error)

    worker = threading.Thread(target=target, daemon=True)
    worker.start()
    worker.join(seconds)
    if errors:
        raise errors[0]
    assert result, message
    return result[0]


def check_evaluators():
    """Kiểm tra kết quả và thông báo lỗi của cả hai bộ giải."""
    for evaluator in (eval_v1, eval_v2):
        assert evaluator("5 3 -", 0) == 2
        assert evaluator("10 3 /", 0) == 3
        assert evaluator("gia 3 + 2 * 1 - 4 /", 1000) == 501
        for formula in ("gia +", "1 2", "+", "", "%", "-5"):
            expect_error(evaluator, formula, 1000, INVALID)
        expect_error(evaluator, "1 0 / +", 0, DIVIDE_BY_ZERO)
        expect_error(evaluator, "1 + 0 /", 0, INVALID)


def check_shop():
    """Kiểm tra dữ liệu cửa hàng ban đầu."""
    shop = Shop()
    assert shop.formula == "gia" and len(shop.products) == 3
    assert [apply(shop.formula, row[2]) for row in shop.products] == [250000, 480000, 120000]
    assert money(250000) == "250.000"


def check_long_formula():
    """Giải pháp stack tính công thức có 200.001 phần trong một giây."""
    formula = "gia " + " ".join("1 +" for _ in range(100000))
    assert run_limited(lambda: eval_v2(formula, 1000), 1.0, "eval_v2 exceeded one second") == 101000


def check_benchmark():
    """Đo ba kích thước bắt buộc."""
    rows = benchmark()
    assert [row[0] for row in rows] == [1000, 2000, 4000]
    assert all(row[1] >= 0 and row[2] >= 0 for row in rows)


def check_cli():
    """Chạy main với dữ liệu đúng/sai và dò các thông báo bắt buộc."""
    folder = Path(__file__).resolve().parent
    keys = (
        "1\n"
        "2\ngia 90 * 100 /\n"
        "1\n"
        "2\ngia 999999 -\n"
        "3\n9\n"
        "3\n2\ngia 90 * 100 /\n1000\n"
        "3\n1\ngia\nabc\n"
        "3\n2\ngia +\n100\n"
        "0\n5\n"
    )
    process = subprocess.run(
        [sys.executable, str(folder / "main.py")], input=keys, text=True,
        capture_output=True, cwd=folder, timeout=10
    )
    output = process.stdout
    assert process.returncode == 0, process.stderr
    required = [
        "Formula: gia",
        "SP01 | Ao thun | 250.000 -> 250.000",
        "Applied: gia 90 * 100 /",
        "SP01 | Ao thun | 250.000 -> 225.000",
        "Error: Promotion price cannot be negative. Keeping the previous formula.",
        "Invalid choice. Enter 1 or 2.",
        "Promotion price: 900",
        "Error: Original price must be a non-negative integer",
        "Error: Invalid expression",
        "Invalid choice. Enter a number from 1 to 5.",
        "Program exited.",
    ]
    position = 0
    for message in required:
        found = output.find(message, position)
        assert found >= 0, f"Missing or out-of-order message: {message!r}\n{output}"
        position = found + len(message)


if __name__ == "__main__":
    checks = [check_evaluators, check_shop, check_long_formula, check_benchmark, check_cli]
    for number, check in enumerate(checks, start=1):
        check()
        print(f"Check {number}: PASS")
    print("All checks passed.")
