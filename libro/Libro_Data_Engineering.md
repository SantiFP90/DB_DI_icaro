# Data Engineering — Libro completo
## Fundamentos, pipelines, modelado y orquestación

**Apuntes de estudio · Curso de Data Engineering en Azure · ICARO**<br>
**Edición de trabajo:** 29 de diciembre de 2026

Este libro reúne las Clases 1 a 5, un checkpoint de herramientas cloud y las notas complementarias disponibles. Es un manuscrito acumulativo: cada actualización amplía esta fuente única, conserva el contenido previo y regenera el PDF completo. Las explicaciones sintetizan el material de clase, añaden ejemplos propios y enlazan documentación oficial para ampliar conceptos.

Se incluyen cuatro cómics compartidos para explicar 1FN, 2FN, 3FN y el cierre de la normalización; se conservan como imágenes originales con su marca y cada figura tiene pie contextual. El ZIP anterior contiene el notebook de práctica y cuatro CSV, pero no cómics históricos. Las dos imágenes de arquitectura se incorporan como material de clase y se acompañan con aclaraciones para distinguir la ruta Azure del curso de las variantes posibles. La Clase 5 amplía el recorrido con Azure Data Factory, orquestación y movimiento de datos; sus ejemplos didácticos y temas solo mostrados, pero no practicados, se identifican con claridad.

## Contenido

