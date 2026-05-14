# ☕ c0ffee---a-byt3-de-x6-generation

## CSV Extraction & Normalisation Module

This module takes raw café transaction data (CSV files) and prepares it for database storage. It's part of the ETL pipeline — specifically the "Extract" and "Transform" stages.

---

### 🔧 What It Does

1. **Extracts data**  
   - Scans the `./CSV/` folder for all `.csv` files  
   - Accepts even messy raw files without column headers  

2. **Cleans the data**  
   - Strips out sensitive info like customer names and card numbers  

3. **Transforms the structure**  
   - Splits out basket items so each row is a single product  
   - Assigns a unique `orderGUID` to every transaction  
   - Generates a `locationID` for each branch (e.g., CH4942 for Chesterfield)  

4. **Normalises it for the database**  
   - Outputs **3 CSVs in Folder (output)**, ready for 3NF-style relational database loading:
     - `location.csv` — holds each branch’s unique location ID  
     - `transaction.csv` — 1 row per order (with GUID, timestamp, total, payment method)  
     - `basket.csv` — all the individual products per order  

5. **Logs problems**  
   - Any file that can’t be processed cleanly will have details saved to `etl_errors.log`

---

### 🚀 How To Use It

1. Drop your raw CSV files into the `CSV/` folder  
2. Run the extractor from the terminal:  

   ```bash
   python extract_csv.py
