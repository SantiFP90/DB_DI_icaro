# Data Engineering — Volumen 1
## Fundamentos, pipelines y arquitecturas de datos

**Apuntes de estudio · Curso de Data Engineering en Azure · ICARO**<br>
**Edición de trabajo:** 17 de diciembre de 2026

Este volumen reúne la Clase 1, la Clase 2, el checkpoint de herramientas cloud y las notas parciales disponibles sobre modelado dimensional, cargas e historial de dimensiones. La fuente de trabajo es acumulativa: las explicaciones sintetizan el material de clase, añaden ejemplos propios y enlazan documentación oficial para ampliar conceptos.

Se incluyen cuatro cómics compartidos para explicar 1FN, 2FN, 3FN y el cierre de la normalización; se conservan como imágenes originales con su marca y cada figura tiene pie contextual. El ZIP anterior contiene el notebook de práctica y cuatro CSV, pero no cómics históricos. Las dos imágenes de arquitectura se incorporan como material de clase y se acompañan con aclaraciones para distinguir la ruta Azure del curso de las variantes posibles.

## Contenido

1. [Parte I — Fundamentos de Ingeniería de Datos](#parte-i--fundamentos-de-ingeniería-de-datos)
2. [Parte II — Pipelines, transformación y gobernanza](#parte-ii--pipelines-transformación-y-gobernanza)
3. [Parte III — Herramientas en la nube](#parte-iii--herramientas-en-la-nube)
4. [Apéndice — Notas parciales de modelado dimensional](#apéndice--notas-parciales-de-modelado-dimensional)

---

# PARTE I — Fundamentos de Ingeniería de Datos
## Clase 1 · Introducción a la Ingeniería de Datos

**Fecha:** jueves 10 de diciembre de 2026<br>
**Curso:** Data Engineering en Azure<br>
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

### Diagramas entidad-relación y normalización

Un **diagrama entidad-relación (ERD)** es el mapa de una base de datos relacional. Las entidades suelen convertirse en tablas; sus atributos, en columnas; y sus relaciones se representan mediante claves y cardinalidades:

- **1:1:** una fila de una entidad se relaciona con una de la otra.
- **1:N:** un cliente puede tener muchos pedidos; cada pedido pertenece a un cliente.
- **N:M:** un pedido puede incluir muchos productos y un producto puede aparecer en muchos pedidos. Se representa con una tabla puente, por ejemplo `detalle_pedido`.

SQL implementa este modelo mediante `CREATE TABLE`, claves primarias y foráneas, tipos y restricciones (`NOT NULL`, `UNIQUE`, `CHECK`). El ERD es el diseño visual; SQL define y aplica el esquema en la base.

```sql
CREATE TABLE pedido (
    pedido_id INTEGER PRIMARY KEY,
    cliente_id INTEGER NOT NULL REFERENCES cliente(cliente_id)
);

CREATE TABLE detalle_pedido (
    pedido_id INTEGER NOT NULL REFERENCES pedido(pedido_id),
    producto_id INTEGER NOT NULL REFERENCES producto(producto_id),
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    PRIMARY KEY (pedido_id, producto_id)
);
```

La **normalización** organiza las tablas para reducir repetición innecesaria y evitar anomalías al insertar, actualizar o borrar datos:

1. **Primera forma normal (1FN):** cada celda contiene un valor atómico; no se guardan listas de productos o grupos repetidos dentro de una misma fila.
2. **Segunda forma normal (2FN):** cumple 1FN y cada atributo que no es clave depende de la clave completa. Importa especialmente cuando la clave primaria es compuesta: en `detalle_pedido`, `nombre_producto` depende de `producto_id`, no de la combinación completa `(pedido_id, producto_id)`, por lo que corresponde a `producto`.
3. **Tercera forma normal (3FN):** cumple 2FN y los atributos no clave no dependen de otros atributos no clave. Por ejemplo, si `ciudad_id` determina la provincia, guardar y repetir la provincia por cada cliente crea una dependencia transitiva; se puede modelar en una tabla `ciudad`.

Una frase mnemotécnica es que cada atributo depende de **la clave, de toda la clave y nada más que la clave**. Las formas normales orientan el diseño, especialmente de sistemas transaccionales, pero no son una receta rígida para todos los modelos analíticos.

![Cómic de la Primera Forma Normal: un valor indivisible por celda y una fila por producto.](assets/comic-01-primera-forma-normal.png)

**Figura 1. Primera Forma Normal (1FN).** El cómic contrasta una celda con varios artículos frente a filas separadas por producto.

![Cómic de la Segunda Forma Normal: separar atributos que dependen solo de parte de una clave compuesta.](assets/comic-02-segunda-forma-normal.png)

**Figura 2. Segunda Forma Normal (2FN).** El nombre del cliente depende de `cliente_id`, no de la clave completa del detalle de pedido; se normaliza en una tabla de clientes.

![Cómic de la Tercera Forma Normal: separar dependencias transitivas en tablas relacionadas.](assets/comic-03-tercera-forma-normal.png)

**Figura 3. Tercera Forma Normal (3FN).** Si el departamento determina su ubicación, esa ubicación no necesita repetirse en cada registro de empleado.

![Cómic de cierre: la normalización organiza los datos en tablas conectadas para reducir redundancia e inconsistencias.](assets/comic-04-cierre-normalizacion.png)

**Figura 4. Cierre de la normalización.** La imagen resume cómo las claves conectan pedidos, clientes, empleados y departamentos.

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
| Base relacional (RDBMS) | Azure SQL Database | Amazon RDS | Cloud SQL |
| Data warehouse / analítica | Synapse / Fabric** | Redshift | BigQuery |

\*Equivalencias aproximadas: los servicios no son idénticos y pueden cubrir funciones distintas.

\**Azure Synapse integra varias capacidades analíticas; Microsoft Fabric es una plataforma SaaS integrada sobre OneLake. Ninguno se reduce a una única función idéntica a Redshift o BigQuery.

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

Conservar el original permite rehacer transformaciones y evita consultar repetidamente el sistema operativo de origen. La arquitectura medallón es una práctica de diseño, no una garantía automática de calidad: se requieren reglas, permisos y monitoreo.

![Diagrama de clase del paso de Data Warehouse a Lakehouse: Bronze, Silver y Gold en Delta, con Azure SQL como fuente.](assets/arquitectura-medallon-lakehouse.png)

**Figura 5. Ruta Lakehouse presentada en clase.** El curso no contempla un Data Warehouse aparte: Azure SQL se usa como fuente y el destino analítico son tablas Delta Gold en Databricks.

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

### Referencias oficiales verificadas

Consultadas el 2026-12-17:

- [Arquitectura medallón en Azure Databricks](https://learn.microsoft.com/en-us/azure/databricks/lakehouse/medallion): describe las capas Bronze, Silver y Gold como práctica recomendada. Son una referencia de diseño, no una garantía de calidad por sí misma.
- [Azure Data Factory](https://learn.microsoft.com/en-us/azure/data-factory/introduction): integración y orquestación de movimientos y actividades ETL/ELT.
- [Microsoft Fabric](https://learn.microsoft.com/en-us/fabric/fundamentals/microsoft-fabric-overview): plataforma SaaS integrada con experiencias analíticas sobre OneLake.
- [Azure SQL Database](https://learn.microsoft.com/en-us/azure/azure-sql/database/sql-database-paas-overview?view=azuresql): motor de base de datos relacional administrado como PaaS.
- [Azure Synapse Analytics](https://learn.microsoft.com/en-us/azure/synapse-analytics/overview-what-is): integra capacidades SQL, Spark, pipelines, warehouse y análisis de big data; no debe reducirse a una sola función.
- [Delta Lake en Azure Databricks](https://learn.microsoft.com/en-us/azure/databricks/delta/): agrega Parquet más un registro de transacciones y operaciones ACID, pudiendo respaldar cargas batch y streaming.
- [Power BI](https://learn.microsoft.com/en-us/power-bi/fundamentals/power-bi-overview): plataforma de analítica y visualización para preparar, explorar y presentar datos.
- [CDC de SQL Server](https://learn.microsoft.com/en-us/sql/relational-databases/track-changes/about-change-data-capture-sql-server?view=sql-server-ver17): captura operaciones INSERT, UPDATE y DELETE. Las capacidades pueden diferir entre SQL Server, Azure SQL y otras variantes; verifica siempre la versión.
- [AWS Glue](https://docs.aws.amazon.com/glue/latest/dg/what-is-glue.html): integración y ETL serverless. Es una referencia AWS, no una equivalencia técnica exacta de Azure Data Factory.
- [Introducción a normalización relacional](https://learn.microsoft.com/en-us/previous-versions/troubleshoot/microsoft-365/microsoft-365-apps/access/database-normalization-description): recurso introductorio en una página de versiones anteriores. Útil para conceptos básicos, pero no como referencia normativa exclusiva de diseño moderno.
- [Kimball: tablas de hechos](https://www.kimballgroup.com/2008/11/fact-tables/): antes de diseñar una tabla de hechos, define su grano: qué representa una sola fila.

## 14. Plantilla reutilizable para futuras clases

**Fecha y tema:**<br>
**Conceptos nuevos:**<br>
**Ejercicios o demostraciones:**<br>
**Comandos, servicios o herramientas:**<br>
**Ejemplos importantes:**<br>
**Dudas pendientes:**<br>
**Correcciones o conexiones con clases anteriores:**<br>

# PARTE II — Pipelines, transformación y gobernanza
## Clase 2 · Conceptos clave en Ingeniería de Datos

**Fecha:** no indicada en la presentación.

**Fuentes:** presentación `Clase 2 -.pptx.pdf` (60 páginas) y notebook de práctica con archivos CSV.

> **Idea central:** un pipeline vuelve repetible el recorrido desde los datos de origen hasta un resultado útil. La orquestación coordina sus pasos; ETL/ELT describe dónde se transforman; la arquitectura define dónde viven; y la gobernanza establece cómo se protegen y entienden.

## 1. Pipeline, etapas y orquestación

Un **pipeline de datos** es una secuencia automatizada que ingiere, procesa y entrega datos a un destino: un Data Lake, un Data Warehouse, una base de datos, una API o una aplicación analítica. Busca convertir datos dispersos o inconsistentes en información disponible y confiable.

| Etapa | Qué ocurre | Ejemplo |
|---|---|---|
| Ingesta | Se extraen datos de archivos, APIs, bases o eventos | Copiar CSV de ventas desde Blob Storage |
| Procesamiento | Se limpian, validan, relacionan y enriquecen | Comprobar cantidades y asociar productos |
| Carga / salida | El resultado se guarda o se entrega a sus consumidores | Publicar ventas agregadas para Power BI |

Las cargas pueden ser completas (**full**), incrementales o de tipo **upsert**. La decisión afecta rendimiento, costos, particionado y retención.

### Orquestar no es transformar

La **orquestación** programa y coordina las tareas: respeta dependencias, ejecuta en paralelo lo que no depende entre sí, controla fallos y facilita alertas y monitoreo. Un **DAG** (*Directed Acyclic Graph*) es un grafo dirigido sin ciclos: las flechas indican qué tarea debe terminar antes de iniciar otra.

```mermaid
flowchart LR
    A[CSV / API] --> B[ADF: copiar a ADLS RAW]
    B --> C[Databricks: validar y limpiar]
    C -->|válidos| D[Silver: relacionar y estandarizar]
    C -->|inválidos| Q[Cuarentena]
    D --> E[Gold: resumir por tienda]
    E --> F[Power BI]
```

La cuarentena es una salida deliberada para revisar registros rechazados, no un lugar donde descartarlos silenciosamente.

**Automatización y triggers:**

- **Por horario:** por ejemplo, ejecutar el proceso cada día a las 06:00.
- **Por evento:** iniciar cuando llega un archivo o se produce un evento.
- **Manual / on-demand:** ejecutar para una prueba, recuperación o depuración.

La orquestación mejora trazabilidad, confiabilidad y mantenimiento. En **Azure Data Factory (ADF)**, un pipeline agrupa actividades, define dependencias, triggers y monitoreo. En **Airflow**, el DAG y las tareas se describen con Python. Cumplen funciones parecidas, pero no son el mismo producto.

### Ejemplo de DAG en Airflow

Esquema ilustrativo: las funciones de negocio se omiten; `>>` declara el orden, no ejecuta las tareas en el momento de definir el DAG.

```python
from datetime import datetime
from airflow.sdk import DAG
from airflow.providers.standard.operators.python import PythonOperator

with DAG(
    dag_id="ventas_diarias",
    start_date=datetime(2025, 1, 1),
    schedule="0 6 * * *",
    catchup=False,
) as dag:
    extraer = PythonOperator(
        task_id="extraer", python_callable=extraer_fn
    )
    transformar = PythonOperator(
        task_id="transformar", python_callable=transformar_fn
    )
    cargar = PythonOperator(
        task_id="cargar", python_callable=cargar_fn
    )

    extraer >> transformar >> cargar
```

En el curso, ADF es la herramienta de orquestación prevista en Azure. El notebook de Colab es una **maqueta didáctica**: ejecuta funciones manualmente para mostrar dependencias, pero no es Airflow ni ofrece por sí solo sus scheduler, reintentos y panel de monitoreo.

## 2. BI tradicional y análisis OLAP

El **BI tradicional** centraliza datos principalmente estructurados en bases relacionales y un Data Warehouse. Suele priorizar consistencia, control y reportes históricos; el modelado dimensional puede organizarse como esquema estrella o copo de nieve.

Un **cubo OLAP** permite consultar medidas —por ejemplo, ventas— desde dimensiones como producto, tienda y tiempo:

| Operación | Qué hace | Ejemplo |
|---|---|---|
| Drill-down | Baja a un detalle más fino | Año → mes → día |
| Roll-up | Sube a un resumen | Día → mes |
| Slice | Selecciona un valor de una dimensión | Ventas de la tienda T001 |
| Dice | Filtra varios valores o dimensiones | Tiendas T001–T003 durante enero |

El BI clásico sigue siendo útil para informes estables y controlados. Sus límites aparecen cuando se necesita cambiar modelos rígidos con rapidez, incorporar datos no estructurados, escalar grandes volúmenes o reducir el retraso de procesos exclusivamente batch. Las arquitecturas modernas amplían las opciones; no hacen que todo Data Warehouse deje de servir.

## 3. ETL y ELT en la práctica

| Enfoque | Orden | Dónde se transforma normalmente | Uso típico |
|---|---|---|---|
| ETL | Extraer → transformar → cargar | Antes de cargar, con un motor o herramienta ETL | Integrar y validar antes de escribir en el DW |
| ELT | Extraer → cargar → transformar | Después de cargar, usando el motor de destino | Aprovechar cómputo cloud o distribuido |

En ELT, primero se conserva el dato recibido en una zona cruda; luego se transforma dentro del destino, sin trasladarlo nuevamente a un motor intermedio. No hay una opción universal: pesan requisitos de calidad, seguridad, costos, volumen y latencia.

### Del ejercicio de Colab a Azure

La práctica compara dos caminos con archivos de ventas, tiendas y productos:

1. **ETL con pandas:** leer CSV, conservar una copia RAW, validar y limpiar, relacionar tablas, calcular importes y guardar el resumen.
2. **ELT con SQL:** cargar las tablas crudas en SQLite y ejecutar una consulta SQL para limpiar, unir y agregar dentro de la base.
3. **Azure, ruta del curso:** Azure SQL puede ser una fuente relacional; ADF integra/copia los datos a Blob Storage o ADLS Bronze; Databricks transforma y publica tablas Delta Silver y Gold con esquema estrella; Power BI consume Gold. En esta ruta no se despliega un Data Warehouse aparte: Azure SQL es fuente y Delta Gold en Databricks es el destino analítico.

SQLite y Colab se usan para aprender; no equivalen a un servicio cloud administrado ni a un entorno productivo.

### Ejemplo didáctico de limpieza y agregación con pandas

```python
import pandas as pd

ventas = pd.read_csv("Ventas_diarias.csv")
tiendas = pd.read_csv("tiendas.csv")
productos = pd.read_csv("Productos.csv")

ventas_ok = ventas.loc[
    (ventas["cantidad"] > 0)
    & ventas["tienda_id"].isin(tiendas["tienda_id"])
    & ventas["producto_id"].isin(productos["producto_id"])
].copy()

enriquecidas = (
    ventas_ok
    .merge(
        tiendas[["tienda_id", "nombre_tienda"]],
        on="tienda_id",
        validate="many_to_one",
    )
    .merge(
        productos[["producto_id", "categoria"]],
        on="producto_id",
        validate="many_to_one",
    )
)
enriquecidas["importe"] = (
    enriquecidas["cantidad"] * enriquecidas["precio_unitario"]
)

resumen = (
    enriquecidas.groupby("tienda_id", as_index=False)["importe"]
    .sum()
    .sort_values("importe", ascending=False)
)
```

El ejercicio agrega dos filas inválidas para practicar validaciones: una cantidad negativa y una referencia a un producto inexistente. La idea es separar los registros aceptados de los rechazados para poder revisarlos y explicar por qué falló cada regla.

### Carga completa, incremental y upsert

| Tipo | Comportamiento | Cuándo conviene |
|---|---|---|
| Full | Reemplaza el destino por una recarga completa | Conjuntos pequeños o reconstrucciones controladas |
| Incremental | Incorpora solo registros nuevos desde un punto de corte | Fuentes grandes con cambios identificables |
| Upsert | Actualiza si la clave existe; inserta si no existe | Registros que pueden llegar corregidos o repetidos |

Un proceso incremental debería ser **idempotente**: repetir la misma ejecución no duplica datos ni cambia el resultado. `drop_duplicates()` sobre todas las columnas sirve solo como demostración; en producción dos ventas distintas pueden tener exactamente los mismos valores. Se necesita un identificador estable de la venta o una clave de negocio acordada.

Ejemplo conceptual de `MERGE` en Delta Lake / Databricks. Requiere que el origen tenga un `venta_id` estable; el dataset de práctica no lo incluye, por lo que ese campo es ilustrativo:

```sql
MERGE INTO silver.ventas AS destino
USING staging.ventas_validas AS origen
ON destino.venta_id = origen.venta_id
WHEN MATCHED THEN UPDATE SET
  destino.cantidad = origen.cantidad,
  destino.precio_unitario = origen.precio_unitario
WHEN NOT MATCHED THEN INSERT (
  venta_id, fecha, tienda_id, producto_id, cantidad, precio_unitario
) VALUES (
  origen.venta_id, origen.fecha, origen.tienda_id, origen.producto_id,
  origen.cantidad, origen.precio_unitario
);
```

## 4. Big Data, Data Lake, Data Warehouse y Lakehouse

**Big Data** describe conjuntos cuyo volumen, velocidad o variedad hacen difícil procesarlos de forma eficiente con herramientas tradicionales. Las **3 V** del material son:

- **Volumen:** gran cantidad de datos.
- **Velocidad:** rapidez con la que se generan y deben procesarse.
- **Variedad:** múltiples fuentes y formatos estructurados, semiestructurados o no estructurados.

| Arquitectura | Datos y esquema | Fortaleza | Consideración |
|---|---|---|---|
| Data Warehouse | Principalmente estructurados; normalmente *schema-on-write* | Consultas y reportes gobernados sobre datos preparados | El esquema se define antes de cargar; el cambio requiere gestión |
| Data Lake | Datos en varios formatos; suele aplicar *schema-on-read* | Flexibilidad y almacenamiento de grandes volúmenes | Sin organización y gobierno puede convertirse en un “data swamp” |
| Lakehouse | Archivos de un lake con tablas y controles transaccionales | Combina exploración y analítica sobre el mismo almacenamiento | Requiere formatos y herramientas que implementen esos controles |

*Schema-on-write* significa validar/definir estructura al escribir; *schema-on-read*, interpretar la estructura al leer. No son reglas absolutas de cada producto: una plataforma lakehouse puede imponer esquemas y controles sobre tablas concretas.

### ACID y Delta Lake

ACID describe garantías transaccionales:

- **Atomicidad:** una transacción se completa entera o no se aplica.
- **Consistencia:** se respetan las reglas y restricciones definidas.
- **Aislamiento:** operaciones concurrentes no ven estados intermedios indebidos.
- **Durabilidad:** lo confirmado persiste ante fallos.

Archivos sueltos CSV o Parquet no brindan por sí mismos transacciones ACID. **Delta Lake** añade un registro transaccional y capacidades de tabla como escrituras controladas, `UPDATE` / `DELETE` / `MERGE` y consulta de versiones (*time travel*), según la operación y la configuración.

## 5. Procesamiento batch y streaming

| Batch | Streaming |
|---|---|
| Acumula datos y procesa un lote en un horario | Procesa eventos continuamente a medida que llegan |
| Útil para cierres, reportes periódicos y cargas históricas | Útil cuando actuar tarde reduce el valor del resultado |
| Más sencillo de operar en muchos casos | Requiere más monitoreo y control de estado y duplicados |

Un flujo de streaming suele tener tres partes: **ingesta de eventos → procesamiento → almacenamiento o consumo**. La ingesta puede almacenar temporalmente eventos para desacoplar productores y consumidores; por eso “tiempo real” no implica que nunca haya buffering. La latencia real depende de la arquitectura y el SLA.

### Ejemplo realista: alerta de fraude

Una aplicación de pagos publica un evento sin datos de tarjeta:

```json
{
  "event_id": "evt-demo-001",
  "occurred_at": "2026-01-15T17:51:02Z",
  "merchant_id": "T012",
  "amount": 9500,
  "currency": "ARS"
}
```

1. **Azure Event Hubs** recibe y mantiene el flujo de eventos.
2. **Azure Stream Analytics** o **Databricks Structured Streaming** aplica reglas o calcula señales de riesgo.
3. Una regla puede derivar un caso para revisión y emitir una alerta; el resultado puede persistirse en una tabla Delta o exponerse a un tablero.

Es un escenario ilustrativo, no un incidente ni una transacción real. Las decisiones automáticas de bloquear pagos necesitan controles del negocio y manejo de falsos positivos.

En Azure, Event Hubs / IoT Hub cubren ingestión; Stream Analytics o Databricks procesan; ADLS/Delta puede conservar resultados; Power BI o una API los consume. Streaming aporta reacción rápida, pero agrega costo continuo, complejidad operativa, depuración y requisitos de observabilidad.

## 6. Caso práctico de ventas: del CSV a un resultado analítico

El paquete de práctica incluye `Ventas_diarias.csv`, `tiendas.csv`, `Productos.csv`, `Clientes.csv` y un notebook. Los CSV tienen campos personales de nombre y correo; **no se publican filas ni archivos originales**. Los números de abajo son únicamente agregados del ejercicio:

| Comprobación | Resultado agregado |
|---|---:|
| Ventas del archivo inicial | 60 |
| Clientes / tiendas / productos de referencia | 20 / 20 / 20 |
| Rango de fechas | 2–30 de enero de 2025 |
| Claves de tienda, producto y cliente presentes en sus tablas | 60 de 60 |
| Unidades vendidas | 173 |
| Suma de cantidad × precio unitario | 38.494 (la moneda no está especificada en los archivos) |
| Mayor importe agregado por tienda | T012: 4.078 (mismas unidades monetarias del archivo) |

**Cómo leerlo:** cada fila de ventas tiene códigos que se relacionan con las tablas de tiendas y productos. Después de validar cantidad positiva y claves existentes, se calcula `cantidad × precio_unitario` y se agrupa por tienda. El resultado responde “¿qué tienda vendió más?” sin exponer información de clientes.

En el notebook se agregan aparte dos filas deliberadamente incorrectas para enseñar controles: una cantidad negativa y un producto inexistente. El ejercicio muestra 62 recibidas, 60 válidas y 2 rechazadas. Las rechazadas deben quedar identificadas para corrección, no desaparecer sin trazabilidad.

### Cómo se lleva a una arquitectura Azure/Databricks

```mermaid
flowchart LR
    A[Azure SQL / CSV / API] --> B[Blob o ADLS: Bronze]
    B --> C[ADF: copiar y coordinar]
    C --> D[Databricks: validar y transformar]
    D -->|válidas| E[Delta Silver]
    D -->|inválidas| Q[Cuarentena y revisión]
    E --> F[Delta Gold: estrella]
    F --> G[Power BI]
```

Esta es la ruta de lakehouse enseñada: Azure SQL puede ser una fuente (junto con CSV/API); ADF copia y coordina; Databricks valida y transforma en Delta Silver/Gold; Power BI consume Gold. La tabla de hechos y las dimensiones estrella quedan en Delta Gold; no hay un Data Warehouse aparte. En otras arquitecturas, Synapse, Fabric o Azure SQL podrían tener otros roles, pero son alternativas y no cambian el destino especificado para este curso.

## 7. Gobernanza, seguridad y privacidad

La **gobernanza de datos** reúne políticas, procesos, estándares y tecnologías para que los datos sean confiables, entendibles, accesibles de forma controlada, trazables y tratados conforme a las normas aplicables. Es una responsabilidad continua, no un producto que se instala una vez.

| Pilar | Pregunta | Ejemplos en el ecosistema Azure / Databricks |
|---|---|---|
| Catálogo y clasificación | ¿Qué datos existen y qué significan? | Microsoft Purview y Unity Catalog |
| Acceso controlado | ¿Quién puede consultar qué? | Microsoft Entra ID, RBAC/ACL y permisos de Unity Catalog |
| Trazabilidad | ¿De dónde viene este dato y qué lo transformó? | Linaje de Unity Catalog / Purview y monitoreo de ADF |
| Calidad | ¿Cumple reglas verificables? | Validaciones en Databricks y tabla de cuarentena |
| Seguridad y cumplimiento | ¿Cómo se protegen datos y credenciales? | Azure Key Vault para secretos, cifrado, mínimo privilegio y auditoría |

**Ejemplo:** el equipo comercial puede necesitar totales de ventas, pero no correos ni otros datos personales. Se pueden publicar vistas agregadas con permisos limitados, documentar su definición y conservar linaje hasta la fuente. Las claves y contraseñas se guardan en un gestor de secretos, nunca en el notebook ni en GitHub.

La presentación menciona RGPD, HIPAA, Ley 25.326 de Argentina e ISO/IEC 27001. La obligación concreta depende de los datos, el sector y la jurisdicción; este apunte no reemplaza una evaluación legal o de seguridad.

## 8. Ventajas y trade-offs de las arquitecturas modernas

**Ventajas:** escalabilidad horizontal y elasticidad; compatibilidad con analítica avanzada e IA/ML; menor latencia cuando el caso lo requiere; almacenamiento flexible; y más opciones de autoservicio.

**Desafíos:** complejidad de integración y operación; necesidad de monitoreo y perfiles técnicos; costos cloud que deben medirse; gobierno de formatos diversos; y controles de acceso cuidadosos, especialmente para datos sensibles.

La elección no es “moderno siempre gana”: se selecciona una arquitectura de acuerdo con los objetivos de negocio, el volumen, la latencia necesaria, el presupuesto, la capacidad operativa y los requisitos de seguridad.

## 9. Resumen de la Clase 2

- Un pipeline separa ingesta, procesamiento y salida; un orquestador administra orden, dependencias, horarios, fallos y monitoreo.
- ADF es el orquestador usado en la ruta Azure del curso; Airflow se presenta como referencia y práctica conceptual.
- ETL transforma antes de cargar; ELT carga primero y transforma en el destino.
- Full, incremental y upsert son estrategias distintas de carga; la idempotencia requiere una clave estable y no se resuelve siempre eliminando filas idénticas.
- Data Lake, Data Warehouse y Lakehouse atienden necesidades diferentes; Delta Lake agrega capacidades transaccionales a tablas sobre archivos.
- Batch procesa por lotes; streaming procesa eventos continuos y exige observabilidad y control de costos.
- La gobernanza conecta catálogo, calidad, permisos, linaje, protección y cumplimiento.

## 10. Fuentes y bibliografía — Clase 2

- Presentación ICARO: `Clase 2 -.pptx.pdf` (60 páginas).
- Notebook de práctica `practica_clase.ipynb` y CSV de ventas, tiendas, productos y clientes compartidos con la clase; no se copian al repositorio público porque incluyen campos de nombre y correo.
- D. Laney, “3D Data Management: Controlling Data Volume, Velocity, and Variety,” META Group, 2001.
- W. H. Inmon, *Building the Data Warehouse*, 2.ª edición, Wiley, 1993.
- Microsoft Learn y documentación de Azure Data Factory, Azure Event Hubs, Azure Stream Analytics, Azure Data Lake Storage y Azure Databricks.
- Documentación oficial de Apache Airflow, Apache Spark Structured Streaming y Delta Lake.
- Microsoft Purview y Unity Catalog — documentación de catálogo, permisos y linaje.

# PARTE III — Herramientas en la nube
## Checkpoint · De la práctica a Azure y AWS

Este checkpoint complementa los conceptos de la Clase 2; **no es una clase nueva**. La idea principal es que Azure y AWS ofrecen servicios con responsabilidades parecidas, aunque sus productos y límites no sean equivalentes uno a uno.

## 1. De la práctica a Azure y AWS

| Necesidad | En la práctica | Azure | AWS |
|---|---|---|---|
| Archivos y objetos | Archivos de trabajo en Colab | Azure Data Lake Storage / Blob Storage | Amazon S3 |
| Base relacional (RDBMS) | SQLite | Azure SQL Database | Amazon RDS |
| Transformación | pandas y SQL | Azure Databricks | AWS Glue |
| Orquestación | Ejercicio que imita conceptos de Airflow | Azure Data Factory | Step Functions o MWAA |
| Visualización | Gráfico en Python | Power BI | Amazon QuickSight |
| Data Warehouse / analítica | — | Synapse Analytics o Microsoft Fabric | Amazon Redshift |

Es una comparación por **función**, no una equivalencia técnica exacta. Colab es un entorno de notebooks y cómputo, no un almacenamiento de objetos como ADLS o S3. SQLite es una base embebida de práctica; Azure SQL Database y Amazon RDS son servicios relacionales administrados (RDBMS). Amazon Redshift, en cambio, es un Data Warehouse analítico: no es sinónimo de RDS. AWS Step Functions coordina flujos de trabajo; MWAA es Airflow administrado por AWS.

### Cómo pensar los servicios de Azure

- **Data Lake / ADLS:** depósito para archivos de distintos formatos, incluidos datos crudos.
- **Databricks:** taller para limpiar, transformar y analizar datos con Python, Spark y SQL.
- **Data Factory:** director que mueve datos y coordina cuándo y en qué orden corren las tareas.
- **Azure SQL Database:** RDBMS administrado como PaaS; en la ruta de este curso actúa como fuente relacional.
- **Power BI:** capa para comunicar resultados mediante informes y tableros.

En la ruta Azure de esta clase, Data Factory coordina la ingesta y Databricks transforma los datos. No son herramientas intercambiables, y Azure SQL no es el destino final del lakehouse del curso.

### Arquitectura Azure del curso: SQL fuente y Delta Gold

```text
Azure SQL / CSV / API
        ↓
Blob Storage o ADLS · Bronze
        ↓  ADF coordina y copia
Databricks · valida, transforma y relaciona
        ↓
Delta Silver → Delta Gold · esquema estrella
        ↓
Power BI
```

La tabla de hechos y sus dimensiones residen en Gold como tablas Delta administradas desde Databricks. **No se agrega un Data Warehouse separado en esta arquitectura de curso.** Azure SQL es una de las posibles fuentes (RDBMS), no un sinónimo de Delta ni el consumidor final del flujo.

![Arquitectura de clase para Azure y AWS.](assets/arquitectura-azure-aws.png)

**Figura 6. Variantes de arquitectura mostradas en clase.** El flujo Azure resume capas y herramientas; para el recorrido concreto del curso, la estrella queda en Delta Gold de Databricks y no en un DW separado.

| Servicio | Responsabilidad / categoría | Cómo se interpreta en este curso |
|---|---|---|
| Azure SQL Database | RDBMS PaaS administrado | Fuente relacional posible (OLTP); no es el destino Gold de la ruta lakehouse. |
| Azure Synapse Analytics | Plataforma analítica integrada: SQL, Spark, pipelines, warehouse y big data | Opción de arquitectura; no se presupone que el curso la despliegue. |
| Microsoft Fabric | Plataforma SaaS integrada de experiencias analíticas sobre OneLake | Opción de plataforma distinta; no es una equivalencia uno a uno de Databricks o Synapse. |

#### Variante equivalente en AWS

Una alternativa analítica puede llevar archivos a S3, usar Glue o EMR para integración/procesamiento, cargar un warehouse Redshift y presentar resultados con QuickSight. **Redshift es un Data Warehouse analítico; RDS es un servicio de RDBMS relacionales administrados.** No son destinos equivalentes: RDS suele actuar como fuente transaccional o aplicación, mientras que Redshift está diseñado para análisis tipo warehouse. La ruta específica depende del caso y no replica exactamente los servicios Azure.

## 2. ETL y ELT: elegir dónde transformar

La diferencia clave es el orden y el lugar de la transformación:

- **ETL:** extraer → transformar → cargar los datos preparados al destino.
- **ELT:** extraer → cargar los datos originales → transformar dentro del destino.

La analogía del material: en ETL se lava la fruta antes de guardarla; en ELT se guarda primero y se lava cuando se va a usar. Ambos enfoques pueden producir la misma respuesta —por ejemplo, qué tienda vendió más—; se elige según volumen, costos, calidad, seguridad y herramientas disponibles. La comparación detallada y sus ejemplos están en la sección de ETL/ELT de la Clase 2.

## 3. Notebooks, ejecución y archivos en Colab

Jupyter Notebook combina texto y celdas de código que se ejecutan por separado. Google Colab ofrece este estilo de trabajo desde el navegador; **Shift + Enter** ejecuta la celda seleccionada.

Los archivos que se suben al panel de Colab quedan en el sistema de archivos temporal del entorno. El notebook no los contiene automáticamente, y al reiniciar o cambiar el runtime puede ser necesario volver a subirlos. Para encontrar un `FileNotFoundError`:

1. Comprueba en el panel **Archivos** que el CSV está cargado.
2. Verifica el directorio y el nombre exacto: `Ventas_diarias.csv` no es lo mismo que `ventas_diarias.csv`.
3. Usa la ruta correcta si los archivos están dentro de una carpeta; para persistencia, guarda el material en Google Drive y monta Drive.

Codespaces y Docker también pueden servir para practicar Airflow, pero requieren configuración y recursos de cómputo. El notebook que imita Airflow en la práctica no instala ni ejecuta un servicio real de Airflow.

## 4. APIs: obtener datos desde un servicio

Una **API** permite que un programa solicite datos a otro servicio. A menudo la respuesta llega como **JSON**, que Python puede convertir en diccionarios y listas. Ejemplos citados en la presentación:

- [DolarAPI](https://dolarapi.com/v1/dolares): cotizaciones.
- [Georef Argentina](https://apis.datos.gob.ar/georef/api/provincias): provincias.
- [PokéAPI](https://pokeapi.co/api/v2/pokemon/pikachu): datos de Pokémon.
- [JSONPlaceholder](https://jsonplaceholder.typicode.com/users): datos ficticios para pruebas.

Ejemplo mínimo de ingesta desde Georef:

```python
import requests

url = "https://apis.datos.gob.ar/georef/api/provincias"
respuesta = requests.get(url, timeout=30)
respuesta.raise_for_status()

provincias = respuesta.json()["provincias"]
print(provincias[0])
```

En un pipeline, la respuesta JSON puede validarse y convertirse a una tabla antes de guardarla en ADLS, una base de datos u otro destino. En producción, agrega manejo de errores, reintentos y controles de calidad. Si la API requiere una clave, guárdala en un gestor de secretos —por ejemplo, Azure Key Vault— y nunca en el notebook ni en GitHub.

## 5. Costos: revisar antes de desplegar

La presentación distingue herramientas gratuitas, planes gratuitos con límites y servicios cloud de pago por uso. Estas categorías son una guía conceptual, **no precios vigentes**:

| Tipo de herramienta | Consideración |
|---|---|
| Python, SQLite y Airflow | El software puede ser gratuito; Airflow igualmente necesita infraestructura y operación. |
| Colab, GitHub y Codespaces | Los planes gratuitos tienen límites; el uso adicional puede tener costo. |
| Power BI Desktop | Crear informes en Desktop puede ser gratuito; compartirlos en la nube puede requerir licencia. |
| Data Lake, Data Factory y Azure SQL | Se factura según servicios y recursos utilizados; pueden existir créditos o ofertas con condiciones. |
| Databricks y MWAA | Revisar cómputo, almacenamiento y tiempo encendido; un servicio administrado puede seguir generando cargos mientras está activo. |

El material menciona una prueba de Databricks de 14 días; su disponibilidad, alcance y exclusiones pueden cambiar. **Las categorías y ejemplos de costos son orientativos, no precios actuales.** Antes de probar servicios, consulta el precio y las condiciones vigentes de cada proveedor, configura presupuestos/alertas y apaga o elimina recursos que ya no uses.

## 6. Resumen del checkpoint

- Servicios distintos pueden resolver necesidades similares; compara responsabilidades y no solo nombres.
- En Azure, Data Factory coordina y Databricks transforma; ADLS guarda archivos y Power BI presenta resultados.
- Colab sirve para practicar, pero sus archivos de runtime son temporales y sus rutas deben verificarse.
- Las APIs entregan datos estructurados —frecuentemente JSON—; protege las claves y controla errores.
- “Gratis” no siempre significa costo operativo cero; revisa límites, licencias, cómputo y condiciones vigentes.

**Fuente:** presentación ICARO `Herramientas en la nube.pptx.pdf` (7 páginas).

# APÉNDICE — Notas parciales de modelado dimensional
## OLTP, OLAP, esquemas, cargas y dimensiones lentamente cambiantes

*Apunte provisional preparado a partir de las notas disponibles durante la clase. Se ampliará cuando se compartan más contenidos o la presentación; todavía no se asigna un número de clase.*

## Explicación sencilla

**OLTP** es el sistema que ayuda a operar el negocio en el momento. Registra transacciones individuales y actualiza sus datos a medida que ocurren. Por ejemplo, cuando alguien paga en la caja de un supermercado, el sistema registra esa compra y actualiza el inventario.

**OLAP** es el entorno que ayuda a analizar el negocio y tomar decisiones. Reúne datos de muchas transacciones, suele conservar historia y permite consultas como “¿cuánto vendió cada tienda esta semana, por producto?”. En muchos casos recibe cargas batch periódicas y presenta los datos consolidados o resumidos.

| Aspecto | OLTP — operación | OLAP — análisis |
|---|---|---|
| Propósito | Ejecutar las operaciones cotidianas | Analizar resultados y apoyar decisiones |
| Trabajo típico | Registrar o actualizar una transacción puntual | Consultar y agregar datos de muchos registros |
| Actualización | Conforme ocurren las operaciones | A menudo mediante cargas batch periódicas |
| Datos | Actuales y detallados | Históricos, acumulados y con frecuencia consolidados |
| Estructura | Normalizada para reducir redundancia y mantener integridad transaccional | Desnormalizada o parcialmente normalizada para acelerar consultas analíticas; puede tener redundancia controlada |
| Ejemplo | Registrar una compra en caja | Comparar ventas por tienda, semana y producto |

**Cómo se relacionan:** no son opciones rivales. OLTP permite que la operación diaria funcione; OLAP usa datos extraídos de uno o más sistemas operacionales para estudiar tendencias y resultados. Un Data Warehouse suele cumplir el papel analítico OLAP. Las cargas batch son frecuentes, aunque la arquitectura puede variar según la necesidad de actualización.

## Diagramas ER y modelos dimensionales: estrella y copo de nieve

Un ERD puede dibujar tanto un modelo relacional de OLTP como uno analítico. La notación muestra entidades/tablas, atributos y relaciones; las cardinalidades 1:1, 1:N y N:M explican cuántos registros se vinculan. En una aplicación, por ejemplo, `cliente` se relaciona 1:N con `pedido`. Un pedido y un producto tienen una relación N:M, que se resuelve con `detalle_pedido`.

En un modelo dimensional, la tabla de **hechos** guarda eventos o medidas —por ejemplo, unidades, importe, descuento y costo por venta— y las **dimensiones** describen su contexto —cliente, producto, fecha y sucursal—. La imagen de ventas con una tabla de hechos conectada directamente a estas dimensiones representa un **esquema estrella**:

```text
                  DIM_CLIENTE
                       |
DIM_FECHA — VENTAS (hechos) — DIM_PRODUCTO
                       |
                  DIM_SUCURSAL
```

Por ejemplo, `DIM_FECHA` puede describir día, mes, trimestre y año; `DIM_CLIENTE`, nombre, segmento, ciudad y país; `DIM_PRODUCTO`, nombre, categoría, precio, proveedor y marca; y `DIM_SUCURSAL`, nombre, ubicación, ciudad, tamaño y región. Así, la pregunta “¿qué cantidad e importe se vendieron por producto y sucursal este mes?” combina las medidas de `VENTAS` con las descripciones de sus dimensiones. Solo se deben incluir atributos personales como un correo electrónico si existe una necesidad legítima; aplica minimización, acceso restringido y las políticas de privacidad correspondientes.

En una estrella, esos atributos descriptivos suelen estar juntos en su dimensión, por ejemplo ciudad dentro de `DIM_CLIENTE` y categoría dentro de `DIM_PRODUCTO`. Esto suele hacer las consultas más sencillas, con menos joins, aunque algunos valores descriptivos puedan repetirse.

El **copo de nieve** es una variación de la estrella: mantiene los hechos conectados a dimensiones principales, pero normaliza algunas de ellas en subdimensiones para reducir repeticiones. Por ejemplo, `DIM_CLIENTE` puede apuntar a `DIM_CIUDAD`; y la rama del producto puede continuar desde `DIM_PRODUCTO` a `DIM_CATEGORIA` y luego a `DIM_DEPARTAMENTO`. Este último diagrama de la clase muestra justamente esa rama de producto:

```text
VENTAS (hechos)
├── DIM_FECHA
├── DIM_CLIENTE ── DIM_CIUDAD
├── DIM_PRODUCTO ── DIM_CATEGORIA ── DIM_DEPARTAMENTO
└── DIM_SUCURSAL
```

| Diseño | Ventaja típica | Trade-off típico |
|---|---|---|
| Estrella | Menos tablas y joins; modelo sencillo e intuitivo para consultar | Algunos atributos descriptivos pueden repetirse |
| Copo de nieve | Reduce repetición y facilita mantener jerarquías y atributos compartidos en un solo lugar | Más tablas y joins; consulta y modelo menos directos, y el rendimiento puede verse afectado según el motor y la consulta |

No hay un patrón universalmente mejor. La elección depende de las necesidades de consulta, mantenimiento, consistencia y plataforma. **Estrella/copo de nieve** son patrones de modelado dimensional; **1FN/2FN/3FN** son formas normales; un **ERD** es el diagrama que puede representar ambos tipos de modelos. En analítica es frecuente desnormalizar dimensiones para facilitar consultas; el copo de nieve normaliza parte de ellas.

## Cargas de tablas de hechos y dimensiones lentamente cambiantes

Las cargas se diferencian por cuánto leen y qué tipo de cambios capturan:

| Estrategia | Qué hace | Consideración |
|---|---|---|
| Carga inicial | Pobla el Data Warehouse desde cero con todo el histórico disponible. Suele hacerse una vez al empezar. | Deja el punto de partida histórico completo. |
| Incremental append | Añade filas nuevas desde el último watermark (marca de progreso) o punto de corte. | Es eficiente, pero por sí sola no corrige filas existentes ni detecta borrados físicos. |
| Upsert / `MERGE` | Compara por una clave estable: inserta filas nuevas y actualiza las existentes que cambiaron. | Captura correcciones si la extracción trae las filas modificadas y la clave es consistente. |
| Full refresh | Vuelve a leer el origen completo y reemplaza o recrea toda la tabla. | Sencillo y refleja el snapshot actual, pero lee y procesa todo. |

**Carga inicial y full refresh no son sinónimos:** ambas pueden mover todo el conjunto, pero la inicial establece la población histórica al comenzar; un full refresh vuelve a reconstruir la tabla completa en ejecuciones posteriores.

**Ejemplo de carga:** el origen tiene 7 filas al ejecutar el pipeline; frente al destino, 2 son nuevas y 1 es una corrección de un registro ya conocido. El append mueve solo las 2 nuevas y deja sin aplicar la corrección. El upsert procesa 3 filas (2 inserciones y 1 actualización). El full refresh vuelve a procesar las 7 filas. Los números representan filas leídas/procesadas, no necesariamente el mismo costo en todos los motores.

Para registrar eliminaciones se necesita recibir esa información: por ejemplo, **CDC** (captura de cambios), un tombstone o un indicador de borrado lógico (*soft delete*). Si la fuente borra una fila sin dejar señal, append y upsert no pueden inferirlo solo de las filas entrantes; se puede reconciliar contra el origen o programar un full refresh periódico.

Para que una ejecución pueda repetirse de forma segura, conviene que append/upsert use una **clave estable** y un watermark controlado. La idempotencia significa que reintentar el mismo lote no genera duplicados ni resultados incorrectos; un `MERGE` por una clave no nula y única suele ayudar, pero no sustituye validar las claves ni manejar cambios y borrados.

### Slowly Changing Dimensions (SCD)

Las dimensiones pueden cambiar: por ejemplo, un cliente ficticio, Carlos, cambia su ciudad de Guadalajara a Córdoba. Las **Slowly Changing Dimensions (SCD)** son estrategias para decidir si se conserva o no la historia de esos atributos:

| Tipo | Qué ocurre ante un cambio | Qué se puede responder |
|---|---|---|
| SCD 0 | No se cambia el atributo original; por ejemplo, se conserva la fecha de nacimiento tal como se registró. | El valor original protegido. |
| SCD 1 | Se sobrescribe el dato en la misma fila. No se guarda historial del valor anterior. | El valor actual, no qué valor regía antes. |
| SCD 2 | Se inserta una nueva fila con una clave sustituta y fechas de vigencia; la versión anterior se conserva y se cierra. | El valor actual y el valor que regía en una fecha histórica. |

**Antes del cambio:** una única fila tiene `cliente_id = C001`, nombre `Carlos` y ciudad `Guadalajara`.

**Después con SCD 1:** se reemplaza Guadalajara por Córdoba en esa misma fila. Una consulta ve Córdoba, pero la ciudad anterior ya no está en la dimensión.

**Después con SCD 2:** se conserva la fila anterior y se agrega una versión nueva con otra clave sustituta:

```text
cliente_key | cliente_id | ciudad     | valid_from | valid_to   | is_current
101         | C001       | Guadalajara| 2025-01-01 | 2025-01-31 | No
205         | C001       | Córdoba    | 2025-02-01 | NULL       | Sí
```

`cliente_id` identifica a Carlos en el sistema de origen; `cliente_key` es la clave sustituta que identifica cada versión dimensional. Una venta histórica debe guardar la clave sustituta de la versión vigente en la fecha del hecho: una venta de enero apunta a `cliente_key = 101` (Guadalajara), mientras una venta desde febrero apunta a `cliente_key = 205` (Córdoba). Así, los informes históricos reflejan la ciudad del cliente cuando ocurrió cada venta.

El diseño responde a la pregunta de negocio: si solo importa el estado actual, SCD 1 puede ser suficiente; si importa reconstruir el estado histórico al momento de cada venta o evento, SCD 2 conserva esa historia. No todos los atributos necesitan la misma estrategia.