1. [Parte I — Fundamentos de Ingeniería de Datos](#parte-i--fundamentos-de-ingeniería-de-datos)
2. [Parte II — Pipelines, transformación y gobernanza](#parte-ii--pipelines-transformación-y-gobernanza)
3. [Parte III — Herramientas en la nube](#parte-iii--herramientas-en-la-nube)
4. [Parte IV — Data Warehousing y Modelado Dimensional](#parte-iv--data-warehousing-y-modelado-dimensional)
5. [Parte V — Computación en la nube y servicios de Azure](#parte-v--computación-en-la-nube-y-servicios-de-azure)
6. [Parte VI — Orquestación y movimiento de datos en Azure](#parte-vi--orquestación-y-movimiento-de-datos-en-azure)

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

# PARTE IV — Data Warehousing y Modelado Dimensional
## Clase 3 · Data Warehousing y Modelado Dimensional

**Fuente:** presentación de Clase 3, *Data Warehousing y Modelado Dimensional* (47 páginas).

Esta clase conecta el diseño relacional con el análisis: parte de los sistemas operacionales, integra datos históricos para consultarlos, organiza medidas y dimensiones para responder preguntas del negocio y revisa cómo mantener esas tablas con cargas y estrategias de historial. Cierra relacionando el Data Warehouse tradicional con el Lakehouse usado en el curso.

## 1. Data Warehousing: del registro operacional al análisis

Un **Data Warehouse (DW)** es un repositorio analítico que integra datos de uno o más sistemas operacionales y conserva información histórica para facilitar consultas complejas y apoyar decisiones. Por ejemplo, ventas, compras, clientes y logística pueden estar en sistemas diferentes; al integrarlos, el negocio puede analizar qué productos se venden por región y época del año.

El DW no reemplaza a los sistemas que ejecutan las operaciones. Un sistema de caja registra una venta; el entorno analítico reúne ventas de muchas cajas, tiendas y períodos para compararlas. En la práctica, el DW incluye decisiones de integración, calidad, historial, modelado y actualización, no solo una base de datos de gran tamaño.

| Aspecto | OLTP — sistema operacional | OLAP / Data Warehouse — análisis |
|---|---|---|
| Objetivo | Registrar y sostener transacciones cotidianas | Consultar tendencias y apoyar decisiones |
| Operación típica | Insertar o actualizar una transacción puntual | Filtrar y agregar muchos registros |
| Ritmo de actualización | Cerca del momento en que ocurre la transacción | Mediante cargas periódicas o según la necesidad |
| Alcance temporal | Estado operativo actual y detalle reciente | Historia integrada de varios períodos |
| Estructura frecuente | Normalizada para integridad y mantenimiento transaccional | Estrella u otro esquema analítico, con redundancia descriptiva controlada |
| Ejemplo | Registrar un pago y descontar inventario | Comparar ventas por mes, producto, región y sucursal |

Es una distinción de propósito, no una regla rígida sobre tecnología o frecuencia: una plataforma puede atender varios patrones. Lo importante es evitar que consultas analíticas pesadas interfieran con la operación y diseñar cada modelo para el trabajo que debe resolver.

## 2. Modelo relacional, dependencias y diagrama ER

El **modelo relacional** organiza la información en tablas. Una tabla representa una entidad o relación; sus columnas describen atributos y sus filas representan registros. Una **clave primaria (PK)** identifica cada fila de manera única. Una **clave foránea (FK)** referencia una clave de otra tabla y permite expresar relaciones con integridad referencial.

Un **diagrama entidad-relación (ER)** es una representación del modelo antes de implementarlo. Muestra entidades, atributos, claves y cardinalidades:

- **1:1:** cada fila de una entidad se relaciona con, como máximo, una fila de la otra.
- **1:N:** un socio puede tener muchos préstamos; cada préstamo corresponde a un socio.
- **N:M:** una relación de muchos a muchos requiere una entidad asociativa. Por ejemplo, pedidos y productos se conectan mediante el detalle del pedido, que también puede guardar cantidad y precio de la línea.

El mismo ERD puede representar un modelo relacional operacional o un modelo analítico: describe tablas, atributos y relaciones, pero el propósito de cada tabla depende del diseño. El diagrama es una herramienta de comunicación que después se traduce a tablas, tipos, restricciones, PK y FK. La cardinalidad debe reflejar las reglas reales del negocio, no solamente la forma de dibujar las líneas.

### Actividad resuelta: biblioteca barrial

La consigna pide registrar socios, libros y fechas de préstamo/devolución. Para representar una biblioteca que puede tener varios ejemplares del mismo título, conviene separar el **libro del catálogo** de cada **ejemplar físico**. Así se puede prestar un ejemplar sin impedir que otro ejemplar del mismo ISBN también esté disponible.

```text
SOCIO 1 ───── N PRESTAMO N ───── 1 EJEMPLAR N ───── 1 LIBRO
```

| Entidad | Atributos sugeridos | Claves y propósito |
|---|---|---|
| `socio` | `socio_id`, `dni`, `nombre`, `direccion`, `telefono` | PK `socio_id`; `dni` único si la regla del sistema lo permite |
| `libro` | `libro_id`, `isbn`, `titulo`, `autor`, `genero` | PK `libro_id`; ISBN identifica una edición del catálogo cuando está disponible |
| `ejemplar` | `ejemplar_id`, `libro_id`, `estado` | PK `ejemplar_id`; FK `libro_id` permite tener varias copias del mismo libro |
| `prestamo` | `prestamo_id`, `socio_id`, `ejemplar_id`, `fecha_prestamo`, `fecha_devolucion_prevista`, `fecha_devolucion_real` | PK `prestamo_id`; FKs a socio y ejemplar; conserva cada movimiento |

Un préstamo nuevo registra quién retiró qué ejemplar y cuándo. La devolución completa el movimiento existente; no se borra el préstamo si se necesita conservar el historial. La regla “un ejemplar no puede estar prestado a dos socios al mismo tiempo” debe validarse al crear el préstamo, por ejemplo impidiendo que haya más de un préstamo activo por `ejemplar_id`. La forma de expresar esa restricción depende del motor de base de datos.

Si la actividad solo considera un registro por título y no varias copias, `libro` puede cumplir también el rol de ejemplar. La separación propuesta hace explícita una decisión de modelado útil en una biblioteca real y evita confundir el título bibliográfico con la unidad física que se entrega.

### Dependencias funcionales y normalización

Una **dependencia funcional** `A → B` significa que cada valor de `A` determina un único valor de `B`. Si `empleado_id` identifica a una persona, entonces `empleado_id → nombre_empleado`. En cambio, que dos columnas aparezcan juntas en una fila no demuestra que exista esa dependencia: debe sostenerse según las reglas del dominio.

Las formas normales ayudan a reducir redundancias y anomalías en modelos relacionales:

1. **1FN:** cada celda contiene un valor atómico; no se almacenan listas ni grupos repetidos dentro de una fila.
2. **2FN:** se cumple 1FN y cada atributo no clave depende de la clave completa. El problema aparece especialmente con claves compuestas: en una línea de pedido, el nombre del cliente depende de `cliente_id`, no de la combinación `(pedido_id, producto_id)`.
3. **3FN:** se cumple 2FN y los atributos no clave no dependen transitivamente de la clave. Si `empleado_id → departamento` y `departamento → ubicacion`, la ubicación puede pertenecer a una tabla de departamentos en lugar de repetirse por empleado.

Una síntesis habitual es: cada atributo depende de la clave, de toda la clave y de nada más que la clave. La normalización organiza los datos de operación; el modelo analítico puede volver a reunir información en estructuras desnormalizadas para simplificar consultas. No son objetivos contradictorios: optimizan cargas de trabajo diferentes.

## 3. Hechos, dimensiones y grano

El **modelo dimensional** prepara datos para preguntas analíticas. Se compone principalmente de una tabla de hechos y dimensiones:

- La **tabla de hechos** registra eventos medibles y las claves de su contexto. Puede contener cantidad, importe, costo o descuento, además de claves hacia fecha, producto, cliente y sucursal.
- Las **dimensiones** describen ese contexto: calendario, producto, cliente, ubicación y otras entidades que se usan para filtrar, agrupar o rotular resultados.

Antes de elegir columnas o escribir transformaciones, se define el **grano**: qué representa exactamente una fila de la tabla de hechos. Por ejemplo: “una fila por línea de producto vendida en una transacción”. Esta definición determina qué eventos entran, qué claves identifican el evento y qué medidas pueden agregarse. Mezclar granos (por ejemplo, una fila por venta con otra por resumen diario) vuelve ambiguas las métricas y puede duplicar resultados al hacer joins.

Un diseño ilustrativo de ventas:

```text
                      DIM_FECHA
                          |
DIM_CLIENTE ——— FACT_VENTAS ——— DIM_PRODUCTO
                          |
                     DIM_SUCURSAL
```

| Tabla | Ejemplos de atributos | Función |
|---|---|---|
| `fact_ventas` | `fecha_key`, `cliente_key`, `producto_key`, `sucursal_key`, `cantidad`, `importe`, `descuento`, `costo` | Una fila por el grano acordado; claves dimensionales y medidas |
| `dim_fecha` | fecha, día, mes, trimestre, año, indicador de feriado | Permite analizar por períodos y calendarios |
| `dim_cliente` | identificador de negocio, nombre, segmento, ciudad, país | Describe a quién se relaciona el hecho |
| `dim_producto` | identificador de negocio, nombre, categoría, proveedor, marca | Describe qué producto se vendió |
| `dim_sucursal` | identificador de negocio, nombre, ubicación, ciudad, región | Describe dónde ocurrió la venta |

Por ejemplo, `dim_fecha` puede contener día, mes, trimestre y año; `dim_cliente`, segmento, ciudad y país; `dim_producto`, categoría y proveedor; y `dim_sucursal`, ciudad y región. Así se puede responder “¿qué cantidad e importe se vendieron por producto y sucursal este mes?” combinando las medidas de ventas con las descripciones de sus dimensiones. Los atributos personales —como un correo— solo deben incluirse cuando exista una necesidad legítima, con minimización y acceso restringido.

Las **medidas** deben ser coherentes con el grano y con la forma de agregación. Cantidad e importe suelen sumarse entre transacciones; un porcentaje o saldo puede requerir una regla distinta. Los atributos descriptivos sirven para segmentar y agrupar. Por eso, la tabla de hechos suele tener muchas filas y claves; las dimensiones son el vocabulario que vuelve esas filas comprensibles para análisis.

## 4. Esquema estrella y copo de nieve

En un **esquema estrella**, la tabla de hechos se relaciona directamente con dimensiones relativamente desnormalizadas. Por ejemplo, una sola `dim_producto` puede incluir producto, categoría y proveedor; `dim_fecha` puede ofrecer día, mes, trimestre y año.

En un **esquema copo de nieve**, algunas dimensiones se separan en tablas relacionadas. La dimensión producto podría dividirse en producto, categoría y departamento. Esto reduce repetición en ciertos atributos, pero introduce más relaciones que deben recorrerse en las consultas.

```text
FACT_VENTAS
├── DIM_FECHA
├── DIM_CLIENTE ── DIM_CIUDAD
├── DIM_PRODUCTO ── DIM_CATEGORIA ── DIM_DEPARTAMENTO
└── DIM_SUCURSAL
```

| Criterio | Estrella | Copo de nieve |
|---|---|---|
| Estructura | Hechos conectados directamente a dimensiones más anchas | Algunas dimensiones se descomponen en subdimensiones |
| Consultas analíticas | Habitualmente menos joins y una lectura más directa | Más joins para recuperar jerarquías y atributos |
| Redundancia descriptiva | Puede repetirse dentro de las dimensiones | Puede reducirse en atributos compartidos |
| Mantenimiento | Un cambio puede afectar valores repetidos | Atributos centralizados en subdimensiones pueden ser más simples de mantener |
| Elección | Suele favorecer simplicidad de consulta y comprensión | Puede servir cuando jerarquías compartidas o redundancia justifican la complejidad |

Ambos esquemas pueden representar el mismo negocio y responder las mismas preguntas. El número de tablas o joins de un ejemplo didáctico no garantiza por sí solo un rendimiento: importan el volumen, los índices o el formato físico, el motor, la distribución de datos y la consulta concreta. La estrella es una opción frecuente para análisis, no una regla universal.

### Cómo comprobar un modelo dimensional

Antes de cargar datos, conviene poder responder:

1. ¿Qué evento representa una fila de `fact_ventas`?
2. ¿Qué dimensiones permiten analizarlo y qué claves las conectan?
3. ¿Qué medidas son sumables y cuáles requieren una agregación especial?
4. ¿Qué atributos deben conservar cambios históricos para interpretar hechos pasados?
5. ¿Las relaciones producen una fila de resultado por hecho, o algún join puede multiplicarla?

Estas preguntas conectan el modelado con la calidad: un esquema válido debe preservar el significado de los hechos, no solo tener PK y FK bien escritas.

## 5. Cargas de hechos: inicial, incremental y completa

La **carga inicial** popula el destino con el histórico disponible cuando se implementa el proceso. Luego se elige cómo mantenerlo:

| Estrategia | Qué procesa | Ventaja | Riesgo o costo |
|---|---|---|---|
| Inicial | Todo el histórico disponible al iniciar | Establece la base histórica | Puede requerir más tiempo y validación inicial |
| Incremental append | Filas nuevas desde un punto de progreso | Evita releer todo el historial | No corrige filas existentes ni detecta por sí sola eliminaciones |
| Upsert / `MERGE` | Filas nuevas y cambios encontrados por una clave estable | Inserta y actualiza en una misma lógica de sincronización | Requiere identificar correctamente claves, cambios y alcance de extracción |
| Completa / refresh | Vuelve a leer y reemplazar el conjunto completo | Sencilla de razonar para tablas pequeñas o recalculables | El trabajo crece con el volumen y puede requerir una estrategia de publicación segura |

La **carga inicial** establece la población histórica al comenzar el proceso; un **full refresh** vuelve a reconstruir toda la tabla en una ejecución posterior. Ambas pueden leer el conjunto completo, pero no son sinónimos: la primera crea el punto de partida y el segundo actualiza un destino que ya existía.

**Ejemplo de la clase:** si el origen tiene 7 filas y, respecto del destino, 2 son nuevas y 1 es una corrección, append procesa las 2 nuevas y deja la corrección pendiente; upsert procesa las 3 (inserta 2 y actualiza 1); refresh vuelve a leer las 7. El ejemplo compara filas afectadas, no mide por sí solo el costo de cada operación.

Una **marca de agua** (*watermark*) guarda el último valor confirmado, como una fecha de modificación o un identificador secuencial. Un patrón común es leer la marca, extraer los registros posteriores, escribirlos correctamente y recién entonces guardar la nueva marca. Si se avanza la marca antes de confirmar la carga, un fallo puede dejar datos sin procesar. Si hay registros tardíos o marcas repetidas, el diseño debe contemplarlos mediante ventanas de solapamiento, deduplicación o una clave que permita un `MERGE`.

El campo de extracción también importa: `fecha_creacion` puede encontrar altas, pero no detectar una corrección posterior. Para cambios se necesita, por ejemplo, `fecha_modificacion`, CDC u otra señal confiable. Los borrados requieren que la fuente los comunique (CDC, baja lógica/tombstone) o un proceso de reconciliación; una carga incremental que solo recibe filas presentes no puede deducir por sí sola qué desapareció.

Para que un reintento sea seguro, append o upsert necesita una clave estable y una marca de agua controlada. La idempotencia significa que repetir el mismo lote no crea duplicados ni resultados incorrectos; un `MERGE` sobre una clave validada puede ayudar, pero no reemplaza comprobar claves, cambios y eliminaciones.

En el flujo mostrado para Azure Data Factory, un `Lookup` lee la marca guardada, una actividad `Copy` solicita filas con una condición como `fecha_modificacion > marca`, y una actividad posterior actualiza la marca con el nuevo máximo. La actualización debe ocurrir después de confirmar la copia; si falla una etapa, el estado debe permitir reintentar sin saltarse registros.

## 6. Dimensiones cambiantes: SCD 0, 1 y 2

Las **Slowly Changing Dimensions (SCD)** describen estrategias para decidir cómo representar cambios en dimensiones. Ante el cambio de ciudad de un cliente:

| Tipo | Tratamiento | Historial disponible |
|---|---|---|
| SCD 0 | Mantiene inmutable el valor cargado | El valor original |
| SCD 1 | Sobrescribe el valor anterior en la fila existente | Solo el valor actual |
| SCD 2 | Conserva la versión anterior y agrega una fila nueva con vigencia | El valor actual y los valores válidos en períodos anteriores |

En SCD 2 se suele separar el identificador de negocio (`cliente_id`) de una clave sustituta (`cliente_key`) que distingue versiones. La dimensión puede incluir `valid_from`, `valid_to` y `is_current`:

```text
cliente_key | cliente_id | ciudad      | valid_from | valid_to   | is_current
101         | C001       | Guadalajara | 2025-01-01 | 2025-01-31 | false
205         | C001       | Córdoba     | 2025-02-01 | NULL       | true
```

Los hechos deben apuntar a la versión que correspondía en la fecha del evento. Así una venta anterior al cambio continúa asociada a Guadalajara, mientras una posterior se asocia a Córdoba. Si la tabla de hechos conserva solamente el identificador de negocio actual, no puede reconstruir automáticamente ese contexto histórico.

Un flujo lógico de SCD 2 compara los registros entrantes con la versión vigente, cierra la fila vigente cuando cambia un atributo histórico y luego inserta la nueva versión. Un `MERGE` puede cerrar o crear filas según el motor y la implementación; en muchos diseños, la inserción de la versión nueva se hace en una segunda operación. Se deben validar cambios nulos, duplicados en la fuente y la regla de que haya como máximo una versión vigente por entidad. SCD 1 suele ser suficiente para atributos donde solo interesa el valor corregido actual; SCD 2 se elige cuando la historia responde una pregunta de negocio.

## 7. Del Data Warehouse al Lakehouse: Bronze, Silver y Gold

Un DW tradicional suele presentar datos integrados y modelos preparados para análisis. Un **Lakehouse** combina almacenamiento en un data lake con capacidades de tablas y transacciones para procesar y consultar datos. En el patrón medallón, las capas representan distintos niveles de refinamiento:

| Capa | Propósito en el flujo del curso | Ejemplo de operación |
|---|---|---|
| Bronze | Conservar lo recibido en una forma cruda y trazable | `APPEND` de nuevos archivos o lotes de origen |
| Silver | Limpiar, validar e integrar los datos | `MERGE` de registros corregidos o nuevos |
| Gold | Publicar datos listos para consumo analítico | Tablas de hechos y dimensiones; `OVERWRITE` o `MERGE` según se reconstruya o actualice el modelo |

En la arquitectura enseñada, **Azure SQL es una fuente**, Data Factory orquesta y copia datos, Databricks transforma las capas y el destino analítico es **Delta Gold en Databricks**. No se agrega un Data Warehouse separado a esa ruta. Las herramientas de BI consultan o visualizan la capa Gold según el diseño del curso.

```text
Azure SQL / CSV / API
        │
        └── Data Factory: orquesta y copia ──> Bronze
                                                │
                                                └── Databricks: valida e integra ──> Silver
                                                                                     │
                                                                                     └── Databricks: modela ──> Gold
                                                                                                                  (hechos + dimensiones)
```

Los nombres Bronze/Silver/Gold describen responsabilidades, no productos independientes ni garantías automáticas de calidad. La elección concreta entre `APPEND`, `MERGE` y `OVERWRITE` depende de si llegan datos nuevos, correcciones o si se recalcula la tabla completa. El flujo debe ser idempotente, conservar trazabilidad y hacer visibles los errores de calidad antes de publicar Gold.

## 8. Síntesis de la Clase 3

- OLTP registra operaciones; OLAP organiza datos para análisis histórico y consultas agregadas.
- El modelo relacional y los diagramas ER ayudan a expresar entidades, claves y reglas antes de implementar tablas.
- Normalizar reduce redundancia operacional; una estrella puede desnormalizar dimensiones con intención para facilitar el análisis.
- El grano define lo que significa una fila de hechos y debe decidirse antes de diseñar medidas y joins.
- Carga inicial, incremental, `MERGE` y refresh completo resuelven necesidades distintas; las marcas de agua deben avanzar de forma segura.
- SCD 0 conserva el valor original, SCD 1 lo sobrescribe y SCD 2 conserva versiones para análisis histórico.
- En el curso, el modelo dimensional Gold vive en Delta sobre Databricks dentro del Lakehouse; Azure SQL permanece como fuente.

## 9. Fuentes y bibliografía — Clase 3

- Presentación de ICARO: `Clase 3.pdf`, *Data Warehousing y Modelado Dimensional*, 47 páginas. Temas: Data Warehousing y OLTP/OLAP, modelo relacional y ER, normalización, esquema estrella y copo de nieve, cargas de hechos, SCD 0/1/2 y transición a Lakehouse.
- Los ejemplos de biblioteca, grano y claves sustitutas de esta sección son desarrollos didácticos para explicar las reglas y no se atribuyen como diagramas adicionales de la presentación.

# PARTE V — Computación en la nube y servicios de Azure
## Clase 4 · Fundamentos de cloud computing y recursos de Azure

**Fuente:** presentación de ICARO `Clase 4 -.pptx.pdf` (42 páginas).

Esta clase introduce la computación en la nube, sus modelos de servicio y despliegue, y la organización de recursos en Azure. También recorre servicios que aparecen en el curso y el proceso general de aprovisionar recursos y conectarlos para mover datos. La nube facilita consumir infraestructura y plataformas bajo demanda, pero no elimina las decisiones de arquitectura, seguridad, operación ni costos.

## 1. Qué significa computación en la nube

La **computación en la nube** permite consumir recursos informáticos —como almacenamiento, redes, bases de datos y capacidad de procesamiento— a través de servicios administrados por un proveedor. En vez de adquirir y operar toda la infraestructura física, una organización aprovisiona los recursos que necesita mediante una consola, API o herramienta de automatización.

Características habituales del modelo:

- **Autoservicio bajo demanda:** una persona autorizada puede solicitar recursos sin gestionar directamente el hardware.
- **Acceso por red:** los servicios se administran y consumen mediante redes y protocolos compatibles.
- **Recursos compartidos y abstraídos:** el proveedor administra la infraestructura subyacente y asigna capacidad a sus clientes.
- **Elasticidad:** los recursos pueden ampliarse o reducirse según la demanda y las capacidades del servicio.
- **Medición del consumo:** el uso puede medirse y facturarse conforme a la unidad y condiciones de cada servicio.

Estas propiedades describen el modelo, no una garantía de que cualquier recurso escale de forma automática, cueste poco o esté disponible en toda región. La configuración, los límites del servicio, la demanda, los permisos y la tarifa vigente afectan el resultado. “Pago por uso” tampoco significa necesariamente “sin cargo cuando no lo uso”: algunos recursos facturan por estar aprovisionados, reservar capacidad o conservar datos.

## 2. Modelos de servicio y modelos de despliegue

Los modelos de servicio describen **qué administra el proveedor y qué administra el cliente**. Los modelos de despliegue describen **cómo se organiza el entorno cloud**; son dos dimensiones diferentes.

### IaaS, PaaS y SaaS

| Modelo | Qué consume el cliente | Responsabilidad que suele conservar | Ejemplo orientativo |
|---|---|---|---|
| **IaaS** — infraestructura como servicio | Componentes virtualizados, como máquinas, redes y discos | Sistema operativo, configuración, aplicaciones, datos y controles propios | Una máquina virtual en Azure |
| **PaaS** — plataforma como servicio | Una plataforma administrada para ejecutar aplicaciones, bases de datos o procesos | Código, datos, configuración y permisos; el proveedor administra más componentes de plataforma | Azure SQL Database o Azure Data Factory |
| **SaaS** — software como servicio | Una aplicación lista para usar a través de la red | Usuarios, datos introducidos, configuración y uso conforme al servicio | Una aplicación empresarial alojada por el proveedor |

Es un continuo de responsabilidades, no una escala de calidad. En IaaS el cliente suele tener más control y más tareas operativas; en SaaS el proveedor administra más capas, pero la organización sigue siendo responsable de las cuentas, permisos y datos que controla. Los límites exactos dependen del servicio y del contrato vigente.

### Nube pública, privada e híbrida

| Despliegue | Idea general | Consideración |
|---|---|---|
| **Pública** | Servicios provistos sobre la infraestructura cloud de un proveedor para varios clientes, con entornos y controles separados | Permite consumir servicios sin operar el centro de datos subyacente |
| **Privada** | Entorno cloud dedicado a una organización, operado por ella o por un proveedor | Puede ofrecer más control, pero requiere considerar operación, capacidad y costo |
| **Híbrida** | Integración de entornos privados o locales con servicios de nube pública | Requiere diseñar conectividad, identidad, seguridad y movimiento de datos entre entornos |

La **multinube** —usar servicios de más de un proveedor— es un concepto relacionado, pero no es sinónimo de nube híbrida. Una arquitectura puede ser híbrida sin ser multinube, o usar varios proveedores sin combinar un entorno privado/local.

## 3. Jerarquía de recursos en Azure

Azure agrupa recursos en ámbitos jerárquicos para organizar administración, acceso y facturación. En una organización puede haber grupos de administración por encima de las suscripciones; para el trabajo cotidiano del curso es útil reconocer esta ruta:

```text
Directorio de Microsoft Entra ID
└── Suscripción
    └── Grupo de recursos
        ├── Cuenta de almacenamiento
        ├── Fábrica de datos
        └── Workspace de Databricks
```

- **Directorio / tenant:** representa el entorno de identidad donde se administran usuarios, grupos y aplicaciones. No es lo mismo que una suscripción de Azure.
- **Suscripción:** ámbito para organizar y facturar recursos, aplicar límites y administrar acceso. Una persona puede tener acceso a más de una suscripción.
- **Grupo de recursos:** contenedor lógico de recursos relacionados. Ayuda a aplicar permisos y a administrar juntos componentes de una solución; no es una carpeta física ni garantiza que todos los recursos estén en la misma ubicación.
- **Recurso:** instancia concreta de un servicio, como una cuenta de almacenamiento, una base de datos o un workspace.

Algunos permisos pueden heredarse desde ámbitos superiores. Conviene asignar solo los roles necesarios a las identidades adecuadas, revisar el alcance de cada asignación y evitar credenciales compartidas o permisos amplios para resolver una conexión temporal.

### Región y ubicación

Al crear un recurso se puede elegir una **región** cuando el servicio lo permite. La ubicación influye en latencia, residencia de datos, disponibilidad del servicio y posibles costos de transferencia. No todos los servicios o características están disponibles en todas las regiones, y una región elegida para un recurso no obliga a que los recursos relacionados se creen allí.

La región no es una recomendación fija ni una promesa de disponibilidad. Antes de aprovisionar, hay que comprobar requisitos de residencia y cumplimiento, compatibilidad del servicio, conectividad con las fuentes y destinos, resiliencia requerida y precios vigentes. La elección de región también puede afectar a los datos que se transfieren entre servicios.

## 4. Servicios de datos del curso y sus responsabilidades

Los nombres de productos pueden parecer intercambiables, pero resuelven funciones diferentes. En el flujo principal estudiado, Azure SQL aporta datos de origen, Azure Data Factory coordina la copia, Azure Storage conserva archivos o datos del lago y Databricks realiza transformaciones; las tablas analíticas se publican en Delta Gold. Power BI puede consumir el resultado para informes.

| Servicio | Responsabilidad principal | No confundir con |
|---|---|---|
| **Azure Blob Storage / ADLS Gen2** | Almacenamiento de objetos y archivos; ADLS Gen2 agrega capacidades de espacio de nombres jerárquico para escenarios de analítica | Un motor SQL o una herramienta de orquestación |
| **Azure Data Factory (ADF)** | Conectar fuentes y destinos, orquestar actividades y ejecutar movimientos de datos compatibles | El almacenamiento persistente del lago o el motor general de transformaciones pesadas |
| **Azure Databricks** | Plataforma de cómputo y analítica para procesar datos; en el curso transforma y publica tablas Delta | Una cuenta de almacenamiento por sí sola |
| **Azure SQL Database** | Base de datos relacional administrada, adecuada como fuente operacional en el ejemplo del curso | El destino Delta Gold de esa arquitectura |
| **Azure Synapse Analytics** | Conjunto de capacidades analíticas de Azure que integra experiencias de SQL, Spark y pipelines, entre otras | Un único tipo de base de datos o un reemplazo idéntico de cualquier servicio del stack |
| **Microsoft Fabric** | Plataforma SaaS integrada de analítica, con experiencias y elementos que trabajan sobre OneLake | Un sinónimo de Databricks o una extensión automática del flujo del curso |
| **Power BI** | Modelar, explorar y visualizar información para análisis y reportes | El proceso de ingesta o la capa de almacenamiento original |

La tabla es una orientación funcional y no una comparación exhaustiva de productos, capacidades o precios. En particular, Azure Synapse y Microsoft Fabric abarcan varias experiencias; su elección requiere revisar el caso de uso y el estado actual de cada servicio.

### Arquitectura vista en el curso

```text
Azure SQL / archivos CSV
          │
          ▼
Azure Data Factory ── coordina y copia ──> Blob Storage / ADLS (Bronze)
                                               │
                                               ▼
                                      Databricks transforma
                                               │
                                               ▼
                                    Delta Silver → Delta Gold
                                      (hechos + dimensiones)
                                               │
                                               ▼
                                           Power BI
```

El diagrama resume responsabilidades, no exige una implementación idéntica en todos los proyectos. **Azure SQL es una fuente; el destino analítico del curso es Delta Gold en Databricks; no se añade un Data Warehouse separado a esta ruta.** Data Factory programa y coordina las actividades y puede copiar datos mediante conectores compatibles; Databricks ejecuta las transformaciones y el almacenamiento de tablas Delta se apoya en el almacenamiento configurado para la plataforma.

En cada límite hay que especificar formato, esquema, autenticación, permisos, red y comportamiento ante errores. Un pipeline no está completo solo porque una copia termine: también debe comprobar volumen, calidad, duplicados, trazabilidad y posibilidad de reintento sin perder ni repetir datos de forma indebida.

## 5. Aprovisionar recursos y conectarlos con criterio

Un flujo de trabajo de alto nivel para preparar una práctica cloud:

1. **Definir el objetivo y el flujo de datos.** Precisar qué origen se leerá, qué resultado se necesita y qué servicios son realmente necesarios.
2. **Revisar el contexto de la cuenta.** Confirmar directorio, suscripción, permisos y límites disponibles antes de crear recursos.
3. **Elegir región y grupo de recursos.** Considerar proximidad de fuentes/destinos, requisitos de residencia, disponibilidad y costos; usar nombres que permitan identificar el propósito.
4. **Crear y configurar los servicios.** Aplicar autenticación adecuada, acceso mínimo, redes y opciones de almacenamiento requeridas por el caso.
5. **Establecer conexiones.** En ADF, una conexión o *linked service* describe cómo llegar a un origen o destino; un dataset puede describir la estructura o ubicación de los datos. Mantener secretos fuera del código y de los repositorios.
6. **Construir y ejecutar una prueba pequeña.** Validar que la identidad pueda acceder, que el esquema y los datos sean correctos y que los registros lleguen al destino esperado.
7. **Observar, documentar y limpiar.** Revisar ejecuciones, errores y consumo; conservar lo necesario y eliminar con cuidado los recursos de prueba que ya no se usarán.

Los nombres exactos de botones, opciones, conectores y precios pueden variar con el portal y la evolución de Azure. Esta secuencia describe decisiones y controles, no una guía de interfaz inmutable. Eliminar un grupo de recursos puede borrar todos sus componentes y datos; antes de hacerlo, verificar dependencias, retención y cualquier material que deba conservarse.

## 6. Costos, límites y responsabilidad operativa

El proveedor administra infraestructura física y puede ofrecer escalado o servicios gestionados; el cliente sigue tomando decisiones que afectan disponibilidad, seguridad y factura. El consumo puede depender de horas aprovisionadas, capacidad de cómputo, almacenamiento, solicitudes, transferencia, licencias y nivel de servicio.

- Un servicio detenido puede seguir generando cargos por almacenamiento, direcciones reservadas u otros componentes.
- Un recurso de cómputo encendido sin trabajo puede acumular costo.
- Transferir datos entre regiones o hacia redes externas puede tener cargos.
- Las cuotas y ofertas gratuitas están sujetas a condiciones y pueden cambiar.
- Alertas y presupuestos ayudan a detectar consumo, pero no siempre bloquean automáticamente el gasto.

Los ejemplos de la clase sirven para entender que los servicios tienen costos y límites; **no deben leerse como precios actuales ni como garantía de un nivel gratuito**. Antes de desplegar, consulta la calculadora y la documentación de precios del proveedor para la región, configuración y fecha de uso concretas. Para una práctica, usa el tamaño mínimo viable, establece alertas y verifica qué recursos continúan activos al terminar.

## 7. Síntesis de la Clase 4

- Cloud computing ofrece recursos bajo demanda y medidos; no significa costo cero ni elimina la responsabilidad del cliente.
- IaaS, PaaS y SaaS describen responsabilidades del servicio; nube pública, privada e híbrida describen modelos de despliegue.
- Directorio, suscripción, grupo de recursos y recurso son ámbitos distintos; región y permisos deben elegirse deliberadamente.
- Blob/ADLS almacena datos, ADF coordina y mueve datos, Databricks procesa y Delta Gold publica el modelo analítico del curso.
- Azure SQL es una fuente en esta arquitectura; Synapse y Fabric son plataformas más amplias que se comparan por caso de uso, no como equivalentes directos.
- Antes de crear recursos, validar permisos, región, seguridad y costo; después, observar la ejecución y limpiar con cuidado.

## 8. Fuentes y bibliografía — Clase 4

- Presentación de ICARO: `Clase 4 -.pptx.pdf`, 42 páginas. Temas: computación en la nube, modelos IaaS/PaaS/SaaS y público/privado/híbrido, organización de recursos de Azure, servicios utilizados en el curso y aprovisionamiento/conexión para mover datos.
- [Microsoft Learn: introducción a Azure Data Factory](https://learn.microsoft.com/en-us/azure/data-factory/introduction).
- [Microsoft Learn: Azure SQL Database como servicio PaaS](https://learn.microsoft.com/en-us/azure/azure-sql/database/sql-database-paas-overview?view=azuresql).
- [Microsoft Learn: introducción a Azure Synapse Analytics](https://learn.microsoft.com/en-us/azure/synapse-analytics/overview-what-is).
- [Microsoft Learn: información general de Microsoft Fabric](https://learn.microsoft.com/en-us/fabric/fundamentals/microsoft-fabric-overview).
- Las descripciones de responsabilidades y el diagrama de arquitectura son una síntesis didáctica del material del curso; las capacidades, regiones, límites y precios deben confirmarse en la documentación vigente del proveedor.

# PARTE VI — Orquestación y movimiento de datos en Azure
## Clase 5 · Introducción a Azure Data Factory

**Fuente principal:** presentación de ICARO `Clase 5 -.pptx.pdf` (39 páginas). Las definiciones y el recorrido de práctica parten de esa presentación; los ejemplos adicionales se identifican como didácticos. Las ofertas, los límites del portal y los precios pueden cambiar, por lo que no se tratan como valores vigentes.

Esta clase presenta **Azure Data Factory (ADF)** como servicio administrado de integración de datos. El foco es construir un pipeline que copie archivos desde Azure Blob Storage hacia Azure SQL Database, automatizar su ejecución mediante triggers y revisar el resultado en el monitor. La transformación con Data Flows se muestra como posibilidad, pero no se ejecuta en esta práctica.

## 1. ADF: conectar, mover y coordinar

ADF permite definir flujos de integración y coordinar actividades entre almacenes y servicios. En vez de escribir un programa propio para cada copia, se describen las conexiones, los datos de entrada y salida, las actividades y sus dependencias. ADF ejecuta y supervisa el flujo usando la infraestructura configurada para la tarea.

ADF puede participar en procesos **ETL** (extraer, transformar y luego cargar) o **ELT** (extraer, cargar y transformar en el destino). La actividad **Copy** realiza el movimiento; no implica, por sí sola, que los datos hayan quedado limpios o transformados. Una transformación puede ocurrir en el destino, en una actividad especializada o en un servicio externo coordinado por el pipeline.

En el entorno de la presentación se muestran Blob Storage (`icaroazure`, con los contenedores `ventas` y `landing`), Azure Data Factory (`icaro-adf`), Azure SQL (`icarosql` / `ventasdb`) y Event Grid. El ejercicio parte de CSV y tablas de destino vacías. Los nombres sirven para reconocer el ejemplo de clase, no para recomendar convenciones de producción.

### ¿Azure Data Factory o Data Factory en Microsoft Fabric?

**Microsoft Fabric** es una plataforma SaaS integrada; **Data Factory in Fabric** es su experiencia para integrar y orquestar datos. No son el mismo producto que Azure Data Factory (ADF), que es un servicio PaaS independiente de Azure. Comparten ideas como pipelines y actividades, pero no son idénticos ni se migran automáticamente.

| Aspecto | Azure Data Factory | Data Factory in Fabric |
|---|---|---|
| Contexto | Servicio independiente de Azure | Integrado en un workspace de Fabric y su ecosistema, incluido OneLake |
| Conexiones y datos | Linked Services y Datasets | Connections; no requiere Datasets separados |
| Ejecución | Integration Runtime elegido/configurado según el escenario | Cómputo administrado por Fabric; para acceso local se usa el gateway correspondiente |
| Publicación y ejecución | Se publican los cambios antes de ejecutar el pipeline publicado | Se guarda y ejecuta desde la experiencia de Fabric |
| Operación | Triggers y monitoreo de ADF | Programación/eventos y monitoreo integrados en Fabric |

**Orientación:** para esta Clase 5 y la práctica con Blob, Azure SQL, Linked Services, Datasets e Integration Runtime, sigue el flujo de ADF. Data Factory in Fabric puede encajar si la solución ya se organiza alrededor de Fabric y OneLake y se busca integrar la orquestación en ese workspace. Antes de decidir, verifica que los conectores, actividades, requisitos de red y formas de monitoreo que necesitas estén disponibles en la opción elegida; capacidades y costos difieren. Una migración requiere evaluar compatibilidad y planificar cambios, no asumir que basta con importar o publicar el pipeline.

### El modelo mental: cuatro piezas conectadas

| Pieza | Pregunta que responde | Ejemplo |
|---|---|---|
| **Linked Service** | ¿A qué servicio me conecto y con qué configuración? | Cuenta de Blob Storage o servidor de Azure SQL |
| **Dataset** | ¿Qué archivo, carpeta o tabla usaré dentro del servicio? | Un CSV de un contenedor o una tabla SQL |
| **Activity** | ¿Qué acción ejecuto? | Copiar el CSV al destino |
| **Pipeline** | ¿Cómo agrupo y coordino las actividades? | Copiar varios archivos en un orden y manejar fallos |

Una analogía: el **Linked Service** es la conexión al edificio; el **Dataset** identifica la sala o el objeto concreto; la **Activity** es el trabajo que se realiza; el **Pipeline** organiza los trabajos y sus dependencias. Una conexión no describe por sí sola el archivo o la tabla, y un dataset no guarda las credenciales de conexión.

## 2. Linked Services, datasets y credenciales

Un **Linked Service** configura cómo ADF alcanza un almacén o servicio: tipo de conector, cuenta o servidor, base de datos, autenticación y otros parámetros que requiera el conector. No conviene colocar claves en el código ni en el repositorio. Para un entorno real, se elige un método de autenticación autorizado y se limita el acceso a lo necesario; los secretos pueden integrarse con Azure Key Vault.

Un **dataset** representa los datos concretos con los que trabajará una actividad. Para Blob puede señalar contenedor, carpeta, nombre de archivo y formato. Para Azure SQL puede señalar la tabla. El dataset referencia el Linked Service correspondiente.

### Ejemplo de configuración conceptual

Para copiar un archivo de Blob a una tabla SQL se necesitan dos conexiones y dos datasets:

| Elemento | Configuración conceptual |
|---|---|
| Linked Service de origen | Cuenta de almacenamiento Blob y método de autenticación |
| Dataset de origen | Contenedor `landing`, ruta y formato CSV |
| Linked Service de destino | Servidor y base Azure SQL, con autenticación segura |
| Dataset de destino | Tabla de destino ya creada en la base |
| Copy Activity | Dataset de entrada, dataset de salida y, si hace falta, mapeo de columnas |

La conexión se prueba antes de ejecutar la copia. También se comprueba que la identidad pueda leer el contenedor y escribir en la tabla. Que ADF muestre una conexión configurada no garantiza que el permiso siga vigente ni que el esquema de origen coincida con el de destino.

## 3. Integration Runtime: dónde se ejecuta el trabajo

El **Integration Runtime (IR)** es la infraestructura de integración que conecta actividades y Linked Services y proporciona capacidades de movimiento o ejecución. El tipo se elige según la red y el trabajo requerido:

| Tipo de IR | Quién lo administra | Cuándo se usa |
|---|---|---|
| **Azure IR** | Azure | Copias entre servicios cloud compatibles y ejecución administrada en Azure |
| **Self-hosted IR** | El equipo instala y mantiene el runtime | Acceso a fuentes locales o redes privadas a las que Azure IR no llega |
| **Azure-SSIS IR** | Azure administra la infraestructura para ejecutar SSIS | Migración o ejecución de paquetes SSIS existentes |

En la práctica se usa **AutoResolveIntegrationRuntime**, un Azure IR administrado. No es una regla que el IR predeterminado pueda llegar a cualquier origen: si el dato está detrás de una red privada o en un equipo local, hay que resolver conectividad y seleccionar un runtime compatible. El IR también afecta dónde se ejecuta la integración y qué servicios puede alcanzar; no sustituye los permisos del origen y el destino.

## 4. Activities: mover datos y controlar el flujo

Las actividades se agrupan por la responsabilidad que cumplen:

| Grupo | Actividad | Para qué sirve | Ejemplo |
|---|---|---|---|
| Movimiento | **Copy** | Copia datos de un origen a un destino compatible | CSV de Blob a una tabla SQL |
| Movimiento / limpieza | **Delete** | Elimina archivos o datos cuando el conector lo admite | Limpiar una carpeta temporal después de validar la carga |
| Consulta | **Lookup** | Lee un resultado pequeño para tomar una decisión | Obtener un parámetro o revisar una tabla de control |
| Metadatos | **Get Metadata** | Lee propiedades de archivos, carpetas o tablas | Obtener nombres de archivos o fecha de modificación |
| Control | **Set Variable** | Asigna un valor a una variable del pipeline | Guardar una fecha de proceso |
| Control | **Execute Pipeline** | Invoca otro pipeline | Separar un flujo general en subprocesos reutilizables |
| Control | **Wait** | Pausa durante un intervalo configurado | Esperar antes de una comprobación posterior |
| Control | **If Condition / ForEach** | Decide una rama o repite actividades sobre elementos | Procesar archivos enumerados por una actividad anterior |

**Copy** es la actividad de la práctica. Las actividades de control no copian ni transforman los datos: organizan decisiones, parámetros, repeticiones y dependencias. **Lookup** y **Get Metadata** recuperan valores pequeños o propiedades; no son sustitutos para copiar un conjunto de datos completo.

### Dependencias y resultados

Las flechas entre actividades determinan cuándo puede empezar una actividad siguiente. Los estados de dependencia más comunes de la presentación son:

- **Success:** continuar solo si el paso anterior terminó correctamente.
- **Failure:** ejecutar una ruta de error si falló.
- **Completion:** continuar cuando el paso anterior termine, haya sido exitoso o no.

Por ejemplo, un paso de validación puede depender de `Success` de la copia. Una notificación de error puede depender de `Failure`. `Completion` sirve para tareas que deben ocurrir al finalizar de cualquier modo, pero no convierte un fallo anterior en éxito. Diseñar la ruta de error explícitamente ayuda a evitar que un pipeline parezca exitoso cuando faltó una carga.

## 5. Actividad guiada: CSV de Blob a Azure SQL

El objetivo de clase es copiar archivos CSV desde Blob Storage hacia tablas de Azure SQL. El flujo declarado en la presentación se denomina `pl_ventas_blob_a_sql` y muestra actividades de copia como `cp_tiendas`, `cp_productos` y `cp_clientes`. El manuscrito no inventa el nombre de la cuarta tabla mencionada en la preparación del entorno.

### Antes de ejecutar

1. Confirma la suscripción y el grupo de recursos correctos; verifica la región y que los servicios de la práctica estén disponibles.
2. Revisa que los CSV estén en el contenedor y ruta esperados y que las tablas de destino existan.
3. Crea y prueba un Linked Service para Blob y otro para Azure SQL.
4. Crea los datasets de entrada y salida, apuntando al archivo o tabla correctos.
5. Agrega el pipeline y una Copy Activity por cada carga requerida.
6. Revisa el formato, los encabezados, los tipos y el mapeo entre columnas del archivo y la tabla.
7. Guarda, publica y ejecuta; comprueba el run y las actividades en el monitor.

En el flujo dibujado en la presentación, cada Copy Activity puede depender del éxito de la anterior. En otro diseño, copias independientes podrían correr en paralelo. Se elige el orden según dependencias de datos reales: por ejemplo, no conviene validar una tabla de hechos contra dimensiones que aún no se cargaron.

### Ejemplo didáctico: carga diaria de ventas

Supongamos un archivo `ventas_2026-12-29.csv` que llega al contenedor `landing` y una tabla `dbo.ventas_staging` ya preparada. Un pipeline posible es:

```text
Trigger de horario o de evento
    → Copy: landing/ventas_2026-12-29.csv
      → dbo.ventas_staging
        → validar la ejecución y las filas copiadas
```

La fecha y el nombre de archivo son ilustrativos. En un flujo parametrizado, la ruta y la fecha se reciben como parámetros en vez de escribirlas a mano en cada actividad. ADF mueve el contenido; si se necesita deduplicar, aplicar reglas de negocio o publicar datos limpios, debe añadirse el paso correspondiente y definirse cómo se identifica una repetición.

**Cómo comprobar el resultado:** confirmar el estado `Succeeded`, revisar el detalle de la Copy Activity, verificar el destino y contrastar el número de filas con el origen. Una ejecución correcta significa que la actividad terminó según su configuración; no demuestra automáticamente que cada valor sea correcto o que no haya filas repetidas.

## 6. Pipelines y automatización con triggers

Un **pipeline** agrupa actividades relacionadas y sus dependencias. Puede ejecutarse manualmente mientras se prueba o publicarse y lanzarse mediante un **trigger**. El trigger inicia una ejecución; no define por sí mismo la lógica de copia, las credenciales ni la calidad de datos.

| Tipo de trigger | Cuándo inicia el pipeline | Ejemplo |
|---|---|---|
| **Schedule** | En horarios o recurrencias configuradas | Ejecutar una carga diaria |
| **Event** | Cuando ocurre un evento externo compatible | Reaccionar a la llegada de un archivo a Blob |
| **Tumbling Window** | Para ventanas de tiempo contiguas y no superpuestas | Procesar cada intervalo horario con su ventana identificable |

Un Schedule sirve para trabajo periódico; un Event evita esperar al próximo horario cuando el origen emite una notificación; Tumbling Window se usa cuando el procesamiento se organiza por ventanas de tiempo y se necesita administrarlas como intervalos. La elección depende de si el proceso se dispara por reloj, por evento o por intervalos temporales que deben quedar rastreables.

Para un evento de almacenamiento, Event Grid entrega la notificación a Data Factory. En el entorno de la clase se registra el proveedor de Event Grid en la suscripción antes de crear el trigger de evento. La configuración exacta y los eventos disponibles dependen del recurso y del servicio; hay que verificar los requisitos actuales en Azure.

**Prueba segura:** primero valida el pipeline manualmente con un archivo controlado; luego configura el trigger y confirma que se active una sola vez por el evento o período esperado. Al cambiar una ruta o filtro, revisa que no procese archivos históricos accidentalmente.

## 7. Data Flows y relación con Databricks

Un **Mapping Data Flow** permite diseñar transformaciones visuales, como filtrar, unir tablas, agregar y crear columnas. A diferencia de Copy, modifica los datos mediante operaciones de transformación y se ejecuta sobre cómputo Spark administrado. El arranque del cómputo puede tardar y consumir recursos; en la clase se muestra el lienzo, pero no se ejecuta el flujo.

Otra opción es coordinar un notebook o trabajo de Azure Databricks desde una actividad de ADF. En el curso, ADF queda a cargo del movimiento y la orquestación, mientras que Databricks se utiliza para procesar con Spark y trabajar con Delta. La presentación anticipa ese trabajo para una clase posterior; no implica que la clase 5 haya configurado o ejecutado Databricks.

| Necesidad | Camino posible |
|---|---|
| Copiar un archivo sin transformarlo | Copy Activity |
| Limpiar o agregar con diseño visual | Mapping Data Flow |
| Ejecutar transformaciones Spark en un notebook | Actividad de Databricks / notebook, según configuración |
| Coordinar pasos, horarios y dependencias | Pipeline y triggers de ADF |

No se elige Data Flow solo porque exista: hay que considerar volumen, complejidad, tiempo de arranque, costo, capacidades del destino y mantenimiento. Para transformaciones pequeñas en SQL, puede ser más simple ejecutarlas en el propio motor SQL; para la ruta del curso, la transformación Spark se aborda con Databricks.

## 8. Monitoreo, diagnóstico y recuperación

El monitor distingue la **ejecución del pipeline** (*Pipeline Run*) de las **ejecuciones de sus actividades** (*Activity Runs*). El run general indica el resultado del flujo; el detalle por actividad muestra dónde empezó el problema, qué tipo de actividad falló y el mensaje de error.

| Señal | Qué revisar |
|---|---|
| Pipeline en `Failed` | Actividad fallida, dependencia, parámetros y mensaje detallado |
| Copy Activity falla | Acceso al origen/destino, ruta, esquema, tipos, conectividad e IR |
| No aparecen filas en destino | Dataset apuntado, filtros, mapeo, permisos de escritura y ejecución asociada |
| Trigger no se dispara | Estado publicado/activado, horario o filtro de evento, permisos y registro de Event Grid |
| Una actividad se omite | Condición de dependencia y resultado de la actividad anterior |
| El run tarda demasiado | Volumen, conectividad, cola/arranque del runtime y recursos del destino |

Un proceso disciplinado de diagnóstico:

1. Abre el run correcto por hora, pipeline y estado; registra su identificador.
2. Entra en Activity Runs y localiza la primera actividad con error u omisión.
3. Lee el mensaje y los detalles de entrada/salida; oculta credenciales o datos personales al compartir capturas.
4. Comprueba conexión, permisos, ruta, esquema, parámetros e Integration Runtime.
5. Corrige la causa y reejecuta solo cuando sea seguro; confirma el estado y valida el destino.

La reejecución puede volver a escribir datos. Antes de reintentar, determina si la carga es idempotente: repetirla no debería duplicar ni corromper el resultado. Si no está diseñado para reintentos, usa un destino de staging, claves de negocio y una estrategia de carga explícita. Un mensaje de error detallado ayuda a diagnosticar, pero no reemplaza la comprobación de los datos finales.

## 9. Buenas prácticas para una carga confiable

- **Nombres claros:** usar nombres consistentes para pipelines y actividades; la presentación muestra `pl_ventas_blob_a_sql` y nombres de copia con prefijo `cp_`.
- **Parámetros y variables:** separar valores que cambian —fecha, archivo, carpeta o tabla— de la definición fija del pipeline.
- **Secretos protegidos:** no incluir claves, tokens ni cadenas sensibles en el notebook, el Markdown, los logs ni GitHub; usar autenticación segura y un almacén de secretos aprobado.
- **Errores explícitos:** definir las dependencias de éxito y fallo; registrar y notificar errores relevantes en lugar de ocultarlos.
- **Validación de datos:** comparar esquema y volumen, identificar duplicados y conservar evidencia del resultado.
- **Ejecución eficiente:** copiar solo lo necesario y elegir el runtime apropiado para la red y el volumen.
- **Costo controlado:** revisar recursos activos, tiempo de cómputo y condiciones de planes gratuitos antes de ejecutar.
- **Publicación consciente:** probar cambios en un entorno adecuado y verificar qué definición se publicó antes de habilitar triggers.

La presentación menciona una oferta gratuita de Azure SQL Serverless y algunos límites mensuales. Esos valores son parte del material recibido y pueden variar según fecha, región, cuenta y condiciones del servicio; no se usan aquí como promesa de gratuidad ni como referencia de precio vigente. Verifica los términos actuales antes de aprovisionar recursos.

## 10. Repaso de la clase

1. **¿En qué se diferencian Linked Service y dataset?**

   El Linked Service define la conexión al almacén; el dataset identifica el archivo, carpeta o tabla concreta que consume una actividad.

2. **¿Copy transforma automáticamente un CSV en datos limpios?**

   No necesariamente. Copy mueve datos y puede convertir formatos o mapear columnas según configuración; las reglas de limpieza deben diseñarse y verificarse.

3. **¿Qué tipo de IR usarías para Blob y SQL cloud compatibles? ¿Y para un servidor local inaccesible desde Azure?**

   Normalmente un Azure IR para la copia cloud; un Self-hosted IR puede ser necesario para alcanzar redes locales o privadas, con conectividad configurada.

4. **¿Cuál trigger usarías para una carga todos los días a una hora definida? ¿Y al llegar un archivo?**

   Schedule para el horario diario; Event para la llegada de un archivo si el origen y la configuración admiten ese evento.

5. **Si una notificación depende de `Failure`, ¿se ejecuta cuando la copia tiene éxito?**

   No. La dependencia selecciona la ruta que corresponde al estado de la actividad previa.

6. **¿Qué hay que verificar antes de reejecutar una copia fallida?**

   Si el intento anterior escribió datos, si repetir la copia produce duplicados y si el destino admite una estrategia de reintento segura.

## 11. Glosario breve

| Término | Significado |
|---|---|
| ADF | Azure Data Factory, servicio de integración y orquestación de datos |
| Pipeline | Conjunto coordinado de actividades para realizar un flujo |
| Activity | Acción declarada dentro de un pipeline |
| Linked Service | Configuración de conexión a un almacén o servicio |
| Dataset | Referencia descriptiva a un archivo, carpeta, tabla u otros datos |
| Integration Runtime | Infraestructura de integración para mover datos o ejecutar capacidades compatibles |
| Trigger | Configuración que inicia un pipeline según horario, evento o ventana |
| Pipeline Run | Una ejecución concreta de un pipeline |
| Activity Run | Una ejecución concreta de una actividad dentro del pipeline |
| Data Flow | Diseño visual de transformaciones ejecutadas en Spark administrado |

## 12. Fuentes y bibliografía — Clase 5

- Presentación de ICARO: `Clase 5 -.pptx.pdf` (39 páginas). Fuente principal para conceptos, escenario de práctica y actividades.
- [Microsoft Learn: Pipelines and activities in Azure Data Factory](https://learn.microsoft.com/en-us/azure/data-factory/concepts-pipelines-activities).
- [Microsoft Learn: Linked services in Azure Data Factory](https://learn.microsoft.com/en-us/azure/data-factory/concepts-linked-services).
- [Microsoft Learn: Integration runtime in Azure Data Factory](https://learn.microsoft.com/en-us/azure/data-factory/concepts-integration-runtime).
- [Microsoft Learn: Pipeline execution and triggers](https://learn.microsoft.com/en-us/azure/data-factory/concepts-pipeline-execution-triggers).
- [Microsoft Learn: Visually monitor Azure Data Factory](https://learn.microsoft.com/en-us/azure/data-factory/monitor-visually).
- [Microsoft Learn: Differences between Data Factory in Fabric and Azure Data Factory](https://learn.microsoft.com/en-us/fabric/data-factory/compare-fabric-data-factory-and-azure-data-factory).

Las referencias de Microsoft Learn se verificaron el 29 de diciembre de 2026. La interfaz del portal, los conectores, los límites y los precios pueden cambiar; consulta la documentación vigente al implementar. Las capacidades y diferencias entre ADF y Data Factory in Fabric también evolucionan; revisa la guía de comparación al evaluar una migración.
