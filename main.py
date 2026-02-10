import os
import json
import logging
import argparse
import re
from datetime import datetime
from canvas_client import CanvasClient
from anki_generator import AnkiGenerator
from remote_dictionary import RemoteDictionary
import pdfplumber

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def load_config():
    with open('config.json', 'r') as f:
        return json.load(f)

def is_chinese_line(line):
    return any(u'\u4e00' <= char <= u'\u9fff' for char in line)

def extract_dialogue_and_translation(pdf_path):
    dialogue_entries = []     # List of {speaker, chinese}
    translation_entries = []  # List of {speaker, english}
    
    current_mode = None # "DIALOGUE", "TRANSLATION", "PINYIN"
    
    with pdfplumber.open(pdf_path) as pdf:
        full_text = ""
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                full_text += text + "\n"
    
    lines = full_text.split('\n')
    
    # Heuristic parsing
    # We assume Dialogue comes first, then Pinyin (skip), then Translation
    
    # Temporary buffers
    current_entry = None
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        if "Dialogue" in line and ":" in line: 
            # Dialogue header, e.g. "Dialogue 2-4:"
            current_mode = "DIALOGUE"
            continue
        if "Pinyin" in line and ("：" in line or ":" in line):
            current_mode = "PINYIN"
            continue
        if "Translation" in line and ("：" in line or ":" in line):
            current_mode = "TRANSLATION"
            continue
        if "Vocabulary" in line:
            current_mode = "VOCAB"
            continue
            
        if current_mode == "DIALOGUE":
            if ":" in line or "：" in line:
                # New speaker line
                parts = re.split(r'[:：]', line, 1)
                speaker = parts[0].strip()
                content = parts[1].strip()
                if is_chinese_line(content):
                    dialogue_entries.append({"speaker": speaker, "text": content})
            else:
                # Continuation of previous line? Or noise?
                if dialogue_entries and is_chinese_line(line):
                    dialogue_entries[-1]["text"] += " " + line

        elif current_mode == "TRANSLATION":
            if ":" in line or "：" in line:
                parts = re.split(r'[:：]', line, 1)
                speaker = parts[0].strip()
                content = parts[1].strip()
                # Check if it looks like English (latins)
                translation_entries.append({"speaker": speaker, "text": content})
            else:
                if translation_entries:
                     translation_entries[-1]["text"] += " " + line

    # Now verify alignment
    # Ideally len(dialogue_entries) == len(translation_entries)
    # We will try to zip them. If mismatch, we might have issues.
    # For now, simplistic zip.
    
    combined_dialogue = []
    min_len = min(len(dialogue_entries), len(translation_entries))
    if min_len < len(dialogue_entries):
        logging.warning(f"Translation count ({len(translation_entries)}) mismatch Dialogue count ({len(dialogue_entries)}). content might be misaligned.")
    
    for i in range(min_len):
        d = dialogue_entries[i]
        t = translation_entries[i]
        combined_dialogue.append({
            "speaker": d["speaker"],
            "chinese": d["text"],
            "english": t["text"]
        })
        
    return combined_dialogue

def extract_vocabulary(pdf_path):
    vocab_cards = []
    
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    if not row or len(row) < 2:
                        continue
                    
                    hanzi = row[0]
                    # cleanup newline
                    if hanzi: hanzi = hanzi.replace('\n', '')
                    
                    if not hanzi or not is_chinese_line(str(hanzi)):
                        continue
                        
                    pinyin_text = row[1] if len(row) > 1 else ""
                    pos = row[2] if len(row) > 2 else ""
                    definition = row[3] if len(row) > 3 else ""
                    
                    if pinyin_text: pinyin_text = pinyin_text.replace('\n', ' ')
                    if definition: definition = definition.replace('\n', ' ')
                    
                    vocab_cards.append({
                        "type": "vocabulary",
                        "hanzi": hanzi,
                        "pinyin": pinyin_text,
                        "definition": definition,
                        "pos": pos
                    })
    return vocab_cards

def find_sentence_for_vocab(vocab, dialogue_list):
    # Find a dialogue entry that contains the vocab
    for entry in dialogue_list:
        if vocab in entry['chinese']:
            return entry
    return None

