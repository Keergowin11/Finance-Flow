import os
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine
from matcher import reconcile

# MySQL: set DATABASE_URL=mysql+pymysql://user:pass@localhost/financeflow
engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///financeflow.db"))

st.title("FinanceFlow")
inv = st.file_uploader("Invoices CSV", type="csv")
pay = st.file_uploader("Payments CSV", type="csv")

def load(upload, table):
    if upload:
        upload.seek(0)
        return pd.read_csv(upload, dtype=str).fillna("")
    return pd.read_sql(f"SELECT * FROM {table}", engine, coerce_float=False).fillna("").astype(str)

result = reconcile(load(inv, "invoices").to_dict("records"),
                   load(pay, "payments").to_dict("records"))
if not result:
    st.success("No issues found")
    st.stop()

df = pd.DataFrame(result).assign(decision="Pending", note="")
edited = st.data_editor(df, disabled=["type", "ref", "detail"], column_config={
    "decision": st.column_config.SelectboxColumn(options=["Pending", "Approved", "Rejected"])})

if st.button("Save review"):
    edited.assign(saved_at=pd.Timestamp.now()).to_sql("reviews", engine, if_exists="append", index=False)
    st.success("Saved")
st.download_button("Download report", edited.to_csv(index=False), "report.csv")


from ai import explain

st.subheader("Ask AI about an issue")
choice = st.selectbox("Choose an issue", result,
                      format_func=lambda i: f"{i['type']} - {i['ref']}")

if st.button("Explain"):
    answer = explain(choice,
                     load(inv, "invoices").to_dict("records"),
                     load(pay, "payments").to_dict("records"))
    st.write(answer)


from rag import search_policy

st.subheader("Ask about our payment policy")
question = st.text_input("Your question")

if st.button("Find rule") and question:
    st.info(search_policy(question))

from agent import ask

st.subheader("Ask the FinanceFlow agent")
query = st.text_input("Ask about invoices or payments")

if st.button("Ask agent") and query:
    st.write(ask(query))        