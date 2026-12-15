# Data Engineering — Clase 1
## Introducción a la Ingeniería de Datos

**Fecha:** jueves 10 de diciembre de 2026  
**Curso:** Data Engineering en Azure  
**Fuentes:** presentación ampliada de ICARO y capturas complementarias de apuntes.

> La Ingeniería de Datos construye los sistemas y procesos que llevan los datos desde sus fuentes hasta las personas y herramientas que los necesitan, con calidad, seguridad y a tiempo.

## 1. Objetivos y recorrido

La clase presenta el rol del Data Engineer, la evolución del manejo de datos, los componentes de una plataforma moderna, otros roles del ecosistema analítico, tecnologías de Azure y metodologías de trabajo.

**Temas del curso:** Python y SQL para transformación; Azure Blob Storage / ADLS Gen2; Azure Data Factory; Azure Databricks; y un Trabajo Final Integrador. Según el material, Moodle ICARO concentra grabaciones y recursos, y Google Meet es la plataforma de cursado.

## 2. Fundamentos: tablas, formatos y calidad

### Tablas y claves

Una tabla organiza datos en **filas** (registros) y **columnas** (campos). Las bases de datos suelen imponer tipos y reglas para que la información mantenga una estructura consistente.

| Concepto | Qué significa | Ejemplo |
|---|---|---|
| Columna / campo | Característica almacenada | `nombre`, `provincia`, `fecha_alta` |
| Fila / registro | Un caso concreto | Ana Gómez, Córdoba, 2025-03-14 |
| Tipo de dato | Qué valores admite un campo | entero, texto, fecha |
| Esquema | Columnas, tipos y reglas de la tabla | `id_cliente` entero, `nombre` texto |
| Clave primaria (PK) | Identifica una fila de forma única | `id_cliente` |
| Clave foránea (FK) | Relaciona una tabla con otra | `cliente_id` en `ventas` |

**Ejemplo:** `clientes.id_cliente` identifica a cada cliente; `ventas.cliente_id` indica quién realizó cada compra.

### Tipos de datos y formatos

- **Estructurados:** esquema fijo de filas y columnas; por ejemplo, tablas SQL.
- **Semiestructurados:** etiquetas o pares clave-valor; por ejemplo, JSON, XML y logs.
- **No estructurados:** sin esquema tabular predefinido; por ejemplo, imágenes, audio, PDF y texto libre.

| Formato | Característica | Uso frecuente |
|---|---|---|
| CSV | Texto con valores separados por delimitadores | Intercambio sencillo de tablas |
| JSON | Pares clave-valor | Respuestas de APIs y eventos |
| Parquet | Columnar y comprimido, eficiente para análisis | Data lakes y plataformas analíticas |

### Seis dimensiones de calidad (DAMA)

| Dimensión | Pregunta de control | Ejemplo |
|---|---|---|
| Exactitud | ¿El valor representa la realidad? | El DNI corresponde a la persona correcta |
| Completitud | ¿Falta información necesaria? | Los pedidos tienen fecha y cliente |
| Consistencia | ¿Las fuentes se contradicen? | Un cliente no figura con provincias distintas sin explicación |
| Oportunidad | ¿Está disponible cuando se necesita? | Ventas actualizadas antes del reporte diario |
| Unicidad | ¿Hay duplicados indebidos? | Un mismo cliente no se cuenta dos veces |
| Validez | ¿Respeta formato y valores permitidos? | Una fecha válida y un código postal esperado |

La calidad no se limita a que el dato parezca correcto: también importa que esté completo, actualizado, consistente y utilizable para su propósito.

## 3. Dónde viven los datos

### On-premises y nube

- **On-premises:** infraestructura propia. Brinda control directo, pero requiere inversión, mantenimiento y previsión de capacidad.
- **Nube:** servicios de un proveedor bajo demanda. Facilita escalar almacenamiento y cómputo; los costos variables requieren control y existe dependencia del proveedor.

Azure es la nube pública de Microsoft y ofrece cómputo, almacenamiento, integración, bases de datos y analítica. Los conceptos se parecen entre proveedores, aunque varíen sus servicios y nombres.

