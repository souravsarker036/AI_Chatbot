from app.services.llm_service import LLMError, generate_answer
from app.services.prompt import build_messages

chunks = [
    {
        "id": "1-0",
        "text": "Product Name: Alpha X200\nSKU: A101\nPrice: 5000 BDT\nWarranty: 1 year",
        "metadata": {"filename": "catalog.xlsx", "sheet_name": "Products"},
    },
    {
        "id": "1-1",
        "text": "Product Name: Beta B15\nSKU: B202\nPrice: 7500 BDT\nWarranty: 2 years",
        "metadata": {"filename": "catalog.xlsx", "sheet_name": "Products"},
    },
]

questions = [
    "What is the price of Alpha X200?",
    "Beta B15 এর ওয়ারেন্টি কত বছর?",
    "What is the price of Gamma Z99?",
]

for q in questions:
    print("Q:", q)
    try:
        print("A:", generate_answer(build_messages(q, chunks)))
    except LLMError as e:
        print("Error:", e)
    print()