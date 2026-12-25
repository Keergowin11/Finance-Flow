from google import genai

def find_policy(issue_type):
    with open("policy.txt", encoding="utf-8") as f:
        rules = f.read().split("\n\n")
    for rule in rules:
        if rule.startswith(issue_type + ":"):
            return rule
    return "No policy found."

def explain(issue, invoices, payments):
    ref = issue["ref"]
    vendors = {r["vendor"] for r in invoices + payments
               if ref in (r.get("invoice_no"), r.get("payment_id"))}
    related_invoices = [r for r in invoices if r["vendor"] in vendors]
    related_payments = [r for r in payments if r["vendor"] in vendors]
    policy = find_policy(issue["type"])

    prompt = f"""You are helping our company's accounts payable team.
The vendors send invoices to us, and the payments are money we paid them.
Issue: {issue}
Invoices: {related_invoices}
Payments: {related_payments}
Company policy: {policy}
In simple English, give the likely cause and the next action.
Follow the company policy. Do not invent a cause. Maximum 3 sentences."""

    client = genai.Client()
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite", contents=prompt)
    return f"{response.text}\n\n**Policy used:** {policy}"