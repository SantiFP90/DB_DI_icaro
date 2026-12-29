# Continuidad editorial — Libro completo de Data Engineering

## Fuente y PDF canónicos

- **Manuscrito único:** [`Libro_Data_Engineering.md`](Libro_Data_Engineering.md).
- **PDF único, reproducible y reemplazable:** [`Libro_Data_Engineering.pdf`](Libro_Data_Engineering.pdf).
- **Corte editorial:** 29 de diciembre de 2026.
- **Edición completa actual:** 43 páginas físicas, numeradas consecutivamente `1 / 43` a `43 / 43`. La portada ocupa la página 1, el índice las 2–3, la presentación editorial la 4, y las Partes I–VI comienzan en las páginas 5, 15, 22, 26, 32 y 37, respectivamente.
- **Contenido:** Clases 1–5, checkpoint de herramientas cloud, modelado dimensional, fundamentos de Azure, notas complementarias y bibliografía.
- **Generador:** [`generar_pdf.py`](generar_pdf.py). Instalar dependencias con `python -m pip install -r libro/requirements.txt`; desde la raíz del repositorio, ejecutar `python libro/generar_pdf.py`. El comando regenera el libro entero y sobrescribe el PDF canónico. En Windows se requieren Arial y Consolas.

## Regla permanente de actualización

Mantener un solo manuscrito y un solo PDF. Al recibir una clase o nota nueva:

1. Incorporar su contenido al final de `Libro_Data_Engineering.md`, en la sección o parte correspondiente; no crear nuevos archivos Markdown o PDF por volumen.
2. Conservar el texto, las referencias, los ejemplos anonimizados y las imágenes previas. No reconstruir ni editar a mano el PDF.
3. Actualizar el índice del manuscrito, esta continuidad y el corte editorial.
4. Ejecutar `python libro/generar_pdf.py`; el PDF completo existente se reemplaza con una nueva edición que incluye todo lo anterior y lo nuevo.
5. Extraer el texto del PDF generado y verificar que las secciones anteriores y nuevas estén presentes, que el índice apunte a las páginas correctas y que cada página tenga numeración continua desde 1 hasta el total físico.
6. Incorporar imágenes únicamente si fueron compartidas y pueden reutilizarse; conservar sus pies y marcas. No copiar archivos fuente con datos personales ni inventar material atribuido a las clases.

La siguiente incorporación será la clase posterior a la Clase 5. Se agregará al mismo manuscrito y el nuevo PDF completo volverá a comenzar en la página 1. No se crean volúmenes separados.

## Fuentes y límites

- Presentaciones y notas de ICARO: se identifican en las secciones del manuscrito; no se redistribuyen los archivos fuente.
- Los seis recursos gráficos se conservan en [`assets/`](assets/): cuatro cómics didácticos y dos referencias de arquitectura.
- El notebook y los CSV de práctica no se incluyen. Contienen campos personales; solo se conservan resultados agregados y ejemplos anonimizados.
- Las referencias oficiales se usan para profundizar y se verifican cuando se incorporan; no reemplazan el material de clase.
