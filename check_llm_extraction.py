
from src.pipeline import process_document

document = """
Atlas Office GmbH

Dear customer,

Please find invoice INV-2026-001, issued on
November 1, 2026, for office equipment supplied
under purchase order PO-2026-101.

The total payable amount is EUR 2,888.00.
Payment is due within 30 days.

Thank you for your business.
"""

case = process_document(document, extraction_mode="LLM")

print(case.model_dump_json(indent=2))