| Necesidad | Azure | AWS | Google Cloud |
|---|---|---|---|
| Máquinas virtuales | Azure Virtual Machines | EC2 | Compute Engine |
| Funciones serverless | Azure Functions | Lambda | Cloud Functions |
| Almacenamiento de objetos | Blob Storage / ADLS Gen2 | S3 | Cloud Storage |
| Integración / orquestación | Data Factory | Glue | Data Fusion / Cloud Composer* |
| Data warehouse | Synapse / Fabric | Redshift | BigQuery |

\*Equivalencias aproximadas: los servicios no son idénticos y pueden cubrir funciones distintas.

### Evolución de la Ingeniería de Datos

1. **Mainframes:** sistemas centrales robustos para grandes volúmenes de transacciones; aún presentes en banca, seguros y transporte.
2. **Bases relacionales y SQL:** datos en tablas relacionadas y consultas para crear, leer, actualizar y borrar.
3. **Data Warehousing:** integración de información histórica de ERP, CRM y otras fuentes para análisis.
4. **Big Data distribuido:** Hadoop permitió procesar datos en varias máquinas, con mayor escala y complejidad operativa.
5. **Nube, automatización y streaming:** cómputo elástico, pipelines coordinados y procesamiento de eventos casi en tiempo real.

## 4. OLTP, OLAP y Data Warehouse

| OLTP — procesamiento transaccional | OLAP — procesamiento analítico |
|---|---|
| Atiende operaciones cotidianas de una aplicación | Atiende consultas, análisis y reportes |
| Registra transacciones individuales | Combina y resume datos, a menudo históricos |
| Prioriza escrituras rápidas y consistentes | Prioriza lecturas analíticas y agregaciones |
| Ejemplo: registrar una compra en caja | Ejemplo: comparar ventas anuales por sucursal |

**CRUD** significa crear, leer, actualizar y borrar. Un sistema de caja es un ejemplo de OLTP; un reporte de ventas por región y año es OLAP. Un **Data Warehouse (DW)** organiza datos para el análisis y puede conservar historia.

- **Tabla de hechos (FACT):** eventos o medidas, como monto, cantidad y fecha de venta.
- **Tabla de dimensiones (DIM):** contexto descriptivo, como cliente, producto, región o fecha.
- **Granularidad:** nivel de detalle guardado. Un registro por venta puede agregarse por día, mes o año; un total mensual no permite reconstruir cada venta original.

## 5. Arquitecturas y procesamiento

### Capas RAW y medallón

La arquitectura medallón organiza el refinamiento de los datos. El material distingue una zona **RAW** y luego capas **Bronze, Silver y Gold**; los límites concretos pueden variar entre implementaciones.

| Zona / capa | Propósito | Ejemplo |
|---|---|---|
| RAW | Conservar copia fiel del origen | Archivo original recibido desde un sistema |
| Bronze | Ingesta con limpieza mínima | Tipos uniformes y registro de valores faltantes |
| Silver | Validar, relacionar y estandarizar | Ventas vinculadas con clientes |
| Gold | Preparar datos para consumo analítico | Ventas mensuales por región para un tablero |

Conservar el original permite rehacer transformaciones y evita consultar repetidamente el sistema operativo de origen.

### Data Lake y Lakehouse

- **Data Lake:** repositorio flexible para datos tabulares y no tabulares: CSV, JSON, imágenes y logs.
- **Lakehouse:** combina la flexibilidad del lake con capacidades de gestión y consulta propias de un warehouse.

Ejemplos mencionados: ADLS Gen2 y S3 para almacenamiento; Databricks y Delta Lake para escenarios lakehouse.

### Hadoop, Spark, pandas y Kafka

- **Hadoop:** ecosistema distribuido; HDFS almacena y MapReduce procesa. También aparece en sistemas heredados.
- **Apache Spark:** motor distribuido para transformar grandes volúmenes. **PySpark** permite usar Spark desde Python.
- **pandas:** biblioteca de Python práctica para tablas que caben razonablemente en una sola máquina.
- **Kafka:** plataforma para transportar eventos en tiempo real: compras, clics o lecturas de sensores.

**Regla práctica:** empezar con herramientas sencillas cuando el volumen lo permite y usar procesamiento distribuido cuando el tamaño, el tiempo o la arquitectura lo requieran.

## 6. Data Engineer, ETL/ELT y pipelines

El **Data Engineer** diseña y mantiene la infraestructura y los procesos que llevan los datos desde sus fuentes hasta destinos confiables. Recopila y almacena datos, automatiza transformaciones, aplica controles y facilita el acceso seguro a otros perfiles.

