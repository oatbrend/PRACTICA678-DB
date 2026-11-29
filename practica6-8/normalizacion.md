# Parte 1. Dependencias funcionales y normalización — Proyecto propio (ERGON)

**Equipo:** Omar Flores Olivares y Brenda Roa Venegas · Grupo 3BV1 (IIA - ESCOM)

Partimos del esquema relacional de nuestro proyecto propio (**ERGON**, comercialización y logística de aceites industriales) con los 2,702 registros cargados y validados en las Prácticas 4 y 5 (`001-dominios.sql` y `002-referencias.sql`):
* `cliente(numeroCliente, razonSocial, correoCliente, telefonoCliente, tipoCliente, RFC, regimenFiscal, estadoOrigen, idFiscalGlobal, paisReceptor)`
* `transportista(claveTransportista, nombreEmpresa, telefonoAtencion, email, esNacional, esInternacional, RFC, codigoAduanal, agenciaAduanal)`
* `producto(claveProducto, modeloProducto, costoUnitarioUSD, precioUnitarioUSD, tipoProducto, provMaquinaria, provTransformador, provTransporte)`
* `sucursal(numeroCliente, claveSucursal, nombrePlanta, telefonoEncargado, calle, numero, ciudad, estado, pais, CP)`
* `pedido(folio, numeroCliente, estatus, dia, mes, anio, activo)`
* `detalle(folio, claveParcial, claveProducto, costoProduccion, precioAplicado, cantidad)`
* `envio(numeroGuia, folio, claveTransportista, numeroCliente, claveSucursal, costoFlete, dia, mes, anio)`

---

## Ejercicio 1.1. Pautas de diseño

Para cada tabla escribimos la frase que describe qué es cada renglón (**«cada fila es…»**) y la evaluamos frente a las cuatro pautas informales: **1) semántica clara** (no mezclar conceptos distintos en la misma tabla), **2) sin anomalías** (no repetir datos que causen problemas al insertar, borrar o actualizar), **3) pocos nulos** y **4) sin tuplas espurias** (que al hacer `JOIN` no se inventen filas falsas).

1. **`cliente` (80 filas)**
   * **Descripción:** *«Cada fila es un cliente empresarial registrado en ERGON (nacional o de exportación), con sus datos de contacto y su información fiscal correspondiente.»*
   * **Revisión:** Cumple **sin anomalías** (cada cliente se guarda una sola vez) y **sin tuplas espurias** (su llave `numeroCliente` es única). **Falla pocos nulos** (y parcialmente **semántica clara**) porque en la Práctica 3 juntamos los dos subtipos (`clienteNacional` y `clienteExportacion`) en una sola tabla con el discriminador `tipoCliente`: los 60 clientes nacionales dejan `idFiscalGlobal` y `paisReceptor` en `NULL` (120 celdas vacías) y los 20 extranjeros dejan `RFC`, `regimenFiscal` y `estadoOrigen` en `NULL` (60 celdas vacías).

2. **`transportista` (30 filas)**
   * **Descripción:** *«Cada fila es una empresa transportista contratada por ERGON, con sus datos de atención, banderas de modalidad (nacional y/o internacional) y los permisos fiscales o aduanales de cada modalidad.»*
   * **Revisión:** Cumple **sin anomalías** y **sin tuplas espurias**. **Falla pocos nulos** por la misma razón que `cliente`: al juntar la jerarquía solapada en una sola tabla, los 20 transportistas que solo operan en territorio nacional tienen `codigoAduanal` y `agenciaAduanal` en `NULL`, y los 6 que son exclusivamente internacionales tienen `RFC` en `NULL`.

