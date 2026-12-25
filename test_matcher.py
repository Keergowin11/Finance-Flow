import csv
from datetime import date
from matcher import reconcile

def test_sample():
    read = lambda f: list(csv.DictReader(open(f)))
    found = {(i["type"], i["ref"]) for i in reconcile(read("invoices.csv"), read("payments.csv"), date(2026, 12, 24))}
    assert found == {("DUPLICATE_INVOICE", "inv 001"), ("UNDERPAID", "INV-002"),
                     ("MISSING_PAYMENT", "INV-003"), ("MISSING_PAYMENT", "INV-004"),
                     ("UNMATCHED_PAYMENT", "P3")}

def test_duplicate_payment_counted_once():
    invoices = [{"invoice_no": "A1", "vendor": "Globex",
                 "amount": "100", "due_date": "2026-01-01"}]
    payment = {"payment_id": "P9", "vendor": "Globex",
               "reference": "A1", "amount": "100"}
    issues = reconcile(invoices, [payment, payment])
    assert [i["type"] for i in issues] == ["DUPLICATE_PAYMENT"]