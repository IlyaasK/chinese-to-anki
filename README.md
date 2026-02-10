# Chinese Canvas to Anki Automation

Automate the creation of Anki flashcards from your Chinese course PDFs.

## How it Works

Since direct Canvas API access is restricted, the tool uses a **Folder Watcher** workflow:

1.  You drop a weekly PDF into the `input_pdfs` folder.
2.  The script automatically detects it.
3.  It extracts vocabulary, pinyin, definitions, and dialogue.
4.  It generates audio for words and sentences.
5.  It creates a ready-to-import `.apkg` file in the `decks` folder.

## Setup

1.  **Install Dependencies**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```

## Usage

1.  **Start the Watcher**:
    Open a terminal and run:

    ```bash
    source venv/bin/activate
    python3 watch_folder.py
    ```

    Keep this terminal open. It will monitor for new files.

2.  **Process a PDF**:
    - Download your weekly PDF from Canvas.
    - Move/Copy the PDF into the `input_pdfs` folder.
    - The terminal will indicate when the deck is saved.

3.  **Import to Anki**:
    - Open Anki.
    - Import the `.apkg` file from the `decks` folder.

## Configuration

- `config.json`: Stores configuration for Anki deck names and paths.
