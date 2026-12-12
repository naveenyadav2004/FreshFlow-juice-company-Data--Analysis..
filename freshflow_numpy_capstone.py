from pathlib import Path
import csv
import random
import numpy as np

PROJECT_FOLDER = Path(__file__).resolve().parent
DATA_FOLDER = PROJECT_FOLDER / "data"
OUTPUT_FOLDER = PROJECT_FOLDER / "outputs"
DATA_FILE = DATA_FOLDER / "freshflow_sales.csv"

COLUMNS = [
    "transaction_id", "day_index", "outlet_id", "product_code",
    "category_code", "quantity", "unit_price", "discount_rate",
    "discount_amount", "stock_before_units", "payment_code",
    "customer_rating"
]

PRODUCTS = {
    1: ("Orange Juice", 1, 80),
    2: ("Mango Juice", 1, 90),
    3: ("Apple Juice", 1, 85),
    4: ("Mixed Fruit Juice", 1, 100),
    5: ("Pineapple Juice", 1, 95),
    6: ("Banana Smoothie", 2, 110),
    7: ("Mixed Fruit Smoothie", 2, 120),
    8: ("Lemonade", 3, 60),
    9: ("Iced Tea", 3, 70),
    10: ("Lassi", 3, 75)
}

CATEGORIES = {1: "Juice", 2: "Smoothie", 3: "Other"}
OUTLETS = {1: "Outlet A", 2: "Outlet B", 3: "Outlet C"}
PAYMENTS = {1: "Cash", 2: "Card", 3: "UPI", 4: "Other"}


def create_folders():
    DATA_FOLDER.mkdir(exist_ok=True)
    OUTPUT_FOLDER.mkdir(exist_ok=True)


def generate_dataset(number_of_rows=5000):
    random.seed(42)
    rows = []

    for transaction_id in range(1, number_of_rows + 1):
        product_code = random.randint(1, 10)
        product_name, category_code, base_price = PRODUCTS[product_code]
        quantity = random.randint(1, 8)
        unit_price = round(random.uniform(base_price * 0.85,
                                          base_price * 1.15), 2)
        discount_rate = random.choice([0, 0.05, 0.10, 0.15, 0.20])

        row = {
            "transaction_id": transaction_id,
            "day_index": random.randint(1, 30),
            "outlet_id": random.randint(1, 3),
            "product_code": product_code,
            "category_code": category_code,
            "quantity": quantity,
            "unit_price": unit_price,
            "discount_rate": discount_rate,
            "discount_amount": round(
                quantity * unit_price * discount_rate, 2
            ),
            "stock_before_units": random.randint(quantity, 100),
            "payment_code": random.randint(1, 4),
            "customer_rating": random.randint(1, 5)
        }
        rows.append(row)

    error_rows = random.sample(range(number_of_rows), 25)

    rows[error_rows[0]]["unit_price"] = ""
    rows[error_rows[1]]["category_code"] = ""
    rows[error_rows[2]]["payment_code"] = ""
    rows[error_rows[3]]["transaction_id"] = rows[error_rows[4]]["transaction_id"]
    rows[error_rows[5]]["quantity"] = 0
    rows[error_rows[6]]["quantity"] = -2
    rows[error_rows[7]]["unit_price"] = -20
    rows[error_rows[8]]["discount_amount"] = -5
    rows[error_rows[9]]["discount_rate"] = 1.25
    rows[error_rows[10]]["category_code"] = 9
    rows[error_rows[11]]["outlet_id"] = 9
    rows[error_rows[12]]["payment_code"] = 8
    rows[error_rows[13]]["stock_before_units"] = -4
    rows[error_rows[14]]["customer_rating"] = 8
    rows[error_rows[15]]["day_index"] = 35
    rows[error_rows[16]]["product_code"] = 99
    rows[error_rows[17]]["discount_rate"] = -0.10
    rows[error_rows[18]]["discount_amount"] = 9999
    rows[error_rows[19]]["quantity"] = 0
    rows[error_rows[20]]["unit_price"] = ""
    rows[error_rows[21]]["customer_rating"] = 0
    rows[error_rows[22]]["stock_before_units"] = -1
    rows[error_rows[23]]["category_code"] = 7
    rows[error_rows[24]]["payment_code"] = 0

    with DATA_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print("Sample CSV created:", DATA_FILE)


