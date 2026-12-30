"""Deterministic synthetic sample CSVs."""
import csv, os, random
from datetime import date, timedelta
random.seed(7)
here = os.path.dirname(os.path.abspath(__file__))

def save(name, rows):
    with open(os.path.join(here, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)

products = {f"P{i:02d}": (f"Product {i}", ["Hardware", "Software", "Services"][i % 3]) for i in range(1, 13)}
sales = []
for i in range(600):
    pid = random.choice(list(products))
    rev = round(random.uniform(50, 900), 2)
    sales.append({"Order ID": f"SO-{1000+i}", "Order Date": date(2024, 1, 1) + timedelta(days=random.randrange(700)),
                  "Product ID": pid, "Product Name": products[pid][0], "Category": products[pid][1],
                  "Country": random.choice(["India", "Japan", "Germany", "Brazil"]),
                  "Quantity": random.randint(1, 9), "Revenue": f"${rev:,.2f}", "Profit": round(rev * random.uniform(-.1, .4), 2)})
save("sales.csv", sales + sales[:3])
save("hr.csv", [{"Employee ID": i, "Hire Date": (date(2018, 1, 1) + timedelta(days=random.randrange(2500))).strftime("%d/%m/%Y"),
                 "Department": random.choice(["Engineering", "Sales", "HR", "Finance", "Support"]),
                 "Gender": random.choice(["F", "M"]), "Age": random.choice([random.randint(22, 60), ""]) if i % 17 == 0 else random.randint(22, 60),
                 "Salary": random.randint(40, 180) * 1000, "Performance Rating": random.randint(1, 5),
                 "Attrition": random.choice(["Yes", "No", "No", "No"])} for i in range(1, 401)])
save("survey.csv", [{"Colour": random.choice(["Red", "Blue", "Green"]), "Shape": random.choice(["Round", "Square"])} for _ in range(40)])
