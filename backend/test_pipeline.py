from pipeline import run_pipeline

lead = {
    "company_name": "Orion Mall",
    "industry": "Mall",
    "website": "https://www.orionpanvel.com",
    "contact_name": "John Smith",
    "contact_title": "Centre Director",
    "contact_email": "john@orionmall.com"
}

result = run_pipeline(lead)

print("\n====== FINAL OUTPUT ======")
print("\nRESEARCH SUMMARY:")
print(result["research"])
print("\nOPPORTUNITY:")
print(result["opportunity"])
print("\nEMAIL SUBJECT:")
print(result["email"]["subject"])
print("\nEMAIL BODY:")
print(result["email"]["body"])