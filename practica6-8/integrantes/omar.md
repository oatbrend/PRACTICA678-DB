# Trabajo Individual — Omar Flores Olivares

**Integrante:** Omar Flores Olivares  
**Grupo:** 3BV1 — Ingeniería en Inteligencia Artificial (ESCOM - IPN)

---

## 1. Tres consultas propias en álgebra relacional y SQL

Estas tres consultas son propias (no repiten las del equipo) e incluyen una con **división ($\div$)** y una con **reunión externa izquierda (⟕)**. Todas fueron ejecutadas en **RelaX** con `grupo.txt` y comprobadas en **PostgreSQL 17**.

---

### Consulta Individual 1 — División ($\div$)

1. **Pregunta del dominio:** ¿Qué clientes (`numerocliente`) han comprado **todas** las presentaciones del modelo `'HYPRENE BO150'` (`HPB-01`, `HPB-02`, `HPB-03` y `HPB-04`)?
2. **Expresión en álgebra relacional:**
   $$\text{ComprasCliente} \leftarrow \pi_{\text{numerocliente, claveproducto}}\big(\text{pedido} \bowtie \text{detalle}\big)$$
   $$\text{ProductosBO150} \leftarrow \pi_{\text{claveproducto}}\big(\sigma_{\text{modeloproducto} = \text{'HYPRENE BO150'}}(\text{producto})\big)$$
   $$\text{Resultado} \leftarrow \text{ComprasCliente} \div \text{ProductosBO150}$$
   ```text
   ComprasCliente = pi numerocliente, claveproducto (pedido natural join detalle)
   ProductosBO150 = pi claveproducto (sigma modeloproducto = 'HYPRENE BO150' (producto))
   ComprasCliente / ProductosBO150
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 1 de Omar en RelaX](../evidencias/relax-omar-1.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT p.numerocliente
   FROM pedido AS p
   JOIN detalle AS d ON p.folio = d.folio
   WHERE d.claveproducto IN (
     SELECT claveproducto FROM producto WHERE modeloproducto = 'HYPRENE BO150'
   )
   GROUP BY p.numerocliente
   HAVING COUNT(DISTINCT d.claveproducto) = (
     SELECT COUNT(*) FROM producto WHERE modeloproducto = 'HYPRENE BO150'
   )
   ORDER BY p.numerocliente;
   ```
   | numerocliente |
   | ---: |
   | 1037 |
   *Comprobación:* Devuelve exactamente **1 fila** (`numerocliente = 1037`) tanto en RelaX como en PostgreSQL (compró `HPB-03` y `HPB-04` en el pedido `100136`, y `HPB-01` y `HPB-02` en el pedido `100281`).

---

### Consulta Individual 2 — Reunión externa izquierda (⟕)

1. **Pregunta del dominio:** Para los transportistas `'TR001'`, `'TR002'`, `'TR012'` y `'TR030'`, ¿qué envíos de los primeros cuatro pedidos (`folio <= 100004`) han realizado, conservando con `NULL` a los transportistas sin envíos en ese bloque?
2. **Expresión en álgebra relacional:**
   $$T_{\text{sel}} \leftarrow \pi_{\text{clavetransportista, nombreempresa}}\big(\sigma_{\text{clavetransportista} \in \{\text{'TR001'}, \text{'TR002'}, \text{'TR012'}, \text{'TR030'}\}}(\text{transportista})\big)$$
   $$E_{\text{cuatro}} \leftarrow \pi_{\text{clavetransportista, numeroguia, folio, costoflete}}\big(\sigma_{\text{folio} \le 100004}(\text{envio})\big)$$
   $$\text{Resultado} \leftarrow T_{\text{sel}} \text{ ⟕ } E_{\text{cuatro}}$$
   ```text
   T_sel    = pi clavetransportista, nombreempresa (sigma clavetransportista = 'TR001' or clavetransportista = 'TR002' or clavetransportista = 'TR012' or clavetransportista = 'TR030' (transportista))
   E_cuatro = pi clavetransportista, numeroguia, folio, costoflete (sigma folio <= 100004 (envio))
   T_sel left outer join E_cuatro
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 2 de Omar en RelaX](../evidencias/relax-omar-2.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT t.clavetransportista, t.nombreempresa, e.numeroguia, e.folio, e.costoflete
   FROM (
     SELECT clavetransportista, nombreempresa FROM transportista
     WHERE clavetransportista IN ('TR001', 'TR002', 'TR012', 'TR030')
   ) AS t
   LEFT JOIN (
     SELECT clavetransportista, numeroguia, folio, costoflete FROM envio WHERE folio <= 100004
   ) AS e ON t.clavetransportista = e.clavetransportista
   ORDER BY t.clavetransportista;
   ```
   | clavetransportista | nombreempresa | numeroguia | folio | costoflete |
   | :--- | :--- | :--- | ---: | ---: |
   | `TR001` | `Logística Unidos S.A. de C.V.` | `NULL` | `NULL` | `NULL` |
   | `TR002` | `Express Peninsular S.A. de C.V.` | `NULL` | `NULL` | `NULL` |
   | `TR012` | `Transportes del Pacífico S.A. de C.V.` | `GU309405377382` | 100002 | 178.59 |
   | `TR030` | `Distribución Peninsular S.A. de C.V.` | `GU937557166733` | 100001 | 3982.88 |
   *Comprobación:* Devuelve las mismas **4 filas** en PostgreSQL y en RelaX, conservando a `TR001` y `TR002` con `NULL`.

