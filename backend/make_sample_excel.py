from openpyxl import Workbook

wb = Workbook()
ws = wb.active
ws.title = "Products"
ws.append(["Product Name", "SKU", "Price", "Warranty", "Description"])
ws.append(["Alpha X200", "A101", "5000 BDT", "1 year", "Entry level wireless router"])
ws.append(["Beta B15", "B202", "7500 BDT", "2 years", "Dual band wifi extender"])
ws.append(["Gamma G7", "C303", "12000 BDT", "3 years", "Enterprise network switch 24 port"])
ws.append(["Delta D9", "D404", "3200 BDT", "6 months", "USB wifi adapter"])
ws.append(["Epsilon E5", "E505", "9800 BDT", "2 years", "Outdoor security camera"])
wb.save("sample_catalog.xlsx")
print("sample_catalog.xlsx toiri hoyeche")