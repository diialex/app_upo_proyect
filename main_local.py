import os
import pandas as pd
from core.processor import TextProcessor
from core.trainer import ModelTrainer
from core.tester import ModelTester

def main():
    print("=== INICIANDO TEST DE INTEGRACIÓN DEL TFG ===")
    
    # 1. Definir rutas de archivos (AJUSTA ESTAS RUTAS A TUS ARCHIVOS REALES)
    ruta_excel = "docs/ODS_Goals_Target_v2.xlsx" # O el de los ODS
    ruta_pdf = "docs/ODS_Targets_186.pdf" # El documento que quieres evaluar
    ruta_modelo = "models/modelo_prueba.joblib"
    
    # Crear carpeta de modelos si no existe
    if not os.path.exists("models"):
        os.makedirs("models")

    # ==========================================
    # FASE 1: PREPARACIÓN Y ENTRENAMIENTO
    # ==========================================
    print("\n[FASE 1] Cargando el procesador lingüístico (spaCy)...")
    # Instanciamos el procesador en inglés (cambia a 'es' si tu Excel está en español)
    procesador = TextProcessor(lang="en")
    
    print(f"\n[FASE 1] Leyendo Excel de entrenamiento: {ruta_excel}")
    # OJO: Ajusta skiprows o sheet_name según cómo sea tu Excel
    df_entrenamiento = pd.read_excel(ruta_excel, sheet_name=0, skiprows=0) # Asegúrate de que las columnas sean Concept y Description
    
    print("\n[FASE 1] Entrenando el modelo...")
    entrenador = ModelTrainer(processor=procesador, window_size=5)
    
    # Asegúrate de que las columnas coinciden con las de tu Excel
    entrenador.train(df_input=df_entrenamiento, concept_col="Concept", text_col="Description")
    
    print("\n[FASE 1] Guardando el artefacto del modelo...")
    entrenador.save_model(ruta_modelo)

    # ==========================================
    # FASE 2: TESTEO Y AFINIDAD
    # ==========================================
    print("\n[FASE 2] Iniciando el Tester con el modelo recién guardado...")
    tester = ModelTester(model_path=ruta_modelo, processor=procesador)
    
    print(f"\n[FASE 2] Analizando PDF y calculando afinidades: {ruta_pdf}")
    # Esto leerá el PDF, limpiará las tablas, extraerá las frases y cruzará con la matriz
    resultados_afinidad = tester.calculate_document_affinity(ruta_pdf)
    
    # ==========================================
    # FASE 3: RESULTADOS
    # ==========================================
    print("\n=== RESULTADOS FINALES DE AFINIDAD ===")
    # Ordenamos los resultados de mayor a menor afinidad
    resultados_ordenados = sorted(resultados_afinidad.items(), key=lambda item: item[1], reverse=True)
    
    for concepto, afinidad in resultados_ordenados:
        # Solo imprimimos los que tengan algo de afinidad para no saturar la pantalla
        if afinidad > 0:
            print(f"Concepto [{concepto}]: {afinidad:.6f}")
            
    print("\n¡Test de integración completado con éxito!")

if __name__ == "__main__":
    main()