3. **`producto` (40 filas)**
   * **Descripción:** *«Cada fila es una presentación de aceite industrial del catálogo de ERGON, junto con su modelo comercial, su línea de producto (`tipoProducto`), su costo, su precio de lista y el proveedor especializado de su línea.»*
   * **Revisión:** Cumple **sin tuplas espurias**, pero **falla las otras tres pautas**:
     * **Falla semántica clara y sin anomalías:** Mezcla datos propios de la presentación (`claveProducto`, `costoUnitarioUSD`, `precioUnitarioUSD`) con una regla del modelo comercial (`modeloProducto -> tipoProducto`). Como hay 10 modelos con 4 presentaciones cada uno, se repite 4 veces a qué línea pertenece cada modelo. Esto provoca anomalía de *actualización* (cambiar la línea de un modelo obliga a editar 4 filas), de *inserción* (no se puede registrar un modelo nuevo y su línea si aún no tiene una presentación con clave y precio) y de *borrado* (si se borran las 4 presentaciones de `'HYVOLT II'`, se pierde de la base que ese modelo pertenece a `'HYVOLT'`).
     * **Falla pocos nulos:** Tiene 3 columnas de proveedor (`provMaquinaria`, `provTransformador`, `provTransporte`), pero cada producto solo llena la de su línea y deja las otras 2 en `NULL` (80 celdas nulas obligatorias en 40 filas).

4. **`sucursal` (100 filas)**
   * **Descripción:** *«Cada fila es una planta o almacén receptor que pertenece a un cliente de ERGON, con el teléfono de su encargado y su domicilio completo (calle, número, CP, ciudad, estado y país).»*
   * **Revisión:** Cumple **pocos nulos** (solo 15 teléfonos opcionales vacíos) y **sin tuplas espurias** (su PK compuesta `(numeroCliente, claveSucursal)` se referencia completa en `envio`). **Falla semántica clara y sin anomalías** porque guarda en cada planta la jerarquía geográfica (`ciudad -> estado -> pais`, repitiendo 51 ciudades y 31 estados en 100 filas) y repite el `pais` que depende del cliente (`numeroCliente -> pais`). Si se corrige el nombre de un estado hay que actualizar varias sucursales (*actualización*), no se puede dar de alta una ciudad sin sucursal (*inserción*) y si se borra la única sucursal de una ciudad se pierde a qué estado y país pertenece (*borrado*).

5. **`pedido` (500 filas)**
   * **Descripción:** *«Cada fila es una orden de compra levantada por un cliente en una fecha específica, con su folio único, su estatus y si el registro sigue activo.»*
   * **Revisión:** **Cumple las 4 pautas.** Solo describe el encabezado del pedido, referencia al cliente mediante `numeroCliente`, tiene cero valores `NULL` y su llave primaria `folio` evita tuplas espurias.

6. **`detalle` (1,500 filas)**
   * **Descripción:** *«Cada fila es un renglón dentro de un pedido que indica qué producto se compró, en qué cantidad y cuál fue el costo de producción y el precio unitario pactado en esa venta.»*
   * **Revisión:** **Cumple las 4 pautas.** Tiene cero valores `NULL` y cabe aclarar que `costoProduccion` y `precioAplicado` no son redundantes con `producto`, porque en `producto` está el precio de lista *actual* y en `detalle` se guarda el costo y precio *históricos* aplicados a ese pedido (con el descuento del cliente).

7. **`envio` (452 filas)**
   * **Descripción:** *«Cada fila es el despacho físico de un pedido a través de un transportista hacia una sucursal del cliente, identificado por su número de guía, con su fecha de salida y costo de flete.»*
   * **Revisión:** Cumple **semántica clara**, **pocos nulos** (cero `NULL`) y **sin tuplas espurias**. **Falla ligeramente sin anomalías** porque repite `numeroCliente` (que ya está asignado al `folio` en `pedido`) para completar la llave foránea compuesta hacia `sucursal(numeroCliente, claveSucursal)`, lo cual protegimos en la Práctica 5 con la FK compuesta `(folio, numeroCliente) -> pedido(folio, numeroCliente)`.

---

## Ejercicio 1.2. Las dependencias funcionales

### 1. Conjunto $F$ obtenido de las reglas del negocio

Cada dependencia funcional sale de las reglas de operación de ERGON y no de mirar filas al azar:
* **`cliente`**
  * $df_1$: `numeroCliente -> razonSocial, correoCliente, telefonoCliente, tipoCliente, RFC, regimenFiscal, estadoOrigen, idFiscalGlobal, paisReceptor` *(Cada número de cliente identifica a una sola empresa cliente y sus datos fiscales y de contacto).*
  * $df_2$: `correoCliente -> numeroCliente, razonSocial, telefonoCliente, tipoCliente` *(El correo de contacto principal es único por cliente; dos clientes no comparten correo).*
