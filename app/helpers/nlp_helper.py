import unicodedata
import re
import nltk
from langdetect import detect, LangDetectException


def clean_text(text):
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def split_sentences(text):
    try:
        sentences = nltk.sent_tokenize(text)
        return [s for s in sentences if s.strip()]
    except LookupError:
        nltk.download("punkt", quiet=True)
        nltk.download("punkt_tab", quiet=True)
        return nltk.sent_tokenize(text)


def detect_language(text):
    try:
        return detect(text)
    except LangDetectException:
        return "unknown"
