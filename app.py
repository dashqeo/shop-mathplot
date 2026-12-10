from io import BytesIO

import streamlit as st
from matplotlib.figure import Figure

from calculations import calculate_products, calculate_totals, mathplot
from data import read_demo_csv, read_sales_csv


def money_text(amount: int) -> str:
    return f"{amount:,}".replace(",", " ") + " ₽"


def percent_text(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:.2f}%"


def show_results(rows: list[dict]) -> None:
    products = calculate_products(rows)
    totals = calculate_totals(products)

    st.subheader("Итоги по магазину")
    a, b, c, d = st.columns(4)
    a.metric("Выручка после возвратов", money_text(totals["revenue_rub"]))
    b.metric("Себестоимость", money_text(totals["cost_of_goods_rub"]))
    c.metric("Прибыль до общих расходов", money_text(totals["profit_rub"]))
    d.metric("Маржинальность", percent_text(totals["margin_percent"]))

    best = products[0]
    worst = products[-1]
    st.write("Максимальная прибыль:", best["product"], money_text(best["profit_rub"]))
    st.write("Минимальная прибыль:", worst["product"], money_text(worst["profit_rub"]))

    st.subheader("Показатели по товарам")
    table = []
    for product in products:
        row = {
            "Товар": product["product"],
            "Выручка": money_text(product["revenue_rub"]),
            "Себестоимость": money_text(product["cost_of_goods_rub"]),
            "В том числе списанные возвраты": money_text(product["write_off_rub"]),
            "Прибыль до общих расходов": money_text(product["profit_rub"]),
            "Маржинальность": percent_text(product["margin_percent"]),
        }
        table.append(row)
    st.dataframe(table, hide_index=True)

    st.subheader("Прибыль по товарам")
    chart_products = products
    if len(products) > 12:
        chart_products = products[:6] + products[-6:]
        st.caption("Показаны 6 первых и 6 последних товаров по прибыли.")
    names = []
    profits = []
    for product in reversed(chart_products):
        names.append(product["product"])
        profits.append(product["profit_rub"])

    fig = Figure(layout="constrained")
    ax = fig.subplots()
    ax.barh(names, profits)
    ax.axvline(0)
    ax.set_xlabel("Прибыль до общих расходов, ₽")
    st.pyplot(fig)
    st.caption("Прибыль указана до аренды, зарплат, налогов и других общих расходов.")


def show_cup_model() -> None:
    st.subheader("Модель кофейни за месяц")
    st.write("Прибыль = (цена − расходы на чашку) × q − постоянные расходы − k × q².")
    price = st.number_input("Цена чашки, ₽", 0.0, 1e9, 150.0)
    cost = st.number_input("Расходы на одну чашку, ₽", 0.0, 1e9, 90.0)
    fixed = st.number_input("Постоянные расходы за месяц, ₽", 0.0, 1e9, 10_000.0)
    k = st.number_input("Коэффициент дополнительных расходов k, ₽/чашка²", 0.0, 1e9, 0.05, step=0.01, format="%.4f")
    limit = st.number_input("Максимальное число чашек за месяц", 1, 10**9, 1200)

    fig = mathplot(price, cost, fixed, k, limit)
    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=150)
    png = buffer.getvalue()
    st.image(png, caption="q — число проданных чашек. Горизонтальная линия — нулевая прибыль.")
    st.download_button("Скачать график в PNG", png, "monthly_profit.png", "image/png")


st.title("Какие товары приносят магазину деньги?")
mode = st.radio("Раздел", ["Отчёт по товарам", "Модель кофейни"])
if mode == "Модель кофейни":
    show_cup_model()
else:
    source = st.radio("Источник данных", ["Демонстрационный набор", "Загрузить свой CSV"])
    if source == "Демонстрационный набор":
        try:
            csv_text = read_demo_csv()
        except (OSError, UnicodeDecodeError):
            st.error("Не удалось открыть демо. Распакуйте архив целиком или выберите свой CSV.")
            st.stop()
    else:
        uploaded = st.file_uploader("Выберите CSV в кодировке UTF-8", type=["csv"])
        if uploaded is None:
            st.info("Загрузите файл, чтобы увидеть отчёт. Пример — data/tea.csv.")
            st.stop()
        try:
            csv_text = uploaded.getvalue().decode("utf-8-sig")
        except UnicodeDecodeError:
            st.error("Сохраните CSV в кодировке UTF-8 и загрузите снова.")
            st.stop()

    try:
        rows = read_sales_csv(csv_text)
    except ValueError as error:
        st.error(str(error))
        st.stop()
    show_results(rows)