* **`transportista`**
  * $df_3$: `claveTransportista -> nombreEmpresa, telefonoAtencion, email, esNacional, esInternacional, RFC, codigoAduanal, agenciaAduanal` *(La clave identifica de forma única a cada empresa transportista y sus permisos).*
* **`producto`**
  * $df_4$: `claveProducto -> modeloProducto, costoUnitarioUSD, precioUnitarioUSD, tipoProducto, provMaquinaria, provTransformador, provTransporte` *(Cada código identifica una presentación única del catálogo).*
  * $df_5$: `modeloProducto -> tipoProducto` *(Cada modelo comercial pertenece exclusivamente a una de las tres líneas: `OMNIGOLD`, `HYVOLT` o `HYPRENE`).*
* **`sucursal`**
  * $df_6$: `numeroCliente, claveSucursal -> nombrePlanta, telefonoEncargado, calle, numero, ciudad, estado, pais, CP` *(La clave de sucursal se repite entre clientes distintos, pero combinada con `numeroCliente` identifica una única planta y su ubicación).*
  * $df_7$: `numeroCliente -> pais` *(Un cliente nacional solo tiene plantas en México y uno de exportación en su único país receptor registrado).*
  * $df_8$: `ciudad -> estado, pais` *(En el padrón logístico del dominio, cada ciudad registrada pertenece a un estado y país).*
  * $df_9$: `estado -> pais` *(Cada estado o provincia pertenece a un único país).*
* **`pedido`**
  * $df_{10}$: `folio -> numeroCliente, estatus, dia, mes, anio, activo` *(Cada folio identifica una orden de compra, quién la pidió, su fecha y estatus).*
* **`detalle`**
  * $df_{11}$: `folio, claveParcial -> claveProducto, costoProduccion, precioAplicado, cantidad` *(El folio del pedido junto con el número de renglón identifican la partida vendida y sus montos).*
* **`envio`**
  * $df_{12}$: `numeroGuia -> folio, claveTransportista, numeroCliente, claveSucursal, costoFlete, dia, mes, anio` *(Cada número de guía identifica un único despacho físico).*
  * $df_{13}$: `folio -> numeroGuia, claveTransportista, numeroCliente, claveSucursal, costoFlete, dia, mes, anio` *(Cada pedido tiene como máximo un envío asignado, así que el folio también determina todos los datos del envío).*

---

### 2. Cálculo del cierre de atributos para hallar las claves candidatas (paso a paso)

Identificamos en cada tabla los atributos que nunca aparecen del lado derecho (tienen que estar en toda clave candidata) y calculamos su cierre:

1. **`cliente`:** `numeroCliente` y `correoCliente` se determinan mutuamente ($df_1, df_2$).
   * $\{numeroCliente\}^+$: Paso 1 (base) $\{numeroCliente\}$ $\xrightarrow{df_1}$ Paso 2 agrega las otras 9 columnas $= \{\text{todas las columnas de cliente}\}$.
   * $\{correoCliente\}^+$: Paso 1 $\{correoCliente\}$ $\xrightarrow{df_2}$ Paso 2 $\{correoCliente, numeroCliente, razonSocial, telefonoCliente, tipoCliente\}$ $\xrightarrow{df_1}$ Paso 3 agrega $\{RFC, regimenFiscal, estadoOrigen, idFiscalGlobal, paisReceptor\}$.
   * **Claves candidatas:** `{numeroCliente}` y `{correoCliente}`.
2. **`transportista`:** `claveTransportista` nunca está a la derecha.
   * $\{claveTransportista\}^+$: Paso 1 $\{claveTransportista\}$ $\xrightarrow{df_3}$ Paso 2 agrega las otras 8 columnas.
   * **Clave candidata:** `{claveTransportista}`.
3. **`producto`:** `claveProducto` nunca está a la derecha.
   * $\{claveProducto\}^+$: Paso 1 $\{claveProducto\}$ $\xrightarrow{df_4}$ Paso 2 agrega las otras 7 columnas. *(Si probamos $\{modeloProducto\}^+ = \{modeloProducto\} \xrightarrow{df_5} \{modeloProducto, tipoProducto\}$, vemos que no cubre la tabla).*
   * **Clave candidata:** `{claveProducto}`.