| ETL | ELT |
|---|---|
| Extraer → transformar → cargar | Extraer → cargar → transformar |
| Transforma antes de cargar al destino | Carga primero y transforma aprovechando el destino |
| Patrón tradicional en ciertas arquitecturas | Frecuente en plataformas cloud modernas |

No hay una única opción correcta: depende de las fuentes, destino, volumen, calidad, seguridad y costos.

### Ejemplo de pipeline

1. Detectar un archivo nuevo o un evento.
2. Copiarlo a RAW sin alterar el original.
3. Validar columnas y tipos; tratar nulos y duplicados en Bronze.
4. Relacionar tablas y aplicar reglas de negocio en Silver.
5. Preparar agregaciones para reportes en Gold.
6. Registrar resultados, métricas y errores; notificar si hace falta.

Un **orquestador** programa y coordina pasos, administra dependencias y permite monitorear ejecuciones. Puede lanzar tareas por horario (*schedule*) o por evento (*trigger*). Ejemplos: Azure Data Factory, Airflow, Prefect y Dagster.

### Fuentes empresariales y datos manuales

- **API:** interfaz para solicitar datos o acciones a otro sistema; las respuestas suelen venir en JSON.
- **ERP:** administra procesos operativos como ventas, compras, inventario y contabilidad.
- **CRM:** registra interacciones, oportunidades y reclamos de clientes.
- Otras fuentes: bases de datos, CSV, Excel y web scraping.

Los archivos manuales presentan riesgos: columnas que cambian sin aviso, fechas con distintos formatos, números interpretados como texto y fórmulas que no quedan como valores esperados. Conviene validar esquema, formato, tipos, nulos y duplicados. Cuando sea posible, priorizar una conexión estable a la fuente operativa.

## 7. Roles del ecosistema de datos

| Rol | Responsabilidad principal | Ejemplo de resultado |
|---|---|---|
| Data Engineer | Construye pipelines, integra y prepara datos | Tabla confiable en Silver / Gold |
| Arquitecto de Datos | Diseña estructura, estándares y relaciones | Modelo y arquitectura de datos |
| Data Analyst | Explora datos y describe la situación; analiza KPIs | Informe de ventas y hallazgos |
| Data Scientist | Busca patrones y construye modelos predictivos | Modelo de predicción de churn |
| BI Analyst / Consultor BI | Diseña visualizaciones para usuarios | Tablero en Power BI o Tableau |
| DBA | Administra bases, seguridad, backups y rendimiento | Base disponible y protegida |

El Data Engineer se enfoca en construir y operar procesos; el Arquitecto define una visión global. El Analyst explica qué está pasando; el Scientist puede estimar qué podría pasar.

| Herramienta | Uso frecuente |
|---|---|
| Excel / Google Sheets / LibreOffice Calc | Revisión y análisis inicial de tablas |
| pandas | Transformación tabular en Python |
| Power BI / Tableau | Dashboards y reportes |
| scikit-learn | Machine learning clásico |
| TensorFlow / Keras | Redes neuronales y deep learning |

## 8. Ejemplos de aplicación

- **E-commerce:** combinar ventas, inventario y clientes para recomendaciones; analizar logs para entender recorridos de compra.
- **Finanzas:** analizar históricos de mercado y procesar transacciones para detectar fraude.
- **Salud:** integrar información clínica para seguimiento de tratamientos.
- **Logística:** usar geodatos y sensores para optimizar rutas y anticipar mantenimiento.

### Caso: ¿por qué se dan de baja los clientes (churn)?

1. El Data Engineer obtiene llamadas, facturación y tickets de soporte.
2. Integra fuentes y crea métricas, como fallas de servicio o tiempo de respuesta.
3. Publica un conjunto consistente en una capa analítica.
4. El Data Scientist usa esos datos para entrenar un modelo.
5. BI presenta tendencias en un tablero para la gerencia.

## 9. Herramientas del curso y stack de práctica

| Tecnología | Papel general |
|---|---|
| Azure Blob Storage / ADLS Gen2 | Almacenamiento de archivos y datos del lake |
| Azure Data Factory (ADF) | Integración y orquestación de pipelines |
| Azure Databricks | Procesamiento distribuido con Spark y notebooks Python o SQL |
| Python y SQL | Programación, consulta y transformación |
| Power BI | Visualización de indicadores |

