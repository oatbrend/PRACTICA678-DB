# Guía de Estudio del Equipo: Prácticas 6, 7 y 8 (Explicada desde Cero)

Esta guía resume de forma clara y sin tecnicismos rebuscados todos los temas de la práctica para que cualquiera de los dos pueda explicarla y modificar consultas en clase.

---

## 1. Las 4 Pautas Informales de Diseño (Ejercicio 1.1)

Antes de usar fórmulas, revisamos si una tabla está bien diseñada haciéndonos 4 preguntas sencillas (empezando por describir **«cada fila es…»**):
1. **Semántica clara (no revolver temas):** Cada tabla debe guardar datos de **una sola entidad o relación**. Si en la tabla `producto` guardas datos de la presentación (`costoUnitarioUSD`) y además guardas a qué línea pertenece cada modelo (`modeloProducto -> tipoProducto`), estás mezclando dos hechos distintos.
2. **Sin anomalías (evitar datos repetidos):** Cuando un dato se repite en muchas filas, aparecen tres problemas prácticos:
   * *Anomalía de actualización:* Si quieres corregir el estado al que pertenece una ciudad en `sucursal`, tienes que buscar y editar todas las sucursales de esa ciudad; si se te olvida una, la base se contradice.
   * *Anomalía de inserción:* No puedes registrar en el sistema un nuevo modelo comercial y su línea si todavía no tienes un producto concreto con clave y precio donde guardarlo.
   * *Anomalía de borrado:* Si borras las 4 presentaciones del modelo `'HYVOLT II'`, borras sin querer el dato de que `'HYVOLT II'` pertenece a la línea `'HYVOLT'`.
3. **Pocos valores `NULL`:** Evitar diseños donde muchas celdas queden vacías por obligación. En nuestra base pasa en `cliente`, `transportista` y `producto` porque en la Práctica 3 metimos los subtipos (nacional/exportación, o los 3 tipos de aceite) en una sola tabla, dejando en `NULL` las columnas de los subtipos que no aplican en cada fila.
4. **Sin tuplas espurias (filas falsas):** Si partes una tabla en dos, al volver a juntarlas con `JOIN` deben salir exactamente las filas originales. Para que no salgan filas falsas, la columna por la que haces el `JOIN` **tiene que ser llave primaria (o única)** en al menos una de las dos tablas.

---

## 2. Dependencias Funcionales ($X \to Y$), Cierres ($X^+$) y Claves (Ejercicio 1.2)

* **¿Qué es una dependencia funcional ($X \to Y$)?**
  Significa: *«Si conozco el valor de $X$, automáticamente sé qué valor tiene $Y$»* (para un mismo valor de $X$ solo puede existir un valor de $Y$).
  * *Regla de oro:* Las dependencias se sacan de las **reglas del negocio** (lo que siempre se cumple en la empresa), nunca de ver 5 filas de ejemplo.
* **¿Qué es el cierre de atributos ($X^+$)?**
  Es la lista de todas las columnas que puedes descubrir si empiezas conociendo $X$ y aplicas las flechas de $F$ como fichas de dominó.
  * *Ejemplo en `producto`:* Si empiezas con $\{claveProducto\}$, por `claveProducto -> modeloProducto` agregas `modeloProducto`, y como ya tienes `modeloProducto`, por `modeloProducto -> tipoProducto` agregas `tipoProducto`.
* **Superclave, Clave Candidata y Atributo Primo:**
  * **Superclave:** Cualquier grupo de columnas cuyo cierre ($X^+$) contiene **todas las columnas de la tabla**.
  * **Clave candidata:** Una superclave **mínima** (a la que no le sobra ninguna columna; si le quitas una, su cierre ya no alcanza toda la tabla).
  * **Atributo primo:** Cualquier columna que forme parte de alguna clave candidata. **Atributo no primo:** Columna que no pertenece a ninguna clave candidata.
  * *Truco para encontrar rápido las claves candidatas:* Mira qué columnas **nunca aparecen a la derecha** de ninguna flecha. Como nadie las determina, esas columnas tienen que estar a fuerza en toda clave candidata. Calcula su cierre primero.

---

## 3. Conjunto Mínimo y Equivalencia (Ejercicios 1.2.3 y 1.2.4)

Reducir $F$ a un **conjunto mínimo** es limpiar las flechas repetidas en **3 pasos en orden**:
1. **Paso 1 (Lados derechos simples):** Separar toda flecha que tenga varias columnas a la derecha ($X \to A, B$) en flechas de una sola columna a la derecha ($X \to A$ y $X \to B$).
2. **Paso 2 (Quitar columnas sobrantes a la izquierda):** Solo en flechas con 2 o más columnas a la izquierda ($A, B \to C$). Para saber si $B$ sobra, calculas $\{A\}^+$. Si en $\{A\}^+$ ya sale $C$ (o sale $B$), entonces $B$ está de más y dejas solo $A \to C$. *(En `sucursal`, en `numeroCliente, claveSucursal -> pais` sobra `claveSucursal` porque `{numeroCliente}+` ya incluye `pais`).*
3. **Paso 3 (Quitar flechas redundantes):** Para saber si una flecha completa $X \to Y$ sale sobrando, la tapas temporalmente y calculas $X^+$ con las demás flechas. Si aun sin usarla llegas a $Y$, es redundante y la borras. *(En `producto`, `claveProducto -> tipoProducto` se borra porque pasas por `modeloProducto`).*

