import gspread
from google.oauth2.service_account import Credentials

from database import SessionLocal
from models import Order

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_file(
    "credentials.json",
    scopes=SCOPES
)

client = gspread.authorize(creds)

sheet = client.open("Order Generator")
worksheet = sheet.sheet1

db = SessionLocal()

records = worksheet.get_all_records()

for row in records:

    order_number = str(row.get("Order Number"))

    existing_order = db.query(Order).filter(
        Order.order_number == order_number
    ).first()

    # Duplicate detection
    if existing_order:
        print(f"{order_number} already exists")
        continue

    new_order = Order(
        order_number=order_number,

        date=str(row.get("Date")),
        salesman=str(row.get("Salesman")),

        party=str(row.get("Party")),
        address=str(row.get("Address")),

        fabric1=str(row.get("Fabric 1")),
        fabric2=str(row.get("Fabric 2")),
        fabric3=str(row.get("Fabric 3")),

        embroidery=str(row.get("Embroidery")),

        qty=str(row.get("Qty")),

        status=str(row.get("Status"))
    )

    db.add(new_order)

db.commit()

print("Orders Synced Successfully")