Flujo local de práctica: **CSV o API → Airflow → pandas → SQLite mediante SQLAlchemy → Power BI**. Es una alternativa para practicar conceptos, no un reemplazo de los servicios del curso.

## 10. Metodologías

### Scrum

Organiza el trabajo en ciclos cortos llamados *sprints*, normalmente de una o dos semanas, y busca entregar algo útil al final.

| Evento | Para qué sirve |
|---|---|
| Sprint Planning | Acordar qué trabajo entra en el sprint |
| Daily | Sincronizar avances, plan y bloqueos |
| Sprint Review | Mostrar lo terminado y recibir comentarios |
| Retrospectiva | Identificar mejoras para el siguiente ciclo |

- **Kanban:** visualiza flujo continuo; útil para soporte, mantenimiento y tareas entrantes.
- **Scrumban:** combina elementos de Scrum con el tablero y flujo de Kanban.

### CRISP-DM

Proceso iterativo para proyectos de minería y análisis de datos:

**Comprensión del negocio → Comprensión de los datos → Preparación de los datos → Modelado → Evaluación → Despliegue.**

La preparación puede demandar gran parte del esfuerzo. Después del despliegue se revisan resultados y necesidades del negocio; el proceso puede volver a etapas anteriores.

## 11. Buenas prácticas

- Versionar código y cambios con **Git** para revisar, colaborar y recuperar versiones.
- Probar pipelines y validar nulos, duplicados, tipos, esquemas y reglas de negocio.
- Documentar procesos, fuentes, definiciones y transformaciones.
- Monitorear fallos, demoras y anomalías; mantener logs y trazabilidad.
- Definir una **fuente confiable** (*Single Source of Truth*) y evitar versiones contradictorias.
- Proteger credenciales y datos sensibles; no incluir secretos en código compartido.
- No modificar producción sin autorización y comunicación adecuadas.
- Antes de ejecutar un `DELETE` en SQL, verificar el filtro `WHERE`: sin él, la operación puede afectar todas las filas.

## 12. Glosario breve

| Término | Definición |
|---|---|
| API | Interfaz para solicitar datos o acciones a otro sistema |
| CRUD | Crear, leer, actualizar y borrar |
| Data Lake | Repositorio flexible para datos en varios formatos |
| Data Warehouse | Plataforma de datos organizada para análisis e historia |
| ETL / ELT | Extraer-transformar-cargar / extraer-cargar-transformar |
| FACT / DIM | Tabla de medidas / tabla de contexto descriptivo |
| Granularidad | Nivel de detalle de los datos almacenados |
| KPI | Indicador clave de desempeño |
| Medallón | Refinamiento por capas, habitualmente Bronze, Silver y Gold |
| OLTP / OLAP | Procesamiento transaccional / procesamiento analítico |
| Orquestador | Coordina horarios, dependencias y ejecución de tareas |
| Pipeline | Secuencia automatizada de procesos de datos |
| Streaming | Procesamiento de eventos a medida que ocurren |

## 13. Fuentes y bibliografía

### Fuentes base

- Presentación del curso: `Clase1_Original_Ampliada.pptx.pdf` (69 páginas; introducción, ampliaciones, fichas, glosario y herramientas).
- Capturas complementarias: comparación OLTP/OLAP, roles, herramientas por perfil y ciclo CRISP-DM.

### Referencias para profundizar mencionadas en el material

- DAMA International — DAMA-DMBOK, gestión y calidad de datos.
- Microsoft Learn — Azure, Data Factory, Azure Storage / ADLS Gen2, Azure Databricks y arquitectura medallón.
- Documentación de PostgreSQL y SQL.
- Apache — Hadoop, Spark, Kafka, Airflow y Flink.
- AWS y Google Cloud — servicios de almacenamiento, integración y analítica.
- Scrum Guide 2020; Atlassian, recursos sobre Kanban.
- IBM — CRISP-DM.
- Git — documentación oficial de control de versiones.

## 14. Plantilla para la próxima clase

**Fecha y tema:**  
**Conceptos nuevos:**  
**Ejercicios o demostraciones:**  
**Comandos, servicios o herramientas:**  
**Ejemplos importantes:**  
**Dudas pendientes:**  
**Correcciones o conexiones con clases anteriores:**  