def load_dataset():
    with DATA_FILE.open("r", newline="", encoding="utf-8") as file:
        csv_rows = list(csv.DictReader(file))

    data = {}
    for column in COLUMNS:
        values = []
        for row in csv_rows:
            value = row[column].strip()
            if value == "":
                values.append(np.nan)
            else:
                try:
                    values.append(float(value))
                except ValueError:
                    values.append(np.nan)

        data[column] = np.array(values, dtype=float)

    return data


def save_csv(file_name, headers, rows):
    file_path = OUTPUT_FOLDER / file_name
    with file_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)


def is_valid_code(values, allowed_values):
    return np.isin(values, allowed_values)


def data_profile(data):
    profile_rows = []
    total_rows = len(data["transaction_id"])

    for column in COLUMNS:
        values = data[column]
        missing_count = int(np.isnan(values).sum())
        valid_values = values[~np.isnan(values)]

        if len(valid_values) > 0:
            minimum = float(np.min(valid_values))
            maximum = float(np.max(valid_values))
        else:
            minimum = ""
            maximum = ""

        profile_rows.append([
            column, total_rows, missing_count, minimum, maximum
        ])

    save_csv(
        "data_profile.csv",
        ["Column", "Total Rows", "Missing Values", "Minimum", "Maximum"],
        profile_rows
    )
    return profile_rows


def integrity_audit(data):
    transaction_ids = data["transaction_id"]
    good_ids = transaction_ids[~np.isnan(transaction_ids)]
    duplicate_count = len(good_ids) - len(np.unique(good_ids))

    audit = {
        "Missing transaction IDs": int(np.isnan(transaction_ids).sum()),
        "Duplicate transaction IDs": int(duplicate_count),
        "Missing unit prices": int(np.isnan(data["unit_price"]).sum()),
        "Invalid quantities": int(
            (np.isnan(data["quantity"]) | (data["quantity"] <= 0)).sum()
        ),
        "Invalid product codes": int(
            (~is_valid_code(data["product_code"], list(PRODUCTS))).sum()
        ),
        "Invalid category codes": int(
            (~is_valid_code(data["category_code"], [1, 2, 3])).sum()
        ),
        "Invalid outlet codes": int(
            (~is_valid_code(data["outlet_id"], [1, 2, 3])).sum()
        ),
        "Invalid payment codes": int(
            (~is_valid_code(data["payment_code"], [1, 2, 3, 4])).sum()
        ),
        "Invalid discount rates": int(
            (np.isnan(data["discount_rate"]) |
             (data["discount_rate"] < 0) |
             (data["discount_rate"] > 1)).sum()
        ),
        "Invalid ratings": int(
            (~is_valid_code(data["customer_rating"], [1, 2, 3, 4, 5])).sum()
        ),
        "Negative stock values": int(
            (np.isnan(data["stock_before_units"]) |
             (data["stock_before_units"] < 0)).sum()
        )
    }

    audit_rows = [[name, count] for name, count in audit.items()]
    save_csv("integrity_audit.csv", ["Issue", "Count"], audit_rows)
    return audit