---

### Consulta Individual 3 — Reunión natural ($\bowtie$) y Agrupación ($\gamma$)

1. **Pregunta del dominio:** Entre los modelos `'HYVOLT II'` y `'HYPRENE BO150'`, ¿cuántas presentaciones corresponden a cada línea comercial (`tipoproducto`) y cuál es la suma y el promedio de sus precios unitarios de lista?
2. **Expresión en álgebra relacional:**
   $$P_{\text{sel}} \leftarrow \sigma_{\text{modeloproducto} = \text{'HYVOLT II'} \lor \text{modeloproducto} = \text{'HYPRENE BO150'}}(\text{producto})$$
   $$P_{\text{linea}} \leftarrow P_{\text{sel}} \bowtie \text{modelo\_producto}$$
   $$\text{Resultado} \leftarrow \gamma_{\text{tipoproducto};\; \text{count}(\text{claveproducto}) \to \text{total\_productos},\; \text{sum}(\text{preciounitariousd}) \to \text{suma\_precios},\; \text{avg}(\text{preciounitariousd}) \to \text{promedio\_precio}}(P_{\text{linea}})$$
   ```text
   P_sel   = sigma modeloproducto = 'HYVOLT II' or modeloproducto = 'HYPRENE BO150' (producto)
   P_linea = P_sel natural join modelo_producto
   gamma tipoproducto; count(claveproducto)->total_productos, sum(preciounitariousd)->suma_precios, avg(preciounitariousd)->promedio_precio (P_linea)
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 3 de Omar en RelaX](../evidencias/relax-omar-3.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT m.tipoproducto, COUNT(p.claveproducto) AS total_productos,
          ROUND(SUM(p.preciounitariousd), 2) AS suma_precios, ROUND(AVG(p.preciounitariousd), 2) AS promedio_precio
   FROM producto AS p NATURAL JOIN modelo_producto AS m
   WHERE p.modeloproducto IN ('HYVOLT II', 'HYPRENE BO150')
   GROUP BY m.tipoproducto ORDER BY m.tipoproducto;
   ```
   | tipoproducto | total_productos | suma_precios | promedio_precio |
   | :--- | ---: | ---: | ---: |
   | `HYPRENE` | 4 | 815.87 | 203.97 |
   | `HYVOLT` | 4 | 13413.82 | 3353.45 |
   *Comprobación:* Devuelve las mismas **2 filas** en PostgreSQL y en RelaX.

---

## 2. Explicación con mis palabras de una descomposición de la Parte 1 (`producto`)

En nuestro esquema inicial de las Prácticas 4 y 5, la tabla `producto` tenía como llave primaria únicamente a `claveProducto` (una sola columna). Como la clave primaria no era compuesta, era imposible tener dependencias parciales, así que la tabla ya estaba en **2FN**. Sin embargo, en esa misma tabla guardábamos tanto el modelo comercial (`modeloProducto`, por ejemplo `'HYVOLT II'`) como la línea del producto (`tipoProducto`, por ejemplo `'HYVOLT'`). Por regla del negocio cada modelo pertenece siempre a una única línea comercial (`modeloProducto -> tipoProducto`). Como cada modelo tiene 4 presentaciones en la tabla `producto`, estábamos repitiendo 4 veces la misma relación entre modelo y línea.

Esto formaba la **dependencia transitiva** `claveProducto -> modeloProducto -> tipoProducto` (donde `modeloProducto` no es superclave y `tipoProducto` no es atributo primo), lo que hacía que `producto` fallara **3FN** y tuviera anomalías: si había que cambiar la línea de un modelo teníamos que actualizar 4 renglones; no podíamos registrar un modelo nuevo sin inventarle primero una presentación; y si borrábamos las 4 presentaciones de un modelo, perdíamos de la base a qué línea pertenecía.

Para llevarla a **3FN y BCNF**, separamos la dependencia transitiva creando la tabla **`modelo_producto(modeloProducto [PK], tipoProducto)`** con los 10 modelos únicos, eliminamos la columna `tipoProducto` de `producto` y dejamos `producto.modeloProducto` como llave foránea hacia `modelo_producto`. La descomposición tiene **reunión sin pérdida** porque el atributo común entre ambas tablas es `modeloProducto`, que es la clave primaria de `modelo_producto` (como comprobé en mi Consulta Individual 3 al hacer `producto NATURAL JOIN modelo_producto`), y **preserva las dependencias** porque `modeloProducto -> tipoProducto` se valida en `modelo_producto` y las dependencias de `claveProducto` se validan en `producto`.
