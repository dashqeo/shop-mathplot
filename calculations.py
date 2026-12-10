from math import ceil

from matplotlib.figure import Figure


def profit(q: int, unit_margin: float, fixed: float, k: float) -> float:
    extra_cost = k * q**2
    return q * unit_margin - fixed - extra_cost


def mathplot(price: float, cost: float, fixed: float, k: float, limit: int) -> Figure:
    step = ceil(limit / 500)
    cups = list(range(0, limit, step))
    cups.append(limit)

    unit_margin = price - cost
    profits = []
    for q in cups:
        monthly_profit = profit(q, unit_margin, fixed, k)
        profits.append(monthly_profit)

    fig = Figure()
    ax = fig.subplots()
    ax.plot(cups, profits)
    ax.axhline(0)
    ax.set_xlabel("Продано чашек за месяц")
    ax.set_ylabel("Прибыль, ₽")
    return fig


def product_sort_key(product: dict) -> tuple:
    return -product["profit_rub"], product["product"]


def calculate_products(rows: list[dict]) -> list[dict]:
    products = {}

    for row in rows:
        name = row["product"]
        sold = int(row["sold_quantity"])
        returned = int(row["returned_quantity"])
        resellable = int(row["resellable_returns"])
        sale_price = int(row["sale_price_rub"])
        purchase_price = int(row["purchase_price_rub"])

        revenue = (sold - returned) * sale_price
        cost_of_goods = (sold - resellable) * purchase_price
        write_off = (returned - resellable) * purchase_price

        if name not in products:
            products[name] = {
                "product": name,
                "revenue_rub": 0,
                "cost_of_goods_rub": 0,
                "write_off_rub": 0,
            }

        product = products[name]
        product["revenue_rub"] += revenue
        product["cost_of_goods_rub"] += cost_of_goods
        product["write_off_rub"] += write_off

    result = list(products.values())
    for product in result:
        revenue = product["revenue_rub"]
        profit_rub = revenue - product["cost_of_goods_rub"]
        product["profit_rub"] = profit_rub
        if revenue == 0:
            product["margin_percent"] = None
        else:
            product["margin_percent"] = round(profit_rub / revenue * 100, 2)

    result.sort(key=product_sort_key)
    return result


def calculate_totals(products: list[dict]) -> dict:
    revenue = 0
    cost_of_goods = 0
    profit = 0

    for product in products:
        revenue += product["revenue_rub"]
        cost_of_goods += product["cost_of_goods_rub"]
        profit += product["profit_rub"]

    margin = None
    if revenue > 0:
        margin = round(profit / revenue * 100, 2)

    return {
        "revenue_rub": revenue,
        "cost_of_goods_rub": cost_of_goods,
        "profit_rub": profit,
        "margin_percent": margin,
    }
