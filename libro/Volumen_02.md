# Data Engineering — Volumen 2
## Orquestación y movimiento de datos en Azure

**Apuntes de estudio · Curso de Data Engineering en Azure · ICARO**<br>
**Edición de trabajo:** 29 de diciembre de 2026

Este volumen continúa el recorrido del Volumen 1 y abre un bloque dedicado a integrar datos en Azure. Se estudia cómo definir conexiones y actividades, coordinar procesos, automatizar ejecuciones y diagnosticar resultados. El hilo conductor es la copia de Blob Storage a Azure SQL presentada en clase; los ejemplos didácticos y los temas solo mostrados, pero no practicados, se identifican con claridad.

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
