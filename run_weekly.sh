#!/bin/bash

# Navigate to project directory
cd /home/ilyaas/workspace/github.com/IlyaasK/chinese-to-anki

# Activate Virtual Environment
source venv/bin/activate

# Run the script
# This script will scrape Canvas, download the PDF, and generate the APkg
python3 main.py >> automation.log 2>&1

# Optional: Push to AnkiConnect if installed? 
# For now, it just generates the file. User has to import or use AnkiConnect later.
