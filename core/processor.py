import spacy
import logging
from spacy.lang.en.stop_words import STOP_WORDS as STOP_WORDS_EN
from spacy.lang.es.stop_words import STOP_WORDS as STOP_WORDS_ES

class TextProcessor:
    def __init__(self, lang="en", extra_stopwords=None):
        self.lang = lang
        self.model_name = "en_core_web_sm" if lang == "en" else "es_core_news_sm"
        
        try:
            self.nlp = spacy.load(self.model_name, disable=["ner", "parser"])
            logging.info(f"Modelo {self.model_name} cargado correctamente.")
        except OSError:
            logging.error(f"Modelo no encontrado. Ejecuta: python -m spacy download {self.model_name}")
            raise

        self.stopwords = STOP_WORDS_EN if lang == "en" else STOP_WORDS_ES
        if extra_stopwords:
            self.stopwords = self.stopwords.union(extra_stopwords)

    def clean_text(self, text):
        """Transforma texto bruto en una lista de (lema, pos)."""
        if not isinstance(text, str) or not text.strip():
            return []

        doc = self.nlp(text)
        tokens_validados = [
            (token.lemma_.lower(), token.pos_)
            for token in doc
            if token.is_alpha
            and len(token.text) > 3
            and token.lemma_.lower() not in self.stopwords
            and token.pos_ in {"NOUN", "VERB", "ADJ", "ADV"}
        ]
        return tokens_validados

    def get_only_lemmas(self, tokens_tagged):
        """Auxiliar para extraer solo la palabra sin la etiqueta gramatical."""
        return [lemma for lemma, tag in tokens_tagged]