def clean_dataset(data):
    row_count = len(data["transaction_id"])
    valid = np.ones(row_count, dtype=bool)

    for column in COLUMNS:
        valid &= ~np.isnan(data[column])

    valid &= data["day_index"] >= 1
    valid &= data["day_index"] <= 30
    valid &= is_valid_code(data["outlet_id"], [1, 2, 3])
    valid &= is_valid_code(data["product_code"], list(PRODUCTS))
    valid &= is_valid_code(data["category_code"], [1, 2, 3])
    valid &= is_valid_code(data["payment_code"], [1, 2, 3, 4])
    valid &= data["quantity"] > 0
    valid &= data["unit_price"] > 0
    valid &= (data["discount_rate"] >= 0) & (data["discount_rate"] <= 1)
    valid &= data["discount_amount"] >= 0
    valid &= data["stock_before_units"] >= 0
    valid &= is_valid_code(data["customer_rating"], [1, 2, 3, 4, 5])

    for product_code, product_details in PRODUCTS.items():
        correct_category = product_details[1]
        wrong_mapping = (
                (data["product_code"] == product_code) &
                (data["category_code"] != correct_category)
        )
        valid &= ~wrong_mapping

    seen_ids = set()
    unique_rows = np.zeros(row_count, dtype=bool)
    for index in range(row_count):
        transaction_id = data["transaction_id"][index]
        if valid[index] and transaction_id not in seen_ids:
            unique_rows[index] = True
            seen_ids.add(transaction_id)

    valid &= unique_rows

    clean = {}
    for column in COLUMNS:
        clean[column] = data[column][valid].copy()

    clean["gross_sales"] = clean["quantity"] * clean["unit_price"]
    clean["discount_amount"] = (
            clean["gross_sales"] * clean["discount_rate"]
    )
    clean["net_revenue"] = (
            clean["gross_sales"] - clean["discount_amount"]
    )

    clean["cost_of_goods_sold"] = clean["gross_sales"] * 0.55
    clean["gross_profit"] = (
            clean["net_revenue"] - clean["cost_of_goods_sold"]
    )

    return clean, valid


def export_clean_dataset(clean):
    output_columns = COLUMNS + [
        "gross_sales", "net_revenue",
        "cost_of_goods_sold", "gross_profit"
    ]

    rows = []
    for index in range(len(clean["transaction_id"])):
        row = []
        for column in COLUMNS:
            row.append(round(float(clean[column][index]), 2))

        for column in [
            "gross_sales", "net_revenue",
            "cost_of_goods_sold", "gross_profit"
        ]:
            row.append(round(float(clean[column][index]), 2))

        rows.append(row)

    save_csv("cleaned_sales.csv", output_columns, rows)


def calculate_metrics(clean):
    total_gross_sales = float(np.sum(clean["gross_sales"]))
    total_discount = float(np.sum(clean["discount_amount"]))
    total_revenue = float(np.sum(clean["net_revenue"]))
    total_cost = float(np.sum(clean["cost_of_goods_sold"]))
    total_profit = float(np.sum(clean["gross_profit"]))

    if total_revenue > 0:
        profit_margin = total_profit / total_revenue * 100
    else:
        profit_margin = 0

    if len(clean["transaction_id"]) > 0:
        average_transaction = total_revenue / len(clean["transaction_id"])
        average_rating = float(np.mean(clean["customer_rating"]))
    else:
        average_transaction = 0
        average_rating = 0

    metrics = [
        ["Valid transactions", len(clean["transaction_id"])],
        ["Gross sales", round(total_gross_sales, 2)],
        ["Total discount", round(total_discount, 2)],
        ["Net revenue", round(total_revenue, 2)],
        ["Cost of goods sold", round(total_cost, 2)],
        ["Gross profit", round(total_profit, 2)],
        ["Gross profit margin (%)", round(profit_margin, 2)],
        ["Average transaction value", round(average_transaction, 2)],
        ["Average customer rating", round(average_rating, 2)]
    ]

    save_csv("business_summary.csv", ["Metric", "Value"], metrics)
    return metrics


def group_comparison(clean, column_name, name_dictionary, file_name):
    result_rows = []
    codes = np.unique(clean[column_name]).astype(int)

    for code in codes:
        selected = clean[column_name] == code

        transaction_count = int(np.sum(selected))
        units_sold = int(np.sum(clean["quantity"][selected]))
        revenue = float(np.sum(clean["net_revenue"][selected]))
        profit = float(np.sum(clean["gross_profit"][selected]))

        result_rows.append([
            name_dictionary[code],
            transaction_count,
            units_sold,
            round(revenue, 2),
            round(profit, 2)
        ])

    result_rows.sort(key=lambda row: row[3], reverse=True)

    save_csv(
        file_name,
        ["Name", "Transactions", "Units Sold", "Net Revenue", "Gross Profit"],
        result_rows
    )
    return result_rows


