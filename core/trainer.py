import pandas as pd
import numpy as np
import joblib
from collections import Counter
from core.processor import TextProcessor 

class ModelTrainer:
    def __init__(self, processor: TextProcessor, window_size=5):
        self.processor = processor
        self.k = window_size
        self.model_data = {}

    def _extract_ngrams(self, tokens, n, tag):
        return [( " ".join(tokens[i:i+n]), tag ) for i in range(len(tokens)-n+1)]

    def _extract_cooccurrences(self, tokens, bigrams_list):
        coocs = []
        bigram_set = set(bigrams_list)
        n = len(tokens)
        for i in range(n):
            start = max(0, i - self.k)
            end = min(n, i + self.k + 1)
            for j in range(start, end):
                if i != j:
                    pair = f"{tokens[i]} {tokens[j]}"
                    if pair not in bigram_set:
                        coocs.append((pair, "COC"))
        return coocs

    def _process_text_features(self, text):
        tagged_tokens = self.processor.clean_text(text)
        tokens = self.processor.get_only_lemmas(tagged_tokens)
        tokens = [t for t in tokens if len(t) > 2 and t.isalpha()]
        if not tokens: return Counter()

        ind_terms = [(t, "1G") for t in tokens]
        grams_2 = self._extract_ngrams(tokens, 2, "2G")
        grams_3 = self._extract_ngrams(tokens, 3, "3G")
        coocs = self._extract_cooccurrences(tokens, [t[0] for t in grams_2])
        
        return Counter(ind_terms + grams_2 + grams_3 + coocs)

    def _calculate_discriminability(self, df_matrix, p_concepts):
        row_sums = df_matrix.sum(axis=1).replace(0, 1)
        prob_matrix = df_matrix.div(row_sums, axis=0)
        log_matrix = np.log10(prob_matrix.replace(0, np.nan)).fillna(0)
        entropy = -(prob_matrix * log_matrix).sum(axis=1)
        
        max_entropy = np.log10(p_concepts) if p_concepts > 1 else 1
        discriminability = 1 - (entropy / max_entropy)
        return np.round(discriminability, 6)

    def _calculate_importance(self, df_matrix, discriminability):
        df_bool = (df_matrix > 0).astype(int)
        df_counts = df_bool.groupby(level=1).sum() 
        e = df_counts.loc["1G"] if "1G" in df_counts.index else pd.Series(0, index=df_counts.columns)
        coc = df_counts.loc["COC"] if "COC" in df_counts.index else pd.Series(0, index=df_counts.columns)
        
        p_1g = e
        p_2g = e * (e - 1) / 2
        p_3g = e * (e - 1) * (e - 2) / 6
        p_sum = (p_1g + p_2g + p_3g + coc).replace(0, 1) 
        
        specificity = { "1G": p_1g/p_sum, "2G": p_2g/p_sum, "3G": p_3g/p_sum, "COC": coc/p_sum }
        df_importance = pd.DataFrame(index=df_matrix.index, columns=df_matrix.columns)
        
        for tag in ["1G", "2G", "3G", "COC"]:
            if tag in df_matrix.index.get_level_values(1):
                mask = df_matrix.index.get_level_values(1) == tag
                val_spec = specificity[tag].values 
                val_disc = discriminability[mask].values.reshape(-1, 1) 
                df_importance.loc[mask] = df_bool[mask].values * val_spec * val_disc
                
        # Arreglo del FutureWarning de Pandas
        df_importance = df_importance.fillna(0.0).infer_objects(copy=False)
        return df_importance.loc[(df_importance != 0).any(axis=1)].round(6)

    def train(self, df_input, concept_col="Concept", text_col="Description"):
        print(f"Iniciando entrenamiento para {len(df_input)} conceptos...")
        df_input["features"] = df_input[text_col].astype(str).apply(self._process_text_features)
        
        df_matrix = pd.DataFrame(df_input["features"].tolist()).fillna(0).T
        df_matrix.index = pd.MultiIndex.from_tuples(df_matrix.index, names=["term", "tag"])
        df_matrix.columns = df_input[concept_col].astype(str).tolist()
        
        discriminability = self._calculate_discriminability(df_matrix, len(df_input))
        df_importance = self._calculate_importance(df_matrix, discriminability)
        
        # --- CÁLCULO CIENTÍFICO: AFINIDAD DE REFERENCIA (DENSIDAD COMPLETA) ---
        reference_affinities = {}
        for _, row in df_input.iterrows():
            concepto = str(row[concept_col])
            texto_original = str(row[text_col])
            
            # 1. Obtenemos TODAS las combinaciones (1G, 2G, 3G, COC) igual que en el tester
            counter_features = self._process_text_features(texto_original)
            
            # 2. Obtenemos los tokens sueltos para saber la longitud real de la frase
            tokens = [t for t in self.processor.get_only_lemmas(self.processor.clean_text(texto_original)) if len(t) > 2 and t.isalpha()]
            
            if tokens and counter_features:
                # Nos quedamos solo con las features que existen en la matriz de importancia
                terminos_validos = {k: v for k, v in counter_features.items() if k in df_importance.index}
                
                if terminos_validos:
                    frecuencias = pd.Series(terminos_validos)
                    frecuencias.index = pd.MultiIndex.from_tuples(frecuencias.index, names=["term", "tag"])
                    
                    # Calculamos densidad y multiplicamos por los pesos
                    densidad = frecuencias / len(tokens)
                    pesos = df_importance.loc[densidad.index]
                    reference_affinities[concepto] = pesos.multiply(densidad, axis=0)[concepto].sum()
                else: 
                    reference_affinities[concepto] = 0.0
            else: 
                reference_affinities[concepto] = 0.0
                
        # Jerarquía para referencias (Para que cuadre con tester)
        jerarquia_ref = {}
        for concepto, valor in reference_affinities.items():
            if "." in concepto:
                padre = concepto.split(".")[0]
                jerarquia_ref[padre] = jerarquia_ref.get(padre, 0.0) + valor
            jerarquia_ref[concepto] = valor
            
        jerarquia_ref = {k: (v if v > 0.0001 else 0.0001) for k, v in jerarquia_ref.items()}

        self.model_data = {
            "concepts": df_matrix.columns.tolist(),
            "importance_matrix": df_importance, 
            "trained_language": self.processor.lang,
            "reference_affinities": jerarquia_ref
        }
        print("Entrenamiento finalizado y modelo en memoria.")

    def save_model(self, filepath):
        joblib.dump(self.model_data, filepath)