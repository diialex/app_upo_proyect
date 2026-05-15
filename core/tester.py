import joblib
import pandas as pd
import pdfplumber
import nltk
from core.processor import TextProcessor

nltk.download('punkt_tab', quiet=True)
nltk.download('punkt', quiet=True)

class ModelTester:
    def __init__(self, model_path: str, processor: TextProcessor):
        self.model_data = joblib.load(model_path)
        self.processor = processor
        self.importance_matrix = self.model_data["importance_matrix"]
        self.concepts = self.model_data["concepts"]
        
        if self.processor.lang != self.model_data["trained_language"]:
            raise ValueError("El idioma del TextProcessor no coincide.")

    def _extract_ngrams(self, tokens, n, tag):
        return [( " ".join(tokens[i:i+n]), tag ) for i in range(len(tokens)-n+1)]

    def _extract_cooccurrences(self, tokens, bigrams_list):
        coocs = []
        bigram_set = set(bigrams_list)
        n = len(tokens)
        for i in range(n):
            start = max(0, i - 5)
            end = min(n, i + 5 + 1)
            for j in range(start, end):
                if i != j:
                    pair = f"{tokens[i]} {tokens[j]}"
                    if pair not in bigram_set:
                        coocs.append((pair, "COC"))
        return coocs

    def _extract_text_from_pdf(self, pdf_path: str):
        sentences = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if not page_text: continue
                
                for table in page.find_tables():
                    extracted = table.extract(x_tolerance=5, y_tolerance=5)
                    if extracted:
                        for row in extracted:
                            if row:
                                row_str = " ".join([str(cell) for cell in row if cell is not None])
                                if row_str.strip():
                                    page_text = page_text.replace(row_str, "")
                
                for sent in nltk.sent_tokenize(page_text):
                    clean_sent = sent.replace("\n", " ").strip()
                    if len(clean_sent) > 10:
                        sentences.append(clean_sent)
        return sentences

    def _evaluate_sentence(self, sentence: str):
        tagged_tokens = self.processor.clean_text(sentence)
        tokens = self.processor.get_only_lemmas(tagged_tokens)
        tokens = [t for t in tokens if len(t) > 2 and t.isalpha()] 
        
        if not tokens:
            return pd.Series(0.0, index=self.concepts)
            
        ind_terms = [(t, "1G") for t in tokens]
        grams_2 = self._extract_ngrams(tokens, 2, "2G")
        grams_3 = self._extract_ngrams(tokens, 3, "3G")
        coocs = self._extract_cooccurrences(tokens, [t[0] for t in grams_2])
        
        all_features = ind_terms + grams_2 + grams_3 + coocs
        terminos_validos = [t for t in all_features if t in self.importance_matrix.index]
        
        if not terminos_validos:
            return pd.Series(0.0, index=self.concepts)
            
        frecuencias = pd.Series(terminos_validos).value_counts()
        frecuencias.index = pd.MultiIndex.from_tuples(frecuencias.index, names=["term", "tag"])
        
        pesos_modelo = self.importance_matrix.loc[frecuencias.index]
        afinidad_terminos = pesos_modelo.multiply(frecuencias, axis=0)
        
        return afinidad_terminos.sum(axis=0) / len(tokens)

    def calculate_document_affinity(self, pdf_path: str):
        sentences = self._extract_text_from_pdf(pdf_path)
        resultados_frases = []
        
        # BLINDAJE NLP: Si una frase es ilegible, no rompemos todo el documento
        for sent in sentences:
            try:
                afinidad = self._evaluate_sentence(sent)
                resultados_frases.append(afinidad)
            except Exception as e:
                print(f"Aviso: Frase ignorada por ruido en caracteres: {str(e)}")
                continue
            
        if not resultados_frases:
            return {c: 0.0 for c in self.concepts}
            
        df_resultados = pd.DataFrame(resultados_frases)
        afinidad_base = df_resultados.mean(axis=0).to_dict() #.mean en lugar de .sum para normalizar por número de frases 
        
        afinidad_final = {}
        for concepto, puntuacion in afinidad_base.items():
            concepto_str = str(concepto)
            if "." in concepto_str:
                padre = concepto_str.split(".")[0]
                afinidad_final[concepto_str] = puntuacion + afinidad_base.get(padre, 0.0)
            else:
                afinidad_final[concepto_str] = puntuacion
                
        return afinidad_final