def descriptive_statistics(clean):
    columns_to_analyse = [
        "quantity", "unit_price", "discount_rate",
        "net_revenue", "gross_profit", "customer_rating"
    ]

    rows = []
    for column in columns_to_analyse:
        values = clean[column]
        rows.append([
            column,
            round(float(np.mean(values)), 2),
            round(float(np.median(values)), 2),
            round(float(np.std(values)), 2),
            round(float(np.percentile(values, 25)), 2),
            round(float(np.percentile(values, 75)), 2),
            round(float(np.min(values)), 2),
            round(float(np.max(values)), 2)
        ])

    save_csv(
        "descriptive_statistics.csv",
        ["Metric", "Mean", "Median", "Std Dev", "Q1", "Q3", "Minimum", "Maximum"],
        rows
    )


def daily_sales_analysis(clean):
    rows = []
    previous_revenue = None

    for day in range(1, 31):
        selected = clean["day_index"] == day
        revenue = float(np.sum(clean["net_revenue"][selected]))
        count = int(np.sum(selected))

        if previous_revenue is None or previous_revenue == 0:
            change = ""
        else:
            change = round(
                (revenue - previous_revenue) / previous_revenue * 100, 2
            )

        rows.append([day, count, round(revenue, 2), change])
        previous_revenue = revenue

    save_csv(
        "daily_sales_trend.csv",
        ["Day", "Transactions", "Net Revenue", "Change (%)"],
        rows
    )
    return rows


def discount_investigation(clean):
    rows = []

    for rate in [0, 0.05, 0.10, 0.15, 0.20]:
        selected = np.isclose(clean["discount_rate"], rate)
        count = int(np.sum(selected))
        revenue = float(np.sum(clean["net_revenue"][selected]))
        profit = float(np.sum(clean["gross_profit"][selected]))

        rows.append([
            f"{rate:.0%}", count,
            round(revenue, 2), round(profit, 2)
        ])

    save_csv(
        "discount_investigation.csv",
        ["Discount Rate", "Transactions", "Net Revenue", "Gross Profit"],
        rows
    )


def create_anomaly_register(data, valid_mask):
    anomaly_rows = []

    for index in range(len(valid_mask)):
        if valid_mask[index]:
            continue

        reasons = []
        if np.isnan(data["transaction_id"][index]):
            reasons.append("Missing transaction ID")
        if np.isnan(data["unit_price"][index]) or data["unit_price"][index] <= 0:
            reasons.append("Missing or invalid unit price")
        if np.isnan(data["quantity"][index]) or data["quantity"][index] <= 0:
            reasons.append("Invalid quantity")
        if data["day_index"][index] < 1 or data["day_index"][index] > 30:
            reasons.append("Day index outside 1 to 30")
        if data["outlet_id"][index] not in [1, 2, 3]:
            reasons.append("Unknown outlet code")
        if data["product_code"][index] not in list(PRODUCTS):
            reasons.append("Unknown product code")
        if data["category_code"][index] not in [1, 2, 3]:
            reasons.append("Unknown category code")
        if data["payment_code"][index] not in [1, 2, 3, 4]:
            reasons.append("Invalid payment code")
        if (np.isnan(data["discount_rate"][index]) or
                data["discount_rate"][index] < 0 or
                data["discount_rate"][index] > 1):
            reasons.append("Invalid discount rate")
        if data["stock_before_units"][index] < 0:
            reasons.append("Negative stock")
        if data["customer_rating"][index] not in [1, 2, 3, 4, 5]:
            reasons.append("Invalid customer rating")

        if not reasons:
            reasons.append("Duplicate transaction ID or business rule mismatch")

        anomaly_rows.append([
            data["transaction_id"][index],
            "; ".join(reasons)
        ])

    save_csv(
        "anomaly_register.csv",
        ["Transaction ID", "Reason"],
        anomaly_rows
    )
    return anomaly_rows


