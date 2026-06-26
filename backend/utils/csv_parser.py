import csv
import io

def parse_csv(file_bytes: bytes) -> list:
    content = file_bytes.decode("utf-8")
    reader = csv.DictReader(io.StringIO(content))
    leads = []
    for row in reader:
        leads.append({
            "company_name": row.get("Company Name", ""),
            "industry": row.get("Industry", ""),
            "website": row.get("Website", ""),
            "contact_name": row.get("Contact Name", ""),
            "contact_title": row.get("Contact Title", ""),
            "contact_email": row.get("Contact Email", ""),
            "manual_signal": row.get("manual_signal", "")
        })
    return leads