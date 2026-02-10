import pdfplumber
import sys

def analyze_pdf(pdf_path):
    print(f"Analyzing {pdf_path}...")
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                print(f"--- Page {i+1} ---")
                text = page.extract_text()
                if text:
                    print(text)
                else:
                    print("[No text extracted]")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    analyze_pdf("Dialogue and vocabulary 2-4-2.pdf")
