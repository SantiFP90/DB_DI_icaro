# Apuntes de Data Engineering — ICARO

Repositorio personal para organizar y ampliar los apuntes del curso de Data Engineering en Azure.

## Contenido

- [Libro completo en PDF](libro/Libro_Data_Engineering.pdf): edición imprimible acumulativa, con índice, figuras y numeración continua.
- [Fuente única en Markdown](libro/Libro_Data_Engineering.md): manuscrito canónico de las Clases 1–5, checkpoint, apéndice y referencias.
- [Continuidad editorial](libro/CONTINUIDAD.md): reglas para ampliar el mismo libro sin crear volúmenes separados.
- [Generador del PDF](libro/generar_pdf.py): al ejecutarlo desde la raíz, reemplaza `Libro_Data_Engineering.pdf` a partir del manuscrito completo.
- [Curso web interactivo](curso-data-engineering.html): guía navegable con ejercicios locales de SQL, ETL/ELT, JSON y arquitectura.

## Cómo se organiza

El libro tiene una sola fuente Markdown y un solo PDF canónicos. Cada clase futura se agrega al final de `libro/Libro_Data_Engineering.md`, actualizando su índice y continuidad; luego `python libro/generar_pdf.py` regenera y sobrescribe el PDF completo, desde la página 1. No se crean archivos por volumen ni se rehace a mano el contenido previo.

## Fuentes

Los apuntes se preparan a partir de las presentaciones de ICARO, notas complementarias y ejercicios de clase. Las presentaciones, el notebook y los CSV fuente no se redistribuyen en este repositorio. El libro incorpora seis imágenes compartidas: cuatro cómics didácticos y dos referencias de arquitectura, preservando sus marcas y pies. La práctica de la Clase 2 contiene campos de nombres y correos; por privacidad, aquí solo se comparten resultados agregados y ejemplos sin datos personales.

## Licencia y uso

Apuntes personales de estudio. El material de terceros conserva sus respectivos derechos y no se incluye aquí salvo que se indique expresamente.
