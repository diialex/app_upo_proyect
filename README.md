# Motor de Afinidad Semántica Generalizado (TFG)

Este repositorio contiene el núcleo refactorizado y modernizado del Trabajo de Fin de Grado para el cálculo de afinidad semántica entre documentos (PDF) y modelos de referencia genéricos (Excel).

## Novedades y Mejoras Arquitectónicas

El proyecto ha pasado de ser un script de experimentación a una arquitectura modular de software, cumpliendo con los siguientes objetivos:

1. **Generalización (Independencia de los ODS):** El motor ya no está acoplado a la Agenda 2030. Puede recibir cualquier archivo de referencia genérico (ej. `NASA_Goals_Targets.xlsx`) estructurado en Conceptos y Descripciones para generar un modelo propio.
2. **Actualización del Stack NLP:** Se ha eliminado la dependencia heredada de Java (NLTK + Stanford POS Tagger) sustituyéndola por un pipeline moderno basado en **spaCy**. Esto mejora drásticamente el rendimiento, introduce la **lematización** (en lugar del stemming básico) y habilita el uso **multidioma** (Español/Inglés).
3. **Optimización Matemática (Vectorización):** Los bucles anidados para la extracción de N-gramas, coocurrencias (ventanas deslizantes) y los cálculos de entropía/discriminabilidad se han refactorizado usando operaciones vectorizadas con **NumPy** y **Pandas**, reduciendo el tiempo de entrenamiento drásticamente.
4. **Mejora del Preprocesado de PDFs:** Implementación de un filtro inteligente usando `pdfplumber` que detecta y aísla el contenido tabular antes de dividir el documento en oraciones, evitando que los datos de las columnas corrompan la semántica del texto plano.
5. **Persistencia Unificada:** Sustitución de múltiples artefactos `.pickle` por un único empaquetado seguro en formato `.joblib`, facilitando la futura integración con servicios web.


## 📂 Arquitectura del Proyecto

La lógica principal se encuentra dividida en capas dentro del directorio `core/`:

* `core/processor.py`: Módulo NLP. Encargado de la limpieza de texto, stopwords y lematización (spaCy).
* `core/trainer.py`: Motor matemático. Transforma un Excel en una matriz de importancia (Ontología) calculando N-gramas, Coocurrencias y Entropía.
* `core/tester.py`: Motor de auditoría. Carga un modelo `.joblib`, limpia un PDF y calcula la afinidad exacta frase por frase.
* `main_local.py`: Script de integración para ejecutar el flujo completo por consola.
* 
## 🛠️ Instalación y Uso Local

1. Clonar el repositorio.
2. Crear un entorno virtual e instalar las dependencias:
   ```bash
   pip install pandas numpy spacy joblib pdfplumber nltk
   python -m spacy download en_core_web_sm
   # python -m spacy download es_core_news_sm (Para español)
# ARD_TAD_TFG
