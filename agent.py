from google import genai
from google.genai import types
from ai import find_policy
from api import load
from matcher import reconcile, norm, money
from rag import search_policy


def get_issues() -> list:
    """Returns all current issues, each with the company rule that applies to it."""
    print("Agent used: get_issues")
    return [{**issue, "policy": find_policy(issue["type"])}
            for issue in reconcile(load("invoices"), load("payments"))]

def get_vendor_records(vendor: str) -> dict:
    """Returns one vendor's invoices, payments, issues and the rule for each issue."""
    print("Agent used: get_vendor_records", vendor)
    records = {table: [r for r in load(table) if r["vendor"].lower() == vendor.lower()]
               for table in ("invoices", "payments")}
    refs = {r.get("invoice_no") or r.get("payment_id")
            for r in records["invoices"] + records["payments"]}
    records["issues"] = [i for i in get_issues() if i["ref"] in refs]
    for inv in records["invoices"]:
        paid = {p["payment_id"]: money(p["amount"]) for p in records["payments"]
                if norm(p["reference"]) == norm(inv["invoice_no"])}
        inv["balance"] = str(money(inv["amount"]) - sum(paid.values()))
    return records

def ask(question: str) -> str:
    client = genai.Client()
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction="You help our accounts payable team. Vendors bill us "
                               "and we pay them. Use the tools for facts. Report only "
                               "the issues the tools return and follow the policy "
                               "given with each one. Be brief.",
            tools=[get_issues, get_vendor_records, search_policy]))
    return response.text

if __name__ == "__main__":
    print(ask("Do we owe Acme any money, and what should we check before paying?"))