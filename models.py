from sqlalchemy import Column, Integer, String
from database import Base

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    order_number = Column(String, unique=True)

    date = Column(String)
    salesman = Column(String)

    party = Column(String)
    address = Column(String)

    fabric1 = Column(String)
    fabric2 = Column(String)
    fabric3 = Column(String)

    embroidery = Column(String)

    qty = Column(String)

    status = Column(String, default="Pending")