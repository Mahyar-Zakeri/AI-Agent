import logging
import re

from fastapi import Depends
from hazm import Normalizer
from rapidfuzz import fuzz, process
from sqlalchemy.orm import Session

from model.zoody import Document
from database.postgres import get_db

logger = logging.getLogger(__name__)


class TextPreprocessing:

    def __init__(self, dataset_file, document_window=100):
        self.normalizer = Normalizer()
        self.dataset_file = dataset_file
        self.valid_words = {}
        self.load_dataset()
        self.document_words = {}
        self.document_window = document_window
        self.load_document_words(next(get_db()))

    def load_dataset(self):
        with open(self.dataset_file) as f:
            temp = f.read().splitlines()
            for word in temp:
                if len(word) > 2:
                    self.valid_words[word] = 0
        logger.warning("words loaded!")

    def load_document_words(self, db: Session):
        counter = 0
        while True:
            documents = db.query(Document).offset(counter).limit(counter + self.document_window).all()
            if len(documents) == 0:
                logger.warning("all Documents loaded!")
                return
            for document in documents:
                account_id = document.account_id
                if account_id not in self.document_words.keys():
                    self.document_words[account_id] = []
                words = set(self.tokenize_text(document.content))
                logger.warning(words)
                self.document_words[document.account_id] += list(words)
            counter += self.document_window

    def autocorrect(self, message, account_id, threshold=80):
        words = self.tokenize_text(message)
        logger.warning(f"words autocorrected: {words}")
        logger.warning(f"start to find similar word: {self.document_words[account_id]}")
        corrected_words = []
        for word in words:
            if len(word) < 3 or self.is_valid_words(word):
                continue
            match, score, _ = process.extractOne(
                word,
                self.document_words[account_id],
                scorer=fuzz.ratio
            )
            logger.warning(f"word: {word}, score: {score}, match: {match}")
            if score >= threshold and (score != 1 or match != word):
                corrected_words.append((word, match))

        if len(corrected_words) > 0:
            for word, match in corrected_words:
                message = message.replace(word, match)
        return message

    @staticmethod
    def tokenize_text(text):
        result = re.findall(r"\w+", text, re.UNICODE)
        words = []
        for word in result:
            if len(word) > 2:
                words.append(word)
        return words

    def is_valid_words(self, text):
        try:
            _ = self.valid_words[text]
            return True
        except KeyError:
            return False

    def clean_text(self, text, account_id=None):
        logger.warning(f"Cleaning text for {account_id},\n{text}")
        text = self.normalize(text)
        logger.warning(f"Cleaning text for {account_id},\n{text}")
        text = self.remove_bad_chars(text)
        logger.warning(f"Cleaning text for {account_id},\n{text}")
        if account_id is not None:
            text = self.autocorrect(text, account_id)
            logger.warning(f"Cleaning text for {account_id},\n{text}")
            text = self.normalize(text)
            logger.warning(f"Cleaning text for {account_id},\n{text}")
            text = self.remove_bad_chars(text)
            logger.warning(f"Cleaning text for {account_id},\n{text}")
        return text

    def normalize(self, text):
        return self.normalizer.normalize(text)

    def remove_bad_chars(self, text):
        text = re.sub(f'[،٪؟\?!*•♪×)(🇮🇷÷»🇮«^,🇫&$:🇦;٫@.=\n""؛+|#–…+“”:)))(/]', " ", text)
        text = text.replace("-", " ")
        text = text.replace("_", " ")
        text = re.sub(r'\s*[A-Za-z]+\b', ' ', text)
        return text


text_preprocessor = TextPreprocessing(dataset_file='datasets/distinct_words.txt')