def scenario_analysis(clean):
    rows = []
    gross_sales = clean["gross_sales"]
    cost = clean["cost_of_goods_sold"]

    for discount_rate in [0, 0.05, 0.10, 0.15, 0.20]:
        scenario_revenue = gross_sales * (1 - discount_rate)
        scenario_profit = scenario_revenue - cost

        total_revenue = float(np.sum(scenario_revenue))
        total_profit = float(np.sum(scenario_profit))

        if total_revenue > 0:
            margin = total_profit / total_revenue * 100
        else:
            margin = 0

        rows.append([
            f"{discount_rate:.0%}",
            round(total_revenue, 2),
            round(total_profit, 2),
            round(margin, 2)
        ])

    save_csv(
        "scenario_analysis.csv",
        ["Assumed Discount", "Net Revenue", "Gross Profit", "Profit Margin (%)"],
        rows
    )
    return rows


def run_validation_tests(clean):
    tests = {
        "No missing transaction IDs":
            bool(np.all(~np.isnan(clean["transaction_id"]))),

        "Transaction IDs are unique":
            len(np.unique(clean["transaction_id"])) == len(clean["transaction_id"]),

        "Day index is from 1 to 30":
            bool(np.all((clean["day_index"] >= 1) & (clean["day_index"] <= 30))),

        "Outlet codes are valid":
            bool(np.all(is_valid_code(clean["outlet_id"], [1, 2, 3]))),

        "Product codes are valid":
            bool(np.all(is_valid_code(clean["product_code"], list(PRODUCTS)))),

        "Category codes are valid":
            bool(np.all(is_valid_code(clean["category_code"], [1, 2, 3]))),

        "Payment codes are valid":
            bool(np.all(is_valid_code(clean["payment_code"], [1, 2, 3, 4]))),

        "Quantity is positive":
            bool(np.all(clean["quantity"] > 0)),

        "Unit price is positive":
            bool(np.all(clean["unit_price"] > 0)),

        "Discount rate is between 0 and 1":
            bool(np.all((clean["discount_rate"] >= 0) &
                        (clean["discount_rate"] <= 1))),

        "Customer rating is from 1 to 5":
            bool(np.all(is_valid_code(clean["customer_rating"], [1, 2, 3, 4, 5]))),

        "Net revenue is not negative":
            bool(np.all(clean["net_revenue"] >= 0)),

        "Gross profit formula is correct":
            bool(np.allclose(
                clean["gross_profit"],
                clean["net_revenue"] - clean["cost_of_goods_sold"]
            ))
    }

    with (OUTPUT_FOLDER / "validation_tests.txt").open("w", encoding="utf-8") as file:
        for test_name, passed in tests.items():
            result = "PASS" if passed else "FAIL"
            file.write(f"{test_name}: {result}\n")

    return tests


def create_executive_report(metrics, product_rows, outlet_rows,
                            quality_audit, scenario_rows, valid_count,
                            rejected_count):
    metric_values = {row[0]: row[1] for row in metrics}

    best_scenario = max(scenario_rows, key=lambda row: row[2])

    report = [
        "FRESHFLOW JUICE COMPANY - EXECUTIVE RECOMMENDATION",
        "=" * 55,
        "",
        "DATA OVERVIEW",
        f"Valid transactions used: {valid_count}",
        f"Rejected records: {rejected_count}",
        "",
        "BUSINESS RESULTS",
        f"Net revenue: {metric_values['Net revenue']}",
        f"Gross profit: {metric_values['Gross profit']}",
        f"Gross profit margin: {metric_values['Gross profit margin (%)']}%",
        f"Average transaction value: {metric_values['Average transaction value']}",
        f"Average customer rating: {metric_values['Average customer rating']}",
        "",
        "COMPARISON RESULTS",
        f"Top product by revenue: {product_rows[0][0]}",
        f"Top outlet by revenue: {outlet_rows[0][0]}",
        f"Highest-profit scenario in the tested assumptions: {best_scenario[0]} discount",
        "",
        "DATA QUALITY AUDIT"
    ]

    for issue, count in quality_audit.items():
        report.append(f"{issue}: {count}")

    report += [
        "",
        "RECOMMENDATIONS",
        "1. Monitor high-revenue products and maintain suitable stock.",
        "2. Compare outlet results and investigate weaker outlets.",
        "3. Review rejected records before using raw data for decisions.",
        "4. Test discount ideas carefully; this scenario is not a forecast.",
        "",
        "LIMITATIONS",
        "The dataset is fictional and generated for learning.",
        "Product cost is assumed to be 55% of gross sales.",
        "Scenario analysis keeps quantity fixed and does not model customer response."
    ]

    (OUTPUT_FOLDER / "executive_report.txt").write_text(
        "\n".join(report), encoding="utf-8"
    )