4. **`sucursal`:** `numeroCliente` y `claveSucursal` nunca aparecen a la derecha.
   * Por separado: $\{numeroCliente\}^+ = \{numeroCliente, pais\}$ (por $df_7$) y $\{claveSucursal\}^+ = \{claveSucursal\}$. Ninguno alcanza toda la tabla por sí solo.
   * Juntos $\{numeroCliente, claveSucursal\}^+$: Paso 1 $\{numeroCliente, claveSucursal\}$ $\xrightarrow{df_7}$ Paso 2 $\{numeroCliente, claveSucursal, pais\}$ $\xrightarrow{df_6}$ Paso 3 agrega las demás columnas de `sucursal`.
   * **Clave candidata:** `{numeroCliente, claveSucursal}`.
5. **`pedido`:** `folio` nunca está a la derecha.
   * $\{folio\}^+$: Paso 1 $\{folio\}$ $\xrightarrow{df_{10}}$ Paso 2 $\{folio, numeroCliente, estatus, dia, mes, anio, activo\}$.
   * **Clave candidata:** `{folio}`.
6. **`detalle`:** `folio` y `claveParcial` nunca están a la derecha.
   * Por separado: $\{folio\}^+ = \{folio\}$ y $\{claveParcial\}^+ = \{claveParcial\}$.
   * Juntos $\{folio, claveParcial\}^+$: Paso 1 $\{folio, claveParcial\}$ $\xrightarrow{df_{11}}$ Paso 2 $\{folio, claveParcial, claveProducto, costoProduccion, precioAplicado, cantidad\}$.
   * **Clave candidata:** `{folio, claveParcial}`.
7. **`envio`:** `numeroGuia` y `folio` se determinan entre sí ($df_{12}, df_{13}$).
   * $\{numeroGuia\}^+$: Paso 1 $\{numeroGuia\}$ $\xrightarrow{df_{12}}$ Paso 2 obtiene las 9 columnas de `envio`.
   * $\{folio\}^+$: Paso 1 $\{folio\}$ $\xrightarrow{df_{13}}$ Paso 2 obtiene también las 9 columnas de `envio`.
   * **Claves candidatas:** `{numeroGuia}` y `{folio}`.

---

### 3. Reducción de $F$ a un conjunto mínimo (los 3 pasos)

* **Paso 1 (Lados derechos simples):** Descomponemos cada flecha $X \to A, B, \dots$ en flechas con un solo atributo a la derecha (por ejemplo, $df_8$ se separa en `ciudad -> estado` y `ciudad -> pais`, y $df_6$ se separa en 8 flechas individuales desde `numeroCliente, claveSucursal`).
* **Paso 2 (Sin atributos sobrantes a la izquierda):** Revisamos las dependencias con lado izquierdo compuesto (`sucursal` y `detalle`):
  * En `sucursal`, para la dependencia `numeroCliente, claveSucursal -> pais`, probamos si sobra `claveSucursal` calculando $\{numeroCliente\}^+$: usando $df_7$ (`numeroCliente -> pais`), $\{numeroCliente\}^+ = \{numeroCliente, pais\}$. Como `pais` ya está en $\{numeroCliente\}^+$, **`claveSucursal` es un atributo sobrante a la izquierda** y la dependencia queda como `numeroCliente -> pais`. En las otras 7 dependencias de `sucursal` y en las 4 de `detalle`, ni $\{numeroCliente\}^+$, ni $\{claveSucursal\}^+$, ni $\{folio\}^+$, ni $\{claveParcial\}^+$ contienen a los atributos de la derecha, por lo que ahí no sobra nada.
