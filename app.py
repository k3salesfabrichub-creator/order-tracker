import os
import json

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

import gspread
from google.oauth2.service_account import Credentials

app = FastAPI()

# =========================
# GOOGLE SHEETS CONNECTION
# =========================
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds_dict = json.loads(os.environ["GOOGLE_CREDENTIALS_JSON"])

creds = Credentials.from_service_account_info(
    creds_dict,
    scopes=SCOPES
)
client = gspread.authorize(creds)

# Production Tracking Sheet
tracking_sheet = client.open_by_url(
    "https://docs.google.com/spreadsheets/d/11YwoA3W7nJRwIVCVr1uhluOQ_9fg1v-qX47mnHXR_MY/edit?usp=sharing"
)
tracking_ws = tracking_sheet.sheet1

# Orders Master Sheet
orders_sheet = client.open_by_url(
    "https://docs.google.com/spreadsheets/d/1FTshf42DtsPfVav6RTlHzK2g_AOZF2ZUxBl7swTe2Xk/edit#gid=0"
)
orders_ws = orders_sheet.sheet1


# =========================
# HOME PAGE
# =========================
@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!DOCTYPE html>
<html>
<head>
    <title>K Three Order Status</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f5f6fa;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
        }

        .box {
            background: white;
            padding: 40px;
            border-radius: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.10);
            width: 500px;
            text-align: center;
        }

        h1 {
            color: #4b2cbf;
            margin-bottom: 30px;
        }

        input {
            width: 70%;
            padding: 14px;
            border: 1px solid #ccc;
            border-radius: 10px;
            font-size: 16px;
        }

        button {
            padding: 14px 20px;
            border: none;
            background: #4b2cbf;
            color: white;
            border-radius: 10px;
            font-size: 16px;
            cursor: pointer;
            margin-left: 10px;
        }

        button:hover {
            opacity: 0.9;
        }
    </style>
</head>
<body>

<div class="box">
    <h1>K Three Order Status</h1>

    <form action="/track">
        <input type="text" name="order_no" placeholder="Enter Order Number" required>
        <button type="submit">Track Order</button>
    </form>
</div>

</body>
</html>
"""


# =========================
# TRACK PAGE
# =========================
@app.get("/track", response_class=HTMLResponse)
def track(order_no: str):

    # ---------------------
    # Tracking Sheet Data
    # ---------------------
    tracking_records = tracking_ws.get_all_records()

    found = None
    for row in tracking_records:
        if str(row.get("Order No", "")).strip() == str(order_no).strip():
            found = row
            break

    if not found:
        return f"""
        <h2 style="font-family: Arial; text-align:center; margin-top:100px;">
            Order {order_no} Not Found
        </h2>
        """

    # ---------------------
    # Orders Master Data
    # ---------------------
    orders_records = orders_ws.get_all_records()

    order_info = None

    for row in orders_records:
        sheet_order = str(row.get("Order No", "")).strip()

        # Remove prefixes like SO / SM
        normalized = (
            sheet_order
            .replace("SO", "")
            .replace("SM", "")
            .strip()
        )

        if normalized == str(order_no).strip():
            order_info = row
            break

    # Safe extraction
    party_name = order_info.get("Party Name", "") if order_info else ""
    salesman = order_info.get("Salesman", "") if order_info else ""
    address = order_info.get("Address", "") if order_info else ""
    fabric1 = order_info.get("Fabric 1", "") if order_info else ""
    fabric2 = order_info.get("Fabric 2", "") if order_info else ""
    fabric3 = order_info.get("Fabric 3", "") if order_info else ""
    total_mtr = order_info.get("Total MTR", "") if order_info else ""

    fabrics = " / ".join(
        [str(f).strip() for f in [fabric1, fabric2, fabric3] if str(f).strip()]
    )

    # ---------------------
    # Process Stages
    # ---------------------
    stages = [
        ("Fabric send to mill", "Fabric Status"),
        ("Matching", "Matching Status"),
        ("Programing", "Programing Status"),
        ("Padding", "Padding Status"),
        ("Print", "Print Status"),
        ("Loop", "Loop Status"),
        ("Washing", "Washing Status"),
        ("Stanter Finish", "Stanter Status"),
        ("Zero/Calender", "Zero Status"),
        ("Checking", "Checking Status"),
        ("EX", "EX Status"),
        ("Send to Dispatch", "Dispatch Status"),
        ("Dispatched", "Delivered Status"),
    ]

    completed = []
    current = "Order Completed"

    for stage_name, status_col in stages:
        status_value = str(found.get(status_col, "")).strip().upper()

        if status_value == "Y":
            completed.append(stage_name)

        elif status_value == "N":
            # Not required stage
            continue

        else:
            current = stage_name
            break

    # Completed HTML
    completed_html = ""
    for item in completed:
        completed_html += f'<div class="step completed">✅ {item}</div>'

    # Date
    order_date = found.get("Date", "")

    # ---------------------
    # Final HTML
    # ---------------------
    return f"""
<!DOCTYPE html>
<html>
<head>
    <title>K Three Order Status</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            background: #f5f6fa;
            margin: 0;
            padding: 30px;
        }}

        .container {{
            max-width: 900px;
            margin: auto;
        }}

        .card {{
            background: linear-gradient(135deg, #4b2cbf, #6a5cff);
            color: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.15);
        }}

        .card h1 {{
            margin-top: 0;
            margin-bottom: 20px;
            font-size: 36px;
        }}

        .grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 12px 40px;
            font-size: 18px;
        }}

        .section {{
            background: white;
            margin-top: 25px;
            border-radius: 20px;
            padding: 25px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.08);
        }}

        .section h3 {{
            margin-top: 0;
            font-size: 28px;
        }}

        .step {{
            padding: 10px 0;
            font-size: 18px;
            border-bottom: 1px solid #f0f0f0;
        }}

        .step:last-child {{
            border-bottom: none;
        }}

        .completed {{
            color: #16a34a;
            font-weight: 600;
        }}

        .current {{
            color: #6d28d9;
            font-weight: bold;
            font-size: 28px;
        }}

        .back {{
            display: inline-block;
            margin-top: 25px;
            background: #4b2cbf;
            color: white;
            padding: 12px 22px;
            border-radius: 10px;
            text-decoration: none;
            font-weight: bold;
        }}

        .back:hover {{
            opacity: 0.9;
        }}

        @media (max-width: 700px) {{
            .grid {{
                grid-template-columns: 1fr;
            }}

            body {{
                padding: 15px;
            }}
        }}
    </style>
</head>
<body>

<div class="container">

    <div class="card">
        <h1>K Three Order Status</h1>

        <div class="grid">
            <div><strong>Order No:</strong> {order_no}</div>
            <div><strong>Date:</strong> {order_date}</div>

            <div><strong>Party Name:</strong> {party_name}</div>
            <div><strong>Salesman:</strong> {salesman}</div>

            <div><strong>Address:</strong> {address}</div>
            <div><strong>Total Qty:</strong> {total_mtr} Mtr</div>

            <div style="grid-column: 1 / -1;">
                <strong>Fabric:</strong> {fabrics}
            </div>
        </div>
    </div>

    <div class="section">
        <h3>✅ Completed Process</h3>
        {completed_html}
    </div>

    <div class="section">
        <h3>🟣 Current Processing</h3>
        <div class="current">{current}</div>
    </div>

    <a href="/" class="back">← Back to Search</a>

</div>

</body>
</html>
"""