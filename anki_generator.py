import genanki
import random

class AnkiGenerator:
    def __init__(self, deck_name, model_name):
        self.deck_id = random.randrange(1 << 30, 1 << 31)
        self.model_id = random.randrange(1 << 30, 1 << 31)
        self.deck_name = deck_name
        self.model_name = model_name
        
        self.model = genanki.Model(
            self.model_id,
            self.model_name,
            fields=[
                {'name': 'Hanzi'},
                {'name': 'Pinyin'},
                {'name': 'Meaning'},
                {'name': 'Audio'},
                {'name': 'Example Sentence'},
                {'name': 'Sentence Audio'},
                {'name': 'Radical Decomposition'},
                {'name': 'Wiktionary Link'},
            ],
            templates=[
                {
                    'name': 'Card 1',
                    'qfmt': '<div class="hanzi">{{Hanzi}}</div>',
                    'afmt': '{{FrontSide}}<hr id="answer"><div class="pinyin">{{Pinyin}}</div><div class="meaning">{{Meaning}}</div><div class="audio">{{Audio}}</div><div class="sentence">{{Example Sentence}} <br> {{Sentence Audio}}</div><div class="radical">{{Radical Decomposition}}</div><div class="wiki"><a href="{{Wiktionary Link}}">Wiktionary</a></div>',
                },
            ],
            css="""
            .card {
                font-family: arial;
                font-size: 20px;
                text-align: center;
                color: black;
                background-color: white;
            }
            .hanzi {
                font-size: 40px;
                font-weight: bold;
            }
            .pinyin {
                font-size: 24px;
                color: #555;
            }
            .meaning {
                font-size: 20px;
                margin-top: 10px;
            }
            """
        )
        self.deck = genanki.Deck(self.deck_id, self.deck_name)

    def add_note(self, hanzi, pinyin, meaning, audio_path, sentence, sentence_audio_path, radical, wiki_link):
        note = genanki.Note(
            model=self.model,
            fields=[hanzi, pinyin, meaning, f"[sound:{audio_path}]" if audio_path else "", sentence, f"[sound:{sentence_audio_path}]" if sentence_audio_path else "", radical, wiki_link]
        )
        self.deck.add_note(note)

    def save_package(self, output_file, media_files=None):
        package = genanki.Package(self.deck)
        if media_files:
            package.media_files = media_files
        package.write_to_file(output_file)
