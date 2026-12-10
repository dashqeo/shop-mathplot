from matplotlib.figure import Figure


def product_sort_key(product: dict) -> tuple:
    return -product["profit"], product["product"]


def calculate_products(rows: list[dict]) -> list[dict]:
    products = {}

    for row in rows:
        name = row["product"]
        sold = int(row["sold"])
        returned = int(row["returned"])
        resellable = int(row["resellable"])
        sale_price = int(row["sale_price"])
        purchase_price = int(row["purchase_price"])

        revenue = (sold - returned) * sale_price
        costs = (sold - resellable) * purchase_price
        written_off = (returned - resellable) * purchase_price

        if name not in products:
            products[name] = {
                "product": name,
                "revenue": 0,
                "costs": 0,
                "written_off": 0,
            }

        product = products[name]
        product["revenue"] += revenue
        product["costs"] += costs
        product["written_off"] += written_off

    result = list(products.values())
    for product in result:
        revenue = product["revenue"]
        profit = revenue - product["costs"]
        product["profit"] = profit
        if revenue == 0:
            product["margin_percent"] = None
        else:
            product["margin_percent"] = round(profit / revenue * 100, 2)

    result.sort(key=product_sort_key)
    return result


def calculate_totals(products: list[dict]) -> dict:
    revenue = 0
    costs = 0
    profit = 0
    margin = None

    for product in products:
        revenue += product["revenue"]
        costs += product["costs"]
        profit += product["profit"]

    if revenue > 0:
        margin = round(profit / revenue * 100, 2)

    return {
        "revenue": revenue,
        "costs": costs,
        "profit": profit,
        "margin_percent": margin,
    }


def plot_profit(products: list[dict]) -> Figure:
    names = []
    profits = []
    for product in products:
        names.append(product["product"])
        profits.append(product["profit"])

    fig = Figure()
    ax = fig.subplots()
    ax.barh(names, profits)
    ax.invert_yaxis()
    ax.axvline(0, color="red")
    ax.set_xlabel("Прибыль до общих расходов")
    return fig