* **Paso 3 (Sin dependencias redundantes):** Probamos quitar cada dependencia candidata $f$ y calculamos el cierre en $F - \{f\}$:
  * **En `cliente`:** quitamos `correoCliente -> razonSocial`, `correoCliente -> telefonoCliente` y `correoCliente -> tipoCliente`. Sin ellas, $\{correoCliente\}^+ = \{correoCliente\} \xrightarrow{\text{correoCliente}\to\text{numeroCliente}} \{correoCliente, numeroCliente\} \xrightarrow{df_1} \{..., razonSocial, telefonoCliente, tipoCliente\}$. Como se siguen alcanzando por medio de `numeroCliente`, **las tres son redundantes y se eliminan**.
  * **En `producto`:** quitamos `claveProducto -> tipoProducto`. Sin ella, $\{claveProducto\}^+ = \{claveProducto\} \xrightarrow{\text{claveProducto}\to\text{modeloProducto}} \{claveProducto, modeloProducto\} \xrightarrow{df_5} \{claveProducto, modeloProducto, tipoProducto\}$. Como `tipoProducto` sigue en el cierre, **es redundante y se elimina**.
  * **En `sucursal`:** quitamos `ciudad -> pais` y calculamos $\{ciudad\}^+ = \{ciudad\} \xrightarrow{\text{ciudad}\to\text{estado}} \{ciudad, estado\} \xrightarrow{df_9} \{ciudad, estado, pais\}$ (**redundante, se elimina**). Quitamos también `numeroCliente, claveSucursal -> estado` y calculamos $\{numeroCliente, claveSucursal\}^+ = \{numeroCliente, claveSucursal\} \xrightarrow{\to\text{ciudad}} \{..., ciudad\} \xrightarrow{\text{ciudad}\to\text{estado}} \{..., ciudad, estado\}$ (**redundante, se elimina**).
  * **En `envio`:** quitamos las 7 flechas directas de `folio` hacia `claveTransportista...anio` y dejamos solo `folio -> numeroGuia`. Sin ellas, $\{folio\}^+ = \{folio\} \xrightarrow{\text{folio}\to\text{numeroGuia}} \{folio, numeroGuia\} \xrightarrow{df_{12}} \{\text{todas las columnas de envio}\}$. Por tanto, **esas 7 flechas son redundantes y se eliminan**.

**Conjunto mínimo final ($F_{\min}$):**
* `cliente`: `numeroCliente -> razonSocial`, `numeroCliente -> correoCliente`, `numeroCliente -> telefonoCliente`, `numeroCliente -> tipoCliente`, `numeroCliente -> RFC`, `numeroCliente -> regimenFiscal`, `numeroCliente -> estadoOrigen`, `numeroCliente -> idFiscalGlobal`, `numeroCliente -> paisReceptor`; `correoCliente -> numeroCliente`.
* `transportista`: `claveTransportista -> nombreEmpresa`, `telefonoAtencion`, `email`, `esNacional`, `esInternacional`, `RFC`, `codigoAduanal`, `agenciaAduanal` (una flecha por atributo).
* `producto`: `claveProducto -> modeloProducto`, `costoUnitarioUSD`, `precioUnitarioUSD`, `provMaquinaria`, `provTransformador`, `provTransporte` (una por atributo); `modeloProducto -> tipoProducto`.
* `sucursal`: `numeroCliente, claveSucursal -> nombrePlanta`, `telefonoEncargado`, `calle`, `numero`, `ciudad`, `CP` (una por atributo); `numeroCliente -> pais`; `ciudad -> estado`; `estado -> pais`.
* `pedido`: `folio -> numeroCliente`, `estatus`, `dia`, `mes`, `anio`, `activo` (una por atributo).
* `detalle`: `folio, claveParcial -> claveProducto`, `costoProduccion`, `precioAplicado`, `cantidad` (una por atributo).
* `envio`: `numeroGuia -> folio`, `claveTransportista`, `numeroCliente`, `claveSucursal`, `costoFlete`, `dia`, `mes`, `anio` (una por atributo); `folio -> numeroGuia`.

---

### 4. Intercambio con otro equipo y demostración de equivalencia ($F \equiv G$)

