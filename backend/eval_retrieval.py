import os
import tempfile

from openpyxl import Workbook

from app.services.embeddings import Embedder
from app.services.ingestion import ingest_document
from app.services.retrieval import retrieve
from app.services.vector_store import VectorStore

HEADER = ["Product Name", "SKU", "Price", "Warranty", "Description"]
PRODUCTS = [
    ["Alpha X200", "A101", "5000 BDT", "1 year", "Entry level wireless router"],
    ["Beta B15", "B202", "7500 BDT", "2 years", "Dual band wifi extender"],
    ["Gamma G7", "C303", "12000 BDT", "3 years", "Enterprise network switch 24 port"],
    ["Delta D9", "D404", "3200 BDT", "6 months", "USB wifi adapter"],
    ["Epsilon E5", "E505", "9800 BDT", "2 years", "Outdoor security camera"],
    ["Zeta Z10", "F606", "4500 BDT", "1 year", "Indoor security camera"],
    ["Eta H3", "G707", "15000 BDT", "3 years", "Network attached storage 4 bay"],
    ["Theta T8", "H808", "2100 BDT", "6 months", "Ethernet cable Cat6 10 meter"],
    ["Iota I2", "J909", "6800 BDT", "1 year", "PoE injector for IP cameras"],
    ["Kappa K4", "K111", "25000 BDT", "3 years", "Firewall appliance for small business"],
    ["Lambda L6", "L222", "3900 BDT", "1 year", "UPS power backup 650VA"],
    ["Mu M1", "M333", "8800 BDT", "2 years", "12U rack mount server cabinet"],
]

# (proshno, je SKU er chunk ashar kotha)
QUESTIONS = [
    ("What is the price of Gamma G7?", "C303"),
    ("D404 er warranty koto?", "D404"),
    ("ওয়াইফাই এক্সটেন্ডারের দাম কত?", "B202"),
    ("Which product is an outdoor camera?", "E505"),
    ("I need an ethernet cable", "H808"),
    ("Do you have a NAS storage device?", "G707"),
    ("firewall er dam koto?", "K111"),
    ("What is the warranty of K111?", "K111"),
    ("Which router is the entry level one?", "A101"),
    ("power backup UPS price", "L222"),
    ("indoor CCTV camera", "F606"),
    ("server rack cabinet", "M333"),
    ("PoE injector", "J909"),
]

TOP_K = 4

tmp = tempfile.mkdtemp()
xlsx = os.path.join(tmp, "catalog.xlsx")
wb = Workbook()
ws = wb.active
ws.title = "Products"
ws.append(HEADER)
for row in PRODUCTS:
    ws.append(row)
wb.save(xlsx)

print("Model load hocche, ektu opekkha koro...")
embedder = Embedder()
store = VectorStore(path=os.path.join(tmp, "chroma"))
count = ingest_document(xlsx, "catalog.xlsx", "xlsx", 1, embedder, store)
print(f"{count} ta chunk save holo\n")

ranks = []
for question, sku in QUESTIONS:
    results = retrieve(question, embedder, store, top_k=TOP_K)
    rank = next(
        (i for i, r in enumerate(results, start=1) if f"SKU: {sku}" in r["text"]),
        None,
    )
    ranks.append(rank)
    shown = f"rank {rank}" if rank else "MISS"
    print(f"[{shown:7}] {question}")

total = len(ranks)
top1 = sum(1 for r in ranks if r == 1)
hit = sum(1 for r in ranks if r is not None)
print()
print(f"Top-1 shothik : {top1}/{total}  ({100 * top1 // total}%)")
print(f"Top-{TOP_K} e ache : {hit}/{total}  ({100 * hit // total}%)")