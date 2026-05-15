# 🧠 Semantic Core - Motor de Afinidad Semántica Generalizado

![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat-square&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-RESTful-009688?style=flat-square&logo=fastapi)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker)
![NLP](https://img.shields.io/badge/NLP-spaCy%20%7C%20NLTK-FF9900?style=flat-square)

Este repositorio contiene el código fuente de una arquitectura de software Full-Stack desarrollada como Trabajo de Fin de Grado (TFG). El sistema permite calcular la afinidad semántica entre documentos extensos (PDF) y modelos de referencia genéricos (Excel) mitigando el sesgo de longitud documental.

## 🚀 Novedades y Mejoras Arquitectónicas

El proyecto ha evolucionado de ser un script de experimentación local a una arquitectura modular orientada a servicios (SOA):

1. **Generalización (Data Contracts):** El motor es agnóstico al dominio. Puede recibir cualquier archivo estructurado en Conceptos y Descripciones (ej. `NASA_Goals.xlsx`) para generar un modelo propio.
2. **Actualización del Stack NLP:** Se sustituyó la dependencia heredada de Java (Stanford POS Tagger) por un pipeline moderno basado en **spaCy**. Esto introduce la **lematización** y habilita el uso **multi-idioma** nativo (Español/Inglés).
3. **Optimización Matemática:** Los cálculos de entropía, discriminabilidad y extracción de N-gramas se han refactorizado con **NumPy** y **Pandas**, logrando modelos serializados ultraligeros.
4. **Mejora del Preprocesado de PDFs:** Implementación de filtros con `pdfplumber` que detectan y aíslan contenido tabular o ruidoso, evitando que corrompa la semántica del texto.
5. **Mitigación de Sesgos:** Transición de cálculos aditivos a **densidad semántica media por oración**, permitiendo comparar de forma estandarizada PDFs de distinta longitud.
6. **API Asíncrona e Interfaz Web:** Desarrollo de un Backend reactivo con **FastAPI** y un Frontend dinámico en **Vanilla JS y Bootstrap 5** para la renderización de *Dashboards* interactivos.

## 📂 Arquitectura del Proyecto

El sistema está estructurado bajo principios de alta cohesión y bajo acoplamiento:

* `core/processor.py`: Motor NLP (limpieza de texto, stopwords y lematización).
* `core/trainer.py`: Motor de entrenamiento matemático (generación de matrices de entropía/importancia).
* `core/tester.py`: Motor de auditoría (extracción de PDF y evaluación de densidad semántica).
* `api.py`: Servidor FastAPI, endpoints RESTful y gestión de colas en segundo plano (*BackgroundTasks*).
* `templates/` & `static/`: Cliente web SPA (Single Page Application) y visualización gráfica.

## 🛠️ Instalación y Despliegue

La aplicación está diseñada para ejecutarse en entornos inmutables mediante contenedorización, evitando problemas de dependencias con compiladores de C++ o librerías lingüísticas.

### Opción A: Despliegue con Docker (Recomendado)

1. Clonar el repositorio:
   ```bash
   git clone [https://github.com/tu-usuario/ARD_TAD_TFG.git](https://github.com/tu-usuario/ARD_TAD_TFG.git)
   cd ARD_TAD_TFG
