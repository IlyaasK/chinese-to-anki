import requests
from hanzipy.decomposer import HanziDecomposer
from pypinyin import pinyin, Style
from gtts import gTTS
import os
import time

class RemoteDictionary:
    def __init__(self, cache_dir="cache"):
        self.cache_dir = cache_dir
        self.decomposer = HanziDecomposer()
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir)
        
    def get_pinyin(self, text):
        # Use pypinyin to get pinyin with tone marks
        pinyin_list = [p[0] for p in pinyin(text, style=Style.TONE)]
        return " ".join(pinyin_list)

    def get_definition(self, text):
        # We still need a source for definitions.
        # Since we don't have a local dictionary readily available without a huge download,
        # we will rely on what we extract from the PDF or a simple placeholder.
        # However, for the vocabulary cards, the PDF *contains* the definition.
        # So this method might be used for fallbacks or enrichment if needed.
        return None 

    def get_decomposition(self, character):
        try:
            # simple decomposition for now
            decomposition = self.decomposer.decompose(character)
            # failure case
            if not decomposition:
                # try to return components if available
                return "No decomposition found"
            
            if isinstance(decomposition, dict):
                 # Prefer 'radical' or 'once' decomposition
                 parts = decomposition.get('radical') or decomposition.get('once') or []
                 if parts:
                     return f"Breakdown: {' + '.join(parts)}"
                 return f"Graphical: {' + '.join(decomposition.get('graphical', []))}"
            return str(decomposition)
        except Exception as e:
            return f"Error: {e}"

    def generate_audio(self, text, filename):
        path = os.path.join(self.cache_dir, filename)
        if os.path.exists(path):
            return path
        
        try:
            tts = gTTS(text=text, lang='zh-cn')
            tts.save(path)
            return path
        except Exception as e:
            print(f"Error generating audio for {text}: {e}")
            return None

    def get_wiktionary_link(self, text):
        return f"https://en.wiktionary.org/wiki/{text}"
