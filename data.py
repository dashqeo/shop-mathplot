import csv
from io import StringIO
from pathlib import Path


CSV_COLUMNS = [
    "product",
    "sold",
    "returned",
    "resellable",
    "sale_price",
    "purchase_price",
]


# Заголовки ранее сохранённых CSV переводим в текущие имена.
PREVIOUS_COLUMNS = {
    "sold_quantity": "sold",
    "returned_quantity": "returned",
    "resellable_returns": "resellable",
    "sale_price_rub": "sale_price",
    "purchase_price_rub": "purchase_price",
}


def check_header(header: list) -> None:
    if len(header) != len(set(header)):
        raise ValueError("В заголовке CSV есть повторяющиеся столбцы.")

    for column in CSV_COLUMNS:
        if column not in header:
            raise ValueError(f"Неверные столбцы CSV. Не хватает столбца «{column}».")
    for column in header:
        if column not in CSV_COLUMNS:
            raise ValueError(f"Неверные столбцы CSV. Лишний столбец «{column}».")


def check_row(row: dict, line: int) -> None:
    if row["product"] == "":
        raise ValueError(f"Строка {line}: название товара не должно быть пустым.")

    for column in CSV_COLUMNS[1:]:
        try:
            number = int(row[column])
        except ValueError:
            raise ValueError(f"Строка {line}, столбец «{column}»: нужно целое число.")
        if number < 0:
            raise ValueError(f"Строка {line}, столбец «{column}»: число не может быть отрицательным.")
        if number > 1_000_000_000:
            raise ValueError(f"Строка {line}, столбец «{column}»: максимум 1 000 000 000.")

    sold = int(row["sold"])
    returned = int(row["returned"])
    resellable = int(row["resellable"])
    if returned > sold:
        raise ValueError(f"Строка {line}: возвратов больше, чем продаж.")
    if resellable > returned:
        raise ValueError(f"Строка {line}: пригодных к перепродаже возвратов больше общего числа возвратов.")


def read_sales_csv(csv_text: str) -> list[dict]:
    if csv_text.strip() == "":
        raise ValueError("Файл пуст. Добавьте заголовок и строки с продажами.")

    reader = csv.reader(StringIO(csv_text, newline=""), strict=True)
    rows = []
    line = 1
    try:
        header = [PREVIOUS_COLUMNS.get(column, column) for column in next(reader)]
        check_header(header)
        line = reader.line_num + 1
        for values in reader:
            if not values:
                raise ValueError(f"Строка {line}: пустая строка внутри таблицы.")
            if len(values) != len(header):
                raise ValueError(f"Строка {line}: ожидается {len(header)} полей с разделителем запятая.")

            row = {}
            for i in range(len(header)):
                column = header[i]
                row[column] = values[i].strip()

            check_row(row, line)
            rows.append(row)
            line = reader.line_num + 1
    except csv.Error:
        raise ValueError(f"Строка {line}: проверьте кавычки и разделители в CSV.")

    if not rows:
        raise ValueError("В CSV есть заголовок, но нет строк с данными.")
    return rows


def read_demo_csv() -> str:
    path = Path(__file__).parent / "data" / "demo_sales.csv"
    with path.open(encoding="utf-8-sig", newline="") as file:
        return file.read()