* **¿Cómo demostrar que nuestro conjunto $F$ y el $G$ de otro equipo son equivalentes ($F \equiv G$)?**
  Demuestras con cierres que con las flechas de $F$ puedes obtener todas las de $G$ ($F$ cubre a $G$), y que con las flechas de $G$ puedes obtener todas las de $F$ ($G$ cubre a $F$).

---

## 4. Formas Normales: 1FN, 2FN, 3FN y BCNF (Ejercicios 1.3 y 1.4)

Son niveles de limpieza acumulativos ($1\text{FN} \implies 2\text{FN} \implies 3\text{FN} \implies \text{BCNF}$):
1. **1FN (Valores atómicos):** Cada celda guarda un solo valor indivisible (sin listas).
2. **2FN (Sin dependencias parciales):** Ningún atributo no primo puede depender de **solo una parte** de una clave candidata compuesta.
   * *Atajo:* Si la clave candidata de la tabla es de **1 sola columna**, ¡no se puede partir a la mitad!, así que **automáticamente está en 2FN**.
   * *Dónde falla en nuestra base:* En `sucursal`, cuya clave es `(numeroCliente, claveSucursal)`, pero `numeroCliente -> pais` depende solo de la primera mitad.
3. **3FN (Sin dependencias transitivas):** Ningún atributo no primo puede depender de otra columna que no sea clave (no se valen puentes $\text{Clave} \to Y \to Z$).
   * *Dónde falla en nuestra base:* En `producto` (`claveProducto -> modeloProducto -> tipoProducto`) y en `sucursal` (`(numeroCliente, claveSucursal) -> ciudad -> estado -> pais`).
   * *Cómo se pasa a 3FN:* Sacas la flecha puente $Y \to Z$ a una **tabla nueva** con $Y$ como clave primaria, y en la tabla original borras $Z$ y dejas $Y$ como llave foránea.
4. **BCNF (Boyce-Codd):** En absolutamente toda dependencia $X \to A$, el lado izquierdo $X$ tiene que ser superclave.
5. **Las dos pruebas al partir una tabla $R$ en $R_1$ y $R_2$:**
   * **Reunión sin pérdida (prueba de atributos comunes):** Tomas la columna que quedó en ambas tablas ($R_1 \cap R_2$) y sacas su cierre. Si ese atributo común es la clave primaria (superclave) de $R_1$ o de $R_2$, la unión no pierde ni inventa filas.
   * **Preservación de dependencias:** Que todas las flechas originales se puedan seguir revisando dentro de $R_1$ o dentro de $R_2$ sin hacer `JOIN`.

---

## 5. Álgebra Relacional y RelaX (Parte 2)

| Operador | Símbolo | Cómo se escribe en RelaX | Equivalente en SQL | Qué hace |
| :--- | :---: | :--- | :--- | :--- |
| **Selección** | $\sigma_{\text{cond}}(R)$ | `sigma cond (R)` | `WHERE cond` | Filtra **filas** que cumplen la condición. |
| **Proyección** | $\pi_{\text{cols}}(R)$ | `pi col1, col2 (R)` | `SELECT DISTINCT col1, col2` | Escoge **columnas** y elimina filas repetidas. |
| **Renombramiento** | $\rho_{S}(R)$ | `rho s (R)` | `FROM R AS s` | Le pone un alias a la tabla o columnas. |
| **Unión** | $R \cup S$ | `R union S` | `UNION` | Junta filas de $R$ y $S$ (pide mismas columnas y tipos: *compatibilidad de unión*). |
| **Intersección** | $R \cap S$ | `R intersect S` | `INTERSECT` | Filas que aparecen al mismo tiempo en $R$ y en $S$. |
| **Diferencia** | $R - S$ | `R - S` | `EXCEPT` | Filas que están en $R$ pero **no** están en $S$. |
| **Prod. cartesiano** | $R \times S$ | `R cross join S` | `CROSS JOIN` | Cruza todas las filas de $R$ contra todas las de $S$. Casi nunca se usa solo porque inventa combinaciones sin relación. |
| **Reunión natural** | $R \bowtie S$ | `R natural join S` | `NATURAL JOIN` | Une automáticamente por las columnas que se llaman igual. |
| **Reunión theta** | $R \bowtie_\theta S$ | `R join cond S` | `JOIN S ON cond` | Une usando una condición explícita ($=, <, >$). |
| **Reunión ext. izq.** | $R \text{ ⟕ } S$ | `R left outer join S` | `LEFT JOIN S ON ...` | Conserva todas las filas de la izquierda aunque no tengan pareja a la derecha (rellena con `NULL`). |
| **Agrupación** | $\gamma_{G; \text{agg}}(R)$ | `gamma G; count(c)->n (R)` | `GROUP BY G` | Agrupa por $G$ y calcula `count`, `sum`, `avg`, `min`, `max`. |
| **División** | $R(A,B) \div S(B)$ | `R / S` | `GROUP BY A HAVING COUNT(DISTINCT B) = ...` | Responde preguntas con **«todos»**: deja los valores de $A$ que están relacionados en $R$ con **todos** los valores de $B$ que hay en $S$. |
