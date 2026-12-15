"""Giao diện dòng lệnh cho công thức khuyến mãi Haravan."""
import sys

from cong_thuc import Shop, apply, benchmark, eval_v1, eval_v2, money, to_tokens


def show_menu():
    """In menu chính."""
    print("\n===== HARAVAN - PROMO FORMULA =====")
    print("1. Show promotion prices")
    print("2. Change formula")
    print("3. Test formula with a price")
    print("4. Compare two solutions")
    print("5. Exit")


def parse_price(text):
    """Chuyển giá nhập thành số nguyên không âm."""
    try:
        value = int(text.strip())
    except (ValueError, AttributeError):
        raise ValueError("Original price must be a non-negative integer") from None
    if value < 0:
        raise ValueError("Original price must be a non-negative integer")
    return value


def main():
    """Chạy menu cho đến khi người dùng chọn thoát."""
    # Tránh lỗi UnicodeEncodeError trên terminal Windows dùng cp1252/cp1258.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    shop = Shop()
    while True:
        show_menu()
        choice = input("Choose an option (1-5): ").strip()
        if choice == "1":
            print(f"Formula: {shop.formula}")
            for code, name, original_price in shop.products:
                try:
                    sale_price = apply(shop.formula, original_price)
                    # Dùng tên ASCII để terminal cp1252 in được tên sản phẩm.
                    display_name = {
                        "Áo thun": "Ao thun",
                        "Quần jean": "Quan jean",
                        "Mũ lưỡi trai": "Mu luoi trai",
                    }.get(name, name)
                    print(f"{code} | {display_name} | {money(original_price)} -> {money(sale_price)}")
                except ValueError as error:
                    print(f"Error: {error}")
        elif choice == "2":
            formula_input = input("Công thức: ")
            try:
                candidate = " ".join(to_tokens(formula_input))
                if not candidate:
                    raise ValueError("Invalid expression")
                for _, _, original_price in shop.products:
                    result = apply(candidate, original_price)
                    if result < 0:
                        raise ValueError("Promotion price cannot be negative")
                shop.formula = candidate
                print(f"Applied: {shop.formula}")
            except ValueError as error:
                print(f"Error: {error}. Keeping the previous formula.")
        elif choice == "3":
            solution = input("Choose solution (1 or 2): ").strip()
            evaluator = {"1": eval_v1, "2": eval_v2}.get(solution)
            if evaluator is None:
                print("Invalid choice. Enter 1 or 2.")
                continue
            formula_input = input("Enter formula: ")
            price_input = input("Enter original price: ")
            try:
                price = parse_price(price_input)
                result = apply(formula_input, price, evaluator)
                print(f"Promotion price: {money(result)}")
            except ValueError as error:
                print(f"Error: {error}")
        elif choice == "4":
            print("n | solution 1 (ms) | solution 2 (ms)")
            for n, ms_v1, ms_v2 in benchmark():
                print(f"{n} | {ms_v1:.1f} | {ms_v2:.1f}")
        elif choice == "5":
            print("Program exited.")
            break
        else:
            print("Invalid choice. Enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
