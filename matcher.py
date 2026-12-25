"""Rule-based reconciliation. No LLM here: money checks must be repeatable."""
import re
from collections import defaultdict
from datetime import date
from decimal import Decimal

def norm(ref):  # "inv-001 " -> "INV001"
    return re.sub(r"[^A-Z0-9]", "", (ref or "").upper())

def money(x):
    return Decimal(str(x)).quantize(Decimal("0.01"))

def reconcile(invoices, payments, today=None):
    today = today or date.today()
    issues, unique = [], {}
    def flag(kind, ref, detail):
        issues.append({"type": kind, "ref": ref, "detail": detail})

    for inv in invoices:
        key = (norm(inv["vendor"]), norm(inv["invoice_no"]))
        if key in unique:
            flag("DUPLICATE_INVOICE", inv["invoice_no"], f"{inv['vendor']} billed this number twice")
        else:
            unique[key] = inv

    paid, unmatched, seen = defaultdict(Decimal), [], set()
    for p in payments:
        if p["payment_id"] in seen:
            flag("DUPLICATE_PAYMENT", p["payment_id"], "this payment ID appears more than once")
            continue
        seen.add(p["payment_id"])
        key = (norm(p["vendor"]), norm(p["reference"]))
        if key in unique:
            paid[key] += money(p["amount"])
        else:
            unmatched.append(p)

    for key, inv in unique.items():
        due, got = money(inv["amount"]), paid.get(key, Decimal(0))
        if got == 0:
            if date.fromisoformat(inv["due_date"]) < today:
                flag("MISSING_PAYMENT", inv["invoice_no"], f"{due} overdue since {inv['due_date']}")
        elif got != due:
            flag("UNDERPAID" if got < due else "OVERPAID", inv["invoice_no"], f"billed {due}, paid {got}")

    for p in unmatched:
        hints = [i["invoice_no"] for k, i in unique.items()
                 if k[0] == norm(p["vendor"]) and money(i["amount"]) == money(p["amount"]) and k not in paid]
        flag("UNMATCHED_PAYMENT", p["payment_id"],
             f"{p['amount']} with reference '{p['reference']}'; possible invoices: {hints or 'none'}")
    return issues
