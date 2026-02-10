import pdfplumber

def test_table_extraction(pdf_path):
    print(f"Extracting tables from {pdf_path}...")
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            print(f"--- Page {i+1} Tables ---")
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    print(row)
            if not tables:
                print("No tables found on this page.")

if __name__ == "__main__":
    test_table_extraction("Dialogue and vocabulary 2-4-2.pdf")
