import time
import os
import shutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import main as anki_script
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')

WATCH_DIR = "/home/ilyaas/workspace/github.com/IlyaasK/chinese-to-anki/input_pdfs"
PROCESSED_DIR = "/home/ilyaas/workspace/github.com/IlyaasK/chinese-to-anki/processed_pdfs"

if not os.path.exists(WATCH_DIR):
    os.makedirs(WATCH_DIR)
if not os.path.exists(PROCESSED_DIR):
    os.makedirs(PROCESSED_DIR)

class PDFHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        if event.src_path.lower().endswith('.pdf'):
            logging.info(f"New PDF detected: {event.src_path}")
            # Give it a moment to finish writing
            time.sleep(2)
            self.process_pdf(event.src_path)

    def process_pdf(self, file_path):
        try:
            logging.info("Starting processing...")
            # We need to adapt the main script to accept a file path or just import logic
            # For now, let's call the logic directly since we imported main
            
            # Since main.py expects to run main(), which reads ALL PDFs in list or configured.
            # We should probably refactor main.py to accept an argument, 
            # OR we just copy logic here.
            # Let's import the specific functions.
            
            # 1. Setup
            config = anki_script.load_config()
            dictionary = anki_script.RemoteDictionary()
            anki = anki_script.AnkiGenerator(config['ANKI_DECK_NAME'], config['ANKI_MODEL_NAME'])
            media_files = []
            
            # 2. Extract
            dialogue_entries = anki_script.extract_dialogue_and_translation(file_path)
            vocab_entries = anki_script.extract_vocabulary(file_path)
            
            logging.info(f"Extracted {len(dialogue_entries)} dialogues and {len(vocab_entries)} vocab words.")
            
            # 3. Process
            cards_data = anki_script.process_cards(dialogue_entries, vocab_entries, dictionary)
            
            # 4. Add to Deck
            for card in cards_data:
                anki.add_note(
                    card['hanzi'],
                    card['pinyin'],
                    card['meaning'],
                    card['audio'],
                    card['sentence'],
                    card['sentence_audio'],
                    card['radical'],
                    card['wikilink']
                )
                if card['audio']: media_files.append(card['audio'])
                if card['sentence_audio']: media_files.append(card['sentence_audio'])
            
            # 5. Save
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            output_file = os.path.join(config['OUTPUT_DIR'], f"{config['ANKI_DECK_NAME']}_{timestamp}.apkg")
            if not os.path.exists(config['OUTPUT_DIR']):
                os.makedirs(config['OUTPUT_DIR'])
                
            anki.save_package(output_file, media_files)
            logging.info(f"Deck saved to {output_file}")
            
            # 6. Move file to processed
            filename = os.path.basename(file_path)
            shutil.move(file_path, os.path.join(PROCESSED_DIR, filename))
            logging.info(f"Moved source PDF to {PROCESSED_DIR}")

        except Exception as e:
            logging.error(f"Error processing {file_path}: {e}")

if __name__ == "__main__":
    observer = Observer()
    handler = PDFHandler()
    observer.schedule(handler, WATCH_DIR, recursive=False)
    logging.info(f"Monitoring {WATCH_DIR} for new PDFs...")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
