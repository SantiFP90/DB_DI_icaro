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

## Volumen 2

- **Corte editorial:** 29 de diciembre de 2026.
- **Archivo fuente:** [`Volumen_02.md`](Volumen_02.md).
- **PDF canónico e imprimible:** [`Volumen_02.pdf`](Volumen_02.pdf).
- **Contenido:** Parte VI, Clase 5 — Introducción a Azure Data Factory: orquestación y movimiento de datos en la nube; breve comparación con Data Factory in Microsoft Fabric.
- **Fuente primaria:** presentación de ICARO `Clase 5 -.pptx.pdf` (39 páginas).
- **Páginas:** 11 páginas físicas; numeración global `29 / 39` a `39 / 39`. La última página del Volumen 2 es la 39.
- **Portada:** el generador toma el subtítulo del segundo encabezado Markdown; el recuadro de volumen mantiene una descripción editorial genérica para no mostrar clases del volumen anterior.

Para reproducir el PDF desde la raíz del repositorio:

```powershell
python libro/generar_pdf.py --source libro/Volumen_02.md --output libro/Volumen_02.pdf --start-page 29
```

Al recibir una clase nueva:

1. Crear `Volumen_03.md` como continuación del material previo, preservando intactos los volúmenes ya publicados.
2. Incorporar la siguiente clase con su título, fecha, fuente primaria y referencias oficiales actuales cuando sean útiles.
3. Iniciar la numeración global en la página indicada al final de este documento.
4. Regenerar el PDF de ese volumen y comprobar el total de páginas físicas, el índice y los pies numerados.
5. Mantener los ejemplos anonimizados; no copiar CSV con nombres, correos, credenciales u otros datos personales.
6. Incorporar imágenes aportadas solo cuando estén adjuntas y puedan reutilizarse; si faltan, registrar la limitación en vez de inventar material atribuido a la clase.

### Próximos temas

La siguiente entrega deberá continuar con la clase posterior a la Clase 5, en el **Volumen 03**, comenzando en la **página global 40**. No completar por inferencia los apuntes parciales del apéndice ni trasladar contenido de volúmenes anteriores.
