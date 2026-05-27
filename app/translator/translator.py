import os
import json
import argostranslate.translate
import argostranslate.settings
from app.helpers.nlp_helper import clean_text, split_sentences, detect_language

PACKAGES_DIR = os.path.join(str(argostranslate.settings.data_dir), "packages")


def available_pairs():
    pairs = set()
    if not os.path.exists(PACKAGES_DIR):
        return pairs
    for folder in os.listdir(PACKAGES_DIR):
        meta_path = os.path.join(PACKAGES_DIR, folder, "metadata.json")
        if os.path.isfile(meta_path):
            with open(meta_path, encoding="utf-8") as f:
                meta = json.load(f)
            pairs.add((meta["from_code"], meta["to_code"]))
    return pairs


def available_languages():
    codes = set()
    for src, tgt in available_pairs():
        codes.add(src)
        codes.add(tgt)
    return codes


def translate_text(text, source_language, target_language):
    text = clean_text(text)

    if not text:
        raise ValueError("Text cannot be empty")

    if len(text) > 5000:
        raise ValueError("Text is too long. Maximum 5000 characters")

    langs = available_languages()

    if target_language not in langs:
        raise ValueError(
            f"Target language '{target_language}' is not installed. "
            "Run install_languages.py first."
        )

    detected = None
    if source_language == "auto":
        detected = detect_language(text)
        if detected not in langs:
            detected = "en"
        source_language = detected

    sentences = split_sentences(text)
    translated_sentences = []

    for sentence in sentences:
        if source_language == "en":
            result = argostranslate.translate.translate(sentence, "en", target_language)
        elif target_language == "en":
            result = argostranslate.translate.translate(sentence, source_language, "en")
        else:
            intermediate = argostranslate.translate.translate(sentence, source_language, "en")
            result = argostranslate.translate.translate(intermediate, "en", target_language)
        translated_sentences.append(result)

    return {
        "translated_text": " ".join(translated_sentences),
        "detected_language": detected,
        "source_language": source_language,
        "char_count": len(text)
    }
