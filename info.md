 enumero aquí algunas mejoras que comentamos, las cuales, por supuesto, tendremos que analizar, valorar su viabilidad y cuales cometeremos en el TFG y definir los requisitos concretos en cada caso. Entiendo que la 1, 2 y 3 son obligatorias (con matices); la 4 muy deseable; y el resto, iremos viendo:

1. GENERALIZACIÓN de la herramienta para que pueda ser aplicada en contextos diferentes a los ODS, aunque con la misma estructura: X Objetivos (goals) con Yx sub-objetivos (metas/targets) cada uno. Para ello, yo identifico tres partes separadas:
 - Preparación de datos de training (objetivos+metas) y parametrización: cómo el usuario va a suministrar esta información a la herramienta, es decir, estructura de los datos, parámetros configurables, etc ...con independencia de la interfaz gráfica concreta)
 - Fase de entrenamiento: adaptar la metodología a esta nueva estructura variable de datos de entrenamiento para generar el modelo.
 - Fase de Test: adaptar la fase en la que se somete un documento a la herramienta para obtener la afinidad.
 - Salida: adaptar la salida a la nueva estructura variable.

En esta parte no incluyo nada de la parte gráfica, sólo adaptar la herramienta a la nueva estructura de datos variable.

2. ACTUALIZACIÓN DEL CÓDIGO: El código tiene ya unos meses y es posible que algunas librerías ya hayan mejorado. Incluso si detectamos partes en las que podemos mejorar el código o la eficiencia usando otras soluciones, podemos ir incluyéndolas.

3. INTERFAZ (WEB) DE USUARIO: Tendremos que ver cómo implementar la interfaz, que creo que debería ser web, y que debería permitir: 
 - Generar un nuevo modelo: cargar una nueva base de objetivos/metas, establecer los parámetros necesarios y almacenar el modelo)
 - Realizar el test de afinidad de un documento usando un modelo anteriormente entrenado: seleccionar un modelo, subir el documento PDF y generar la salida (CSV)
 - Mostrar los resultados gráficos.

4. API: Lo ideal es que la comunicación con la herramienta (incluida la comunicación de la interfaz web) se haga mediante una API, que sería una evolución de la que ya tenemos: https://sdg-api.upo.es/apidocs

5. MEJORA DEL PREPROCESADO DE LOS DOCUMENTOS DE TEST: La herramienta trata los datos de entrada como texto plano, que divide en frases para aplicar la metodología. Para ello, como preprocesado, tiene que pasear el PDF de entrada, y eso no funciona muy bien con PDF con mucho formato (columnas, encabezados, …).

6. INCLUIR MÁS IDIOMAS (al menos el español): Entiendo que, aunque la metodología no varía, las librerías usadas para “tokenizar” y etiquetar palabras son concretas para el inglés. Habría que ver si hay versiones para español. Y otra posibilidad es aplicar preprocesado para traducir el texto antes de someterlo al test.

7. SENTIDO/POLARIDAD DE LA AFINIDAD: Actualmente la herramienta cuantifica la relación entre el documento de test y el modelo (objetivos/metas), pero no identifica si esa relación es positiva (a favor) o negativa (en contra). Quizás podríamos introducir alguna técnica que nos identifique la polaridad o sentido respecto a cada objetivo (para aquellos que muestran una alta afinidad, por ejemplo). Esto podría ser un postprocesado.

8. MEJORA DE LA PRECISIÓN: Este es un tema complejo, pero es posible que durante el trabajo detectemos puntos de mejora en el cálculo de las métricas o en otros aspectos que pueden mejorar la precisión de la herramienta
