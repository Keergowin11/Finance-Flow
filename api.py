import os
import pandas as pd
from fastapi import FastAPI
from sqlalchemy import create_engine
from matcher import reconcile

engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///financeflow.db"))
app = FastAPI(title="FinanceFlow API")

def load(table):
    data = pd.read_sql(f"SELECT * FROM {table}", engine, coerce_float=False)
    return data.fillna("").astype(str).to_dict("records")

@app.get("/issues")
def issues():
    return reconcile(load("invoices"), load("payments"))