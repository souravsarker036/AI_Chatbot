import os
import tempfile

from openpyxl import Workbook

from app.services.embeddings import Embedder
from app.services.ingestion import ingest_document
from app.services.llm_service import LLMError
from app.services.rag import answer_question
from app.services.vector_store import VectorStore

tmp = tempfile.mkdtemp()
xlsx = os.path.join(tmp, "catalog.xlsx")

wb = Workbook()
ws = wb.active
ws.title = "Products"
ws.append(["Product Name", "SKU", "Price", "Warranty", "Description"])
ws.append(["Alpha X200", "A101", "5000 BDT", "1 year", "Entry level wireless router"])
ws.append(["Beta B15", "B202", "7500 BDT", "2 years", "Dual band wifi extender"])
ws.append(["Gamma G7", "C303", "12000 BDT", "3 years", "Enterprise network switch 24 port"])
ws.append(["Delta D9", "D404", "3200 BDT", "6 months", "USB wifi adapter"])
ws.append(["Epsilon E5", "E505", "9800 BDT", "2 years", "Outdoor security camera"])
wb.save(xlsx)

print("Model load hocche, ektu opekkha koro...")
embedder = Embedder()
store = VectorStore(path=os.path.join(tmp, "chroma"))
count = ingest_document(xlsx, "catalog.xlsx", "xlsx", 1, embedder, store)
print(f"{count} ta chunk save holo\n")

questions = [
    "What is the price of Gamma G7?",
    "D404 er warranty koto?",
    "ওয়াইফাই এক্সটেন্ডারের দাম কত?",
    "Do you sell laptops?",
]

for q in questions:
    print("Q:", q)
    try:
        result = answer_question(q, embedder, store)
        print("A:", result["answer"])
        for s in result["sources"][:2]:
            print("   source:", s["label"], "|", s["text"].replace("\n", " ; ")[:70])
    except LLMError as e:
        print("Error:", e)
    print()