def process_cards(dialogue_list, vocab_list, dictionary):
    processed_cards = []
    
    # Process Vocabulary
    for card in vocab_list:
        hanzi = card['hanzi']
        
        # Audio
        audio_filename = f"vocab_{hanzi}.mp3"
        # Sanitize
        audio_filename = "".join([c for c in audio_filename if c.isalnum() or c in (' ', '.', '_')]).strip()
        audio_path = dictionary.generate_audio(hanzi, audio_filename)
        
        wikilink = dictionary.get_wiktionary_link(hanzi)
        
        # Decomposition
        decomposition = []
        for char in hanzi:
            if u'\u4e00' <= char <= u'\u9fff':
                decomp = dictionary.get_decomposition(char)
                decomposition.append(f"{char}: {decomp}")
        decomposition_str = " <br> ".join(decomposition)

        # Find Example Sentence
        example = find_sentence_for_vocab(hanzi, dialogue_list)
        example_sentence = ""
        example_audio_path = ""
        
        if example:
            example_sentence = f"{example['chinese']}<br>({example['english']})"
            # Generate audio for the sentence
            sent_filename = f"sent_{hanzi}.mp3" # Unique enough? Maybe use hash? 
            # Actually, we should reuse the dialogue audio if we processed dialogue cards.
            # But here we generate fresh to be safe/simple.
            sent_filename = "".join([c for c in sent_filename if c.isalnum() or c in (' ', '.', '_')]).strip()
            example_audio_path = dictionary.generate_audio(example['chinese'], sent_filename)

        processed_cards.append({
            "hanzi": hanzi,
            "pinyin": card['pinyin'] if card.get('pinyin') else dictionary.get_pinyin(hanzi),
            "meaning": f"{card['pos']} {card['definition']}",
            "audio": audio_path,
            "sentence": example_sentence, 
            "sentence_audio": example_audio_path,
            "radical": decomposition_str,
            "wikilink": wikilink,
            "tags": ["Vocabulary"]
        })

    # Process Dialogue (Optional? User asked for "dialogue and vocabulary")
    # Let's create cards for sentences too, as user might want to memorize whole sentences.
    for entry in dialogue_list:
        hanzi = entry['chinese']
        english = entry['english']
        speaker = entry['speaker']
        
        audio_filename = f"dialogue_{speaker}_{hanzi[:5]}.mp3"
        audio_filename = "".join([c for c in audio_filename if c.isalnum() or c in (' ', '.', '_')]).strip()
        audio_path = dictionary.generate_audio(hanzi, audio_filename)
        
        processed_cards.append({
             "hanzi": hanzi,
             "pinyin": dictionary.get_pinyin(hanzi),
             "meaning": f"{speaker}: {english}", 
             "audio": audio_path,
             "sentence": "", 
             "sentence_audio": "",
             "radical": "",
             "wikilink": "",
             "tags": ["Dialogue"]
        })
            
    return processed_cards

def main():
    config = load_config()
    
    if config['CANVAS_TOKEN'] == "YOUR_CANVAS_TOKEN_HERE":
        logging.warning("Canvas Token not set. Using local PDF for testing.")
        pdfs = ["Dialogue and vocabulary 2-4-2.pdf"] 
        if not os.path.exists(pdfs[0]):
             logging.error("No local test file found.")
             return
        canvas = None
    else:
        try:
            canvas = CanvasClient(config['CANVAS_URL'], config['CANVAS_TOKEN'], config['COURSE_ID'])
            # Logic to get PDFs...
            pdfs = ["Dialogue and vocabulary 2-4-2.pdf"] # Forced for now until we enable download again
        except Exception as e:
            logging.error(f"Canvas error: {e}")
            return

    dictionary = RemoteDictionary()
    anki = AnkiGenerator(config['ANKI_DECK_NAME'], config['ANKI_MODEL_NAME'])

    download_dir = "downloads"
    media_files = []
    
    for pdf_path in pdfs:
        logging.info(f"Processing {pdf_path}...")
        
        dialogue_entries = extract_dialogue_and_translation(pdf_path)
        vocab_entries = extract_vocabulary(pdf_path)
        
        logging.info(f"Found {len(dialogue_entries)} dialogue lines and {len(vocab_entries)} vocab words.")
        
        cards_data = process_cards(dialogue_entries, vocab_entries, dictionary)
        
        # DEBUG: Print first 3 cards
        for i, card in enumerate(cards_data[:3]):
             logging.info(f"Card {i+1}: {card}")
             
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
                
    output_file = os.path.join(config['OUTPUT_DIR'], f"{config['ANKI_DECK_NAME']}.apkg")
    if not os.path.exists(config['OUTPUT_DIR']):
        os.makedirs(config['OUTPUT_DIR'])
        
    anki.save_package(output_file, media_files)
    logging.info(f"Deck saved to {output_file}")

if __name__ == "__main__":
    main()
