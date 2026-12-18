# Continuidad editorial — Data Engineering

## Volumen 1

- **Corte editorial:** 17 de diciembre de 2026.
- **Archivo fuente:** [`Volumen_01.md`](Volumen_01.md).
- **PDF canónico e imprimible:** [`Volumen_01.pdf`](Volumen_01.pdf).
- **Páginas:** 28 páginas, numeradas `1 / 28` a `28 / 28`; portada 1, contenido 2–3, presentación editorial 4, Parte I 5–14, Parte II 15–21, Parte III 22–25 y apéndice 26–28. La última página del Volumen 1 es la 28.
- **Generador reproducible:** [`generar_pdf.py`](generar_pdf.py); `python -m pip install -r libro/requirements.txt` y `python libro/generar_pdf.py` desde la raíz del repositorio. En Windows requiere Arial y Consolas instaladas.
- **Numeración entre volúmenes:** `--start-page N` define el número impreso en la primera página física. El total que muestra el pie se calcula `N + páginas físicas del PDF - 1`; el índice usa esa misma numeración global.
- **Índice:** ocupa dos páginas y se divide entre secciones principales para mantener los números visibles y separados del pie de página.
- **Rama de trabajo:** `santifp90-start-data-engineering-book`.

### Contenido incorporado

1. **Parte I — Fundamentos:** Clase 1, con conceptos de tablas y calidad, OLTP/OLAP, modelos, medallón, lakehouse, roles, ETL/ELT, pipelines y metodologías.
2. **Parte II — Pipelines:** Clase 2, con orquestación, BI, estrategias de carga, Big Data, batch/streaming, caso práctico de ventas, gobernanza y trade-offs.
3. **Parte III — Herramientas cloud:** checkpoint con equivalencias funcionales, Azure/AWS, Colab, APIs y control de costos.
4. **Apéndice:** notas parciales disponibles de modelos estrella y copo de nieve, carga inicial, append, upsert, full refresh, CDC y SCD 0/1/2.

### Fuentes y límites de reproducción

- Presentaciones recibidas: `Clase1_Original_Ampliada.pptx.pdf`, `Clase 2 -.pptx.pdf` y `Herramientas en la nube.pptx.pdf`.
- Se incorporaron cuatro cómics adjuntos sobre 1FN, 2FN, 3FN y el cierre de la normalización, además de dos capturas de arquitectura (Azure/AWS y medallón/Lakehouse), en `assets/`; se preservan sus pies y marcas originales.
- El ZIP recibido contiene `practica_clase.ipynb` y cuatro CSV (`Clientes.csv`, `Productos.csv`, `tiendas.csv`, `Ventas_diarias.csv`). No contiene cómics históricos; no se inventan ni atribuyen cómics de clases previas.
- Los CSV no se incluyen en el libro ni en el repositorio; contienen campos personales. El ejemplo de clase se resume sin publicar filas identificables.
- Las capturas recibidas se acompañan de explicaciones que contextualizan el flujo; los diagramas y ejemplos adicionales se reformulan en texto propio.
- Las referencias oficiales verificadas el 17 de diciembre de 2026 aparecen al final de la Parte I; la documentación se cita como material para profundizar, no como sustituto de la clase.

## Continuidad para el Volumen 2

El próximo volumen es el **Volumen 02**, comienza con la **Clase 3** y la numeración global empieza en la **página 29**. Para generar su PDF cuando exista el manuscrito:

```powershell
python libro/generar_pdf.py --source libro/Volumen_02.md --output libro/Volumen_02.pdf --start-page 29
```

Si el Volumen 2 tuviera, por ejemplo, 20 páginas físicas, sus pies irían de `29 / 48` a `48 / 48`. La sección parcial de OLTP/OLAP permanece en el apéndice de este volumen hasta que la siguiente presentación confirme si corresponde integrarla a esa clase.

Al recibir una clase nueva:

1. Abrir `Volumen_02.md` para la siguiente entrega, conservando el material original de los volúmenes anteriores.
2. Registrar fecha, título exacto de la Clase 3, presentación/notas de origen y referencias actuales.
3. Marcar los apuntes incompletos como provisionales hasta tener el material correspondiente.
4. Actualizar el índice general y volver a generar el PDF del volumen que se haya modificado.
5. Mantener los ejemplos anonimizados; no copiar CSV con nombres, correos, credenciales u otros datos personales.
6. Incorporar cómics o imágenes aportados en futuras clases solo cuando estén adjuntos y puedan reutilizarse; si faltan, registrar esa limitación y no sustituirlos por viñetas originales sin pedido expreso.

### Próximos temas

La próxima entrega debe comenzar con la presentación y notas de la Clase 3; no se completan por inferencia las notas parciales del apéndice.
