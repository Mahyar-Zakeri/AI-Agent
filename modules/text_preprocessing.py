import re

from hazm import Normalizer


class TextPreprocessing:

    def __init__(self):
        self.normalizer = Normalizer()

    def clean_text(self, text):
        text = self.normalize(text)
        text = self.remove_bad_chars(text)
        return text

    def normalize(self, text):
        return self.normalizer.normalize(text)

    def remove_bad_chars(self, text):
        text = re.sub(f'[،٪؟\?!*•♪×)(🇮🇷÷»🇮«^,🇫&$:🇦;٫@.=\n""؛+|#–…+“”:)))(/]', " ", text)
        text = text.replace("-", " ")
        text = text.replace("_", " ")
        text = re.sub(r'\s*[A-Za-z]+\b', ' ', text)
        return text


preprocessor = TextPreprocessing()
