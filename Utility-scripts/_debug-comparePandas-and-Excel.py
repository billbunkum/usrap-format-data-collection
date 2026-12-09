# COMPARE PANDAS AND EXCEL SCRIPT

# Tries to compare file exported from FORMAT SCRIPT and same file AFTER it's been OPENED and then SAVED in EXCEL
# Saving in Excel seems to change the ENCODING types

# START FILE

pandas_path = "from_pandas.csv"
excel_path = "saved_excel.csv"

with open(pandas_path, "rb") as f1, open(excel_path, "rb") as f2:
  b1, b2 = f1.read(), f2.read()

# INITIAL SEARCH 
print("Exact byte match", b1 == b2)
print("Pandas first 120 bytes", b1[:120])
print("Excel first 120 bytes", b2[:120])
print("Pandas line count", len(b1.splitlines()))
print("Excel line count", len(b2.splitlines()))

# FIND EXACT BYTE MISMATCH
for idx, (byte1, byte2) in enumerate(zip(b1, b2)):
  if byte1 != byte2:
    line_num = b1[:idx].count(b"\n") + 1
    print(f"First diff at byte {idx} (approx line {line_num}):")
    print("  Pandas:", b1[max(0, idx - 30) : idx + 30])
    print("  Excel :", b2[max(0, idx - 30) : idx + 30])
    break
else:
  if len(b1) != len(b2):
    print(f"Lengths differ: pandas={len(b1)}, excel={len(b2)}")

# DIGGING DEEPER INTO ROW 2
p_lines = b1.splitlines()
e_lines = b2.splitlines()

print("Pandas header commas:", p_lines[0].count(b","))
print("Excel  header commas:", e_lines[0].count(b","))
print("Pandas row 2  commas:", p_lines[1].count(b","))
print("Excel  row 2  commas:", e_lines[1].count(b","))
print("Pandas row 2:", p_lines[1])
print("Excel  row 2:", e_lines[1])

# END FILE