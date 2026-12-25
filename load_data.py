"""Copies the two CSV files into database tables. Running it again replaces them."""
import os
import pandas as pd
from sqlalchemy import create_engine, Date, Numeric, String

engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///financeflow.db"))

invoices = pd.read_csv("invoices.csv", dtype=str)
invoices["due_date"] = pd.to_datetime(invoices["due_date"]).dt.date
invoices.to_sql("invoices", engine, if_exists="replace", index=False, dtype={
    "invoice_no": String(50), "vendor": String(100), "amount": Numeric(12, 2), "due_date": Date()})

payments = pd.read_csv("payments.csv", dtype=str)
payments.to_sql("payments", engine, if_exists="replace", index=False, dtype={
    "payment_id": String(50), "vendor": String(100), "reference": String(100), "amount": Numeric(12, 2)})

print(f"Loaded {len(invoices)} invoices and {len(payments)} payments into {engine.dialect.name}")
