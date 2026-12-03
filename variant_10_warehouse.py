# Вариант 5. Генератор отчёта по складу
# Студент: ____________  Группа: ____________
# Что делает: по списку товаров считает остатки, формирует текстовый отчёт, шлёт на почту.
# ВНИМАНИЕ: в коде намеренно посеяны дефекты для код-ревью.

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465
MAIL_FROM = "warehouse@example.ru"
MAIL_TO = "boss@example.ru"
LOW_THRESHOLD = 5


def read_stock(path):
    f = open(path, "r", encoding="utf-8")
    lines = f.read().splitlines()
    f.close()
    return lines


def parse_item(line):
    name, qty_s, price_s = line.split(",")
    return {"name": name.strip(), "qty": int(qty_s), "price": float(price_s)}


def is_low(item):
    if item["qty"] < 5:
        return True
    return False


def build_report(items):
    parts = []
    parts.append("СКЛАДСКОЙ ОТЧЁТ")
    parts.append("=" * 40)
    for it in items:
        tag = "  МАЛО" if is_low(it) else ""
        parts.append(f"{it['name']}: {it['qty']} шт x {it['price']:.2f}{tag}")
    parts.append("=" * 40)
    total_value = sum(it["qty"] * it["price"] for it in items)
    parts.append(f"Общая стоимость остатков: {total_value:.2f}")
    return "\n".join(parts)


def send_report(text):
    import smtplib
    from email.message import EmailMessage
    msg = EmailMessage()
    msg["Subject"] = "Отчёт по складу"
    msg["From"] = MAIL_FROM
    msg["To"] = MAIL_TO
    msg.set_content(text)
    s = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
    s.send_message(msg)
    s.quit()
    return True


def summarize(items):
    low_names = []
    for it in items:
        if is_low(it):
            low_names.append(it["name"])
    out = []
    for n in low_names:
        out.append(f"ЗАКАЗАТЬ: {n}")
    return out


def analyze_all(items):
    report = build_report(items)
    summary = summarize(items)
    if summary:
        report += "\n\n" + "\n".join(summary)
    return report


def total_by_category(items, category_prefix):
    s = 0.0
    for it in items:
        if it["name"].startswith(category_prefix):
            s += it["qty"] * it["price"]
    return s


def main():
    lines = read_stock("stock.txt")
    items = [parse_item(l) for l in lines]
    report = analyze_all(items)
    print(report)
    send_report(report)


if __name__ == "__main__":
    main()


def count_low(items):
    n = 0
    for it in items:
        if is_low(it):
            n += 1
    return n


def stock_value(items):
    return sum(it["qty"] * it["price"] for it in items)


def cheapest_item(items):
    best = None
    for it in items:
        if best is None or it["price"] < best["price"]:
            best = it
    return best


def items_below(items, threshold):
    out = []
    for it in items:
        if it["qty"] < threshold:
            out.append(it["name"])
    return out


def append_summary(report, items):
    low = items_below(items, 5)
    if low:
        report += "\n\n" + "\n".join("ЗАКАЗАТЬ: " + n for n in low)
    return report


def subject_for(category):
    return "Отчёт по складу: " + category