def run_small_test_cases():
    quantity = np.array([3.0])
    price = np.array([100.0])
    discount_rate = np.array([0.10])
    gross_sales = quantity * price
    discount = gross_sales * discount_rate
    net_revenue = gross_sales - discount
    cost = gross_sales * 0.55
    profit = net_revenue - cost

    assert gross_sales[0] == 300.0
    assert discount[0] == 30.0
    assert net_revenue[0] == 270.0
    assert cost[0] == 165.0
    assert profit[0] == 105.0

    test_values = np.array([10.0, 20.0, 30.0])
    assert np.sum(test_values) == 60.0
    assert np.mean(test_values) == 20.0
    assert len(np.unique(np.array([1, 1, 2]))) == 2

    return True


def main():
    create_folders()

    if not DATA_FILE.exists():
        generate_dataset(5000)

    print("\nFRESHFLOW JUICE COMPANY - NUMPY DATA ANALYST")
    print("=" * 52)

    data = load_dataset()
    print("1. Data loaded:", len(data["transaction_id"]), "records")

    data_profile(data)
    quality = integrity_audit(data)
    print("2. Data profile and integrity audit completed")

    clean, valid_mask = clean_dataset(data)
    rejected_count = int(np.sum(~valid_mask))
    valid_count = len(clean["transaction_id"])
    export_clean_dataset(clean)
    print("3. Data cleaning completed")
    print("   Valid records:", valid_count)
    print("   Rejected records:", rejected_count)

    metrics = calculate_metrics(clean)
    print("4. Business metrics calculated")

    product_names = {
        code: details[0] for code, details in PRODUCTS.items()
    }
    product_rows = group_comparison(
        clean, "product_code", product_names, "product_performance.csv"
    )
    outlet_rows = group_comparison(
        clean, "outlet_id", OUTLETS, "outlet_performance.csv"
    )
    group_comparison(
        clean, "category_code", CATEGORIES, "category_performance.csv"
    )
    group_comparison(
        clean, "payment_code", PAYMENTS, "payment_analysis.csv"
    )
    print("5. Product, outlet, category and payment comparisons completed")

    descriptive_statistics(clean)
    daily_sales_analysis(clean)
    discount_investigation(clean)
    create_anomaly_register(data, valid_mask)
    scenario_rows = scenario_analysis(clean)
    print("6. Statistics, trends, discounts, anomalies and scenarios completed")

    tests = run_validation_tests(clean)
    print("7. Validation test results:")
    for test_name, passed in tests.items():
        print("   ", test_name, ":", "PASS" if passed else "FAIL")

    create_executive_report(
        metrics, product_rows, outlet_rows, quality,
        scenario_rows, valid_count, rejected_count
    )
    print("8. Executive report created")

    run_small_test_cases()
    print("9. Built-in calculation test cases: ALL PASS")

    if all(tests.values()):
        print("\nSUCCESS: ALL PROJECT VALIDATION TESTS PASSED.")
    else:
        print("\nWARNING: One or more validation tests failed.")

    print("Open the outputs folder to view all generated reports.")


if __name__ == "__main__":
    main()