Intercambiamos las reglas de nuestro dominio con otro equipo del grupo, quienes propusieron su conjunto **$G$**. En `transportista`, `pedido` y `detalle` escribimos exactamente las mismas dependencias; las diferencias estuvieron en:
* **`cliente` en $G$:** pusieron `numeroCliente -> correoCliente` ($g_1$) y colgaron los demás atributos desde `correoCliente` ($g_2$).
* **`producto` en $G$:** dejaron `claveProducto -> ...` incluyendo `tipoProducto` ($g_3$), más `modeloProducto -> tipoProducto` ($g_4$).
* **`sucursal` en $G$:** dejaron `(numeroCliente, claveSucursal) -> ...` incluyendo `estado` y `pais` ($g_5$), más `numeroCliente -> pais` ($g_6$), `ciudad -> estado, pais` ($g_7$) y `estado -> pais` ($g_8$).
* **`envio` en $G$:** pusieron `numeroGuia -> folio` ($g_9$) y colgaron los demás atributos de `envio` desde `folio` ($g_{10}$).

**Demostración con cierres de que $F$ y $G$ son equivalentes:**
1. **$F$ cubre a $G$ ($F \models G$):**
   * En `cliente`, $[\{correoCliente\}]_F^+ = \{correoCliente\} \to \{correoCliente, numeroCliente\} \to \{\text{todos los atributos de cliente}\}$ (cubre $g_1$ y $g_2$).
   * En `producto`, $[\{claveProducto\}]_F^+ = \{claveProducto, modeloProducto, ...\} \to \{..., tipoProducto\}$ (cubre $g_3$ y $g_4$).
   * En `sucursal`, $[\{numeroCliente, claveSucursal\}]_F^+$ llega a `ciudad`, de ahí a `estado` y `pais`, y $[\{ciudad\}]_F^+ = \{ciudad, estado, pais\}$ (cubre $g_5, g_6, g_7, g_8$).
   * En `envio`, $[\{folio\}]_F^+ = \{folio\} \to \{folio, numeroGuia\} \to \{\text{todos los atributos de envio}\}$ (cubre $g_9$ y $g_{10}$).
2. **$G$ cubre a $F$ ($G \models F$):**
   * En `cliente`, $[\{numeroCliente\}]_G^+ = \{numeroCliente\} \xrightarrow{g_1} \{numeroCliente, correoCliente\} \xrightarrow{g_2} \{\text{todos los atributos de cliente}\}$, cubriendo todas las flechas de `numeroCliente` en $F$.
   * En `envio`, $[\{numeroGuia\}]_G^+ = \{numeroGuia\} \xrightarrow{g_9} \{numeroGuia, folio\} \xrightarrow{g_{10}} \{\text{todos los atributos de envio}\}$, cubriendo todas las flechas de `numeroGuia` en $F$.
   * En `producto` y `sucursal`, cada flecha de nuestro $F_{\min}$ ya está incluida directamente dentro de $g_3 \dots g_8$.

Como $F$ implica a $G$ y $G$ implica a $F$, queda demostrado que **ambos conjuntos son equivalentes ($F \equiv G$)**.

---

## Ejercicio 1.3. Las formas normales

### 1. Diagnóstico de la forma normal actual de cada tabla

Todas nuestras tablas cumplen **1FN** porque todos sus atributos son atómicos (sin listas ni valores repetidos en una celda).

| Tabla | Claves candidatas | Forma normal actual | Justificación |
| :--- | :--- | :---: | :--- |
| **`cliente`** | `{numeroCliente}`, `{correoCliente}` | **BCNF** | Claves de 1 solo atributo (cumple 2FN). Los únicos determinantes en $F_{\text{cliente}}$ son esas dos claves candidatas (superclaves). |
| **`transportista`** | `{claveTransportista}` | **BCNF** | Clave simple y único determinante de toda la tabla. |
| **`pedido`** | `{folio}` | **BCNF** | Clave simple y único determinante de la tabla. |
| **`detalle`** | `{folio, claveParcial}` | **BCNF** | Ningún atributo depende solo de `folio`, ni solo de `claveParcial`, ni de `claveProducto` (el costo y precio son históricos por partida). El único determinante es la clave compuesta completa. |
| **`envio`** | `{numeroGuia}`, `{folio}` | **BCNF** | Sus dos determinantes (`numeroGuia` y `folio`) son claves candidatas de `envio`. |
| **`producto`** | `{claveProducto}` | **2FN** | Cumple 2FN porque su clave es de 1 columna, pero **falla 3FN** por la dependencia transitiva `claveProducto -> modeloProducto -> tipoProducto` (`modeloProducto` no es superclave y `tipoProducto` no es primo). |
| **`sucursal`** | `{numeroCliente, claveSucursal}` | **1FN** | **Falla 2FN** por la dependencia parcial `numeroCliente -> pais` (depende solo de una parte de la PK compuesta) y **falla 3FN** por las dependencias transitivas `ciudad -> estado` y `estado -> pais`. |

---

### 2. Normalización a 3FN y comprobación de BCNF

#### A) Tabla `producto` (de 2FN a 3FN / BCNF)
* **Paso único (eliminamos `modeloProducto -> tipoProducto`):**
  * Creamos **`modelo_producto(modeloProducto [PK], tipoProducto)`**.
  * Quitamos `tipoProducto` de `producto` y dejamos `modeloProducto` como FK: **`producto(claveProducto [PK], modeloProducto [FK], costoUnitarioUSD, precioUnitarioUSD, provMaquinaria, provTransformador, provTransporte)`**.
* **Revisión de BCNF:** En `modelo_producto` el único determinante es `modeloProducto` (PK) y en `producto` es `claveProducto` (PK). Ambas quedan en **3FN y BCNF**.

#### B) Tabla `sucursal` (de 1FN a 2FN y luego a 3FN / BCNF)
* **Paso 1 (eliminamos `estado -> pais` y la parcial `numeroCliente -> pais`):**
  * Creamos **`estado_ubicacion(estado [PK], pais)`** y quitamos `pais` de `sucursal`. Al salir `pais` de `sucursal`, desaparece la dependencia parcial sobre `numeroCliente` y la tabla sube a **2FN**.
* **Paso 2 (eliminamos la transitiva `ciudad -> estado`):**
  * Creamos **`ciudad_ubicacion(ciudad [PK], estado [FK])`** y quitamos `estado` de `sucursal`, quedando **`sucursal(numeroCliente [PK, FK], claveSucursal [PK], nombrePlanta, telefonoEncargado, calle, numero, ciudad [FK], CP)`**.
* **Revisión de BCNF:** En las tres tablas (`estado_ubicacion`, `ciudad_ubicacion` y `sucursal`), el único determinante de cada tabla es su propia clave primaria, por lo que las tres quedan en **3FN y BCNF**.

> **¿Cuándo nos quedaríamos en 3FN y qué dependencia se perdería?** Nuestras tablas llegaron a BCNF sin perder dependencias. Si en una dirección postal se cumpliera que `(ciudad, calle) -> CP` y `CP -> ciudad`, las claves candidatas serían `{ciudad, calle}` y `{CP, calle}` (`ciudad` sería atributo primo). La tabla estaría en **3FN** pero no en **BCNF** (porque `CP` no es superclave). Si la descompusiéramos a BCNF en `(CP, ciudad)` y `(CP, calle)`, **se perdería la dependencia `(ciudad, calle) -> CP`** al quedar `ciudad` y `calle` en tablas distintas.

---

### 3. Comprobación de reunión sin pérdida y preservación de dependencias

Aplicamos la **prueba de los atributos comunes** ($R_1 \cap R_2$ debe ser superclave de $R_1$ o de $R_2$):
1. **En `producto` ($R_1 = \text{modelo\_producto}$, $R_2 = \text{producto}$):**
   * Atributo común: $R_1 \cap R_2 = \{modeloProducto\}$.
   * Su cierre es $\{modeloProducto\}^+ = \{modeloProducto, tipoProducto\} = R_1$ (es superclave de $R_1$) $\implies$ **tiene reunión sin pérdida**.
   * **Preserva dependencias:** `modeloProducto -> tipoProducto` se valida en $R_1$ y `claveProducto -> ...` en $R_2$, cubriendo todo $F_{\min}$ de `producto`.
2. **En `sucursal` ($S_1 = \text{estado\_ubicacion}$, $S_2 = \text{ciudad\_ubicacion}$, $S_3 = \text{sucursal}$):**
   * Paso 1: $S_1 \cap S_{\text{temp}} = \{estado\}$, y $\{estado\}^+ = \{estado, pais\} = S_1$ (superclave de $S_1$) $\implies$ **reunión sin pérdida**.
   * Paso 2: $S_2 \cap S_3 = \{ciudad\}$, y $\{ciudad\}^+ = \{ciudad, estado\} = S_2$ (superclave de $S_2$) $\implies$ **reunión sin pérdida**.
   * **Preserva dependencias:** `estado -> pais` queda en $S_1$, `ciudad -> estado` en $S_2$, y `(numeroCliente, claveSucursal) -> ...` en $S_3$ (mientras que el país del cliente ya vive en `cliente` y se recupera para cada planta por transitividad $ciudad \to estado \to pais$).

---

### 4. Implementación como migración SQL sobre la base poblada

Archivo: [`migraciones/003-normalizacion.sql`](./migraciones/003-normalizacion.sql). Mueve los renglones existentes de la base ya poblada a las tablas nuevas con `INSERT INTO ... SELECT DISTINCT ...`:

```sql
BEGIN;

CREATE TABLE modelo_producto (
  modeloproducto VARCHAR(30) NOT NULL,
  tipoproducto   VARCHAR(10) NOT NULL,
  CONSTRAINT pk_modelo_producto PRIMARY KEY (modeloproducto),
  CONSTRAINT ck_modelo_tipo_producto CHECK (tipoproducto IN ('OMNIGOLD', 'HYVOLT', 'HYPRENE'))
);

INSERT INTO modelo_producto (modeloproducto, tipoproducto)
SELECT DISTINCT modeloproducto, tipoproducto FROM producto ORDER BY modeloproducto;

ALTER TABLE producto
  ADD CONSTRAINT fk_producto_modelo FOREIGN KEY (modeloproducto)
  REFERENCES modelo_producto (modeloproducto) ON DELETE RESTRICT ON UPDATE CASCADE;

ALTER TABLE producto DROP CONSTRAINT ck_producto_modelo_tipo;
ALTER TABLE producto DROP CONSTRAINT ck_producto_modelo;
ALTER TABLE producto DROP CONSTRAINT ck_subtipo_producto;
ALTER TABLE producto DROP CONSTRAINT ck_tipo_producto;
ALTER TABLE producto DROP COLUMN tipoproducto;

CREATE TABLE estado_ubicacion (
  estado VARCHAR(60) NOT NULL,
  pais   VARCHAR(60) NOT NULL,
  CONSTRAINT pk_estado_ubicacion PRIMARY KEY (estado)
);

INSERT INTO estado_ubicacion (estado, pais)
SELECT DISTINCT estado, pais FROM sucursal WHERE estado IS NOT NULL AND pais IS NOT NULL ORDER BY estado;

CREATE TABLE ciudad_ubicacion (
  ciudad VARCHAR(60) NOT NULL,
  estado VARCHAR(60) NOT NULL,
  CONSTRAINT pk_ciudad_ubicacion PRIMARY KEY (ciudad),
  CONSTRAINT fk_ciudad_estado FOREIGN KEY (estado)
    REFERENCES estado_ubicacion (estado) ON DELETE RESTRICT ON UPDATE CASCADE
);

INSERT INTO ciudad_ubicacion (ciudad, estado)
SELECT DISTINCT ciudad, estado FROM sucursal WHERE ciudad IS NOT NULL AND estado IS NOT NULL ORDER BY ciudad;

ALTER TABLE sucursal ALTER COLUMN ciudad SET NOT NULL;
ALTER TABLE sucursal
  ADD CONSTRAINT fk_sucursal_ciudad FOREIGN KEY (ciudad)
  REFERENCES ciudad_ubicacion (ciudad) ON DELETE RESTRICT ON UPDATE CASCADE;

ALTER TABLE sucursal DROP COLUMN estado;
ALTER TABLE sucursal DROP COLUMN pais;

COMMIT;
```
*(En el archivo [`003-normalizacion.sql`](./migraciones/003-normalizacion.sql) también se conservan los `CHECK` de catálogo y proveedores por modelo).* Al aplicarse sobre la base poblada quedan **10 filas** en `modelo_producto`, **40** en `producto`, **31** en `estado_ubicacion`, **51** en `ciudad_ubicacion` y **100** en `sucursal`.
