# Parte 2. Álgebra relacional

**Equipo:** Omar Flores Olivares y Brenda Roa Venegas · Grupo 3BV1 (IIA - ESCOM)

## Ejercicio 2.1. Sus datos en RelaX

El script [`relax/exportar-grupo.py`](./relax/exportar-grupo.py) se conecta a PostgreSQL (o lee el archivo semilla cuando se corre con `--offline`) y genera [`relax/grupo.txt`](./relax/grupo.txt) con una muestra de **10 a 28 renglones por tabla**, conservando el 100% de la integridad referencial entre las 10 tablas normalizadas:
* `modelo_producto` (10 filas), `producto` (19 filas), `cliente` (14 filas), `estado_ubicacion` (16 filas), `ciudad_ubicacion` (17 filas), `sucursal` (20 filas), `transportista` (15 filas), `pedido` (15 filas), `detalle` (28 filas) y `envio` (12 filas).
* Comando para regenerar el grupo si la base cambia: `python practica6-8/relax/exportar-grupo.py`.

---

## Ejercicio 2.2. Consultas en álgebra (Proyecto propio — ERGON)

Presentamos las **13 consultas** que cubren todos los operadores solicitados. Cada consulta incluye su pregunta del dominio, su expresión en álgebra relacional, la captura real ejecutada en **RelaX** con su árbol y resultado, y la consulta SQL equivalente comprobada en **PostgreSQL 17**.

### A) Selección ($\sigma$) y Proyección ($\pi$) — 3 consultas

#### Consulta 1 — [`01-seleccion.sql`](./consultas/01-seleccion.sql)
1. **Pregunta:** ¿Cuáles son las claves, modelos, costos y precios de lista de los productos cuyo costo unitario de producción supera los 1,850 USD?
2. **Expresión en álgebra:** $\pi_{\text{claveproducto, modeloproducto, costounitariousd, preciounitariousd}}\big(\sigma_{\text{costounitariousd} > 1850}(\text{producto})\big)$
   ```text
   pi claveproducto, modeloproducto, costounitariousd, preciounitariousd (sigma costounitariousd > 1850 (producto))
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 1 en RelaX](./evidencias/01-seleccion.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT DISTINCT claveproducto, modeloproducto, costounitariousd, preciounitariousd
   FROM producto WHERE costounitariousd > 1850 ORDER BY claveproducto;
   ```
   *Comprobación:* Devuelve las mismas **5 filas** en PostgreSQL y en RelaX (`HG5-04`: 2078.85 / 2747.90; `HV2-01`: 1893.94 / 2742.70; `HV2-02`: 2328.74 / 3377.28; `HV2-03`: 2560.84 / 3424.90; `HV2-04`: 3065.07 / 3868.94).

#### Consulta 2 — [`02-proyeccion.sql`](./consultas/02-proyeccion.sql)
1. **Pregunta:** ¿Qué modelos comerciales del catálogo pertenecen a las líneas especializadas `'HYPRENE'` o `'HYVOLT'`?
2. **Expresión en álgebra:** $\pi_{\text{modeloproducto, tipoproducto}}\big(\sigma_{\text{tipoproducto} = \text{'HYPRENE'} \lor \text{tipoproducto} = \text{'HYVOLT'}}(\text{modelo\_producto})\big)$
   ```text
   pi modeloproducto, tipoproducto (sigma tipoproducto = 'HYPRENE' or tipoproducto = 'HYVOLT' (modelo_producto))
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 2 en RelaX](./evidencias/02-proyeccion.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT DISTINCT modeloproducto, tipoproducto
   FROM modelo_producto WHERE tipoproducto = 'HYPRENE' OR tipoproducto = 'HYVOLT' ORDER BY modeloproducto;
   ```
   *Comprobación:* Devuelve exactamente los mismos **4 modelos** en PostgreSQL y en RelaX (`HYPRENE BO150`, `HYPRENE L2000`, `HYPRENE P150 BS` y `HYVOLT II`).

#### Consulta 3 — [`03-composicion-seleccion-proyeccion.sql`](./consultas/03-composicion-seleccion-proyeccion.sql)
1. **Pregunta:** ¿Cuál es el número de cliente, razón social, RFC y estado de origen de los clientes nacionales con número de cliente entre 1001 y 1004?
2. **Expresión en álgebra:** $\pi_{\text{numerocliente, razonsocial, rfc, estadoorigen}}\big(\sigma_{\text{tipocliente} = \text{'NACIONAL'} \land \text{numerocliente} \le 1004}(\text{cliente})\big)$
   ```text
   pi numerocliente, razonsocial, rfc, estadoorigen (sigma tipocliente = 'NACIONAL' and numerocliente <= 1004 (cliente))
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 3 en RelaX](./evidencias/03-composicion-seleccion-proyeccion.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT DISTINCT numerocliente, razonsocial, rfc, estadoorigen
   FROM cliente WHERE tipocliente = 'NACIONAL' AND numerocliente <= 1004 ORDER BY numerocliente;
   ```
   *Comprobación:* Devuelve las mismas **4 filas** en PostgreSQL y en RelaX (`1001` Distribuidora Metrópoli / Tamaulipas, `1002` Eléctrica Nova / Jalisco, `1003` Eléctrica Cobalto / Ciudad de México y `1004` Cables Andes / Aguascalientes).

---

### B) Unión ($\cup$), Intersección ($\cap$) y Diferencia ($-$) — 3 consultas

> **Compatibilidad de unión:** En las tres consultas aplicamos antes una proyección $\pi$ con las mismas columnas y tipos de dato en ambas relaciones para que tengan el mismo esquema antes de operar.

#### Consulta 4 (Unión $\cup$) — [`04-union.sql`](./consultas/04-union.sql)
1. **Pregunta:** ¿Cuáles son las claves y modelos de los productos que pertenecen al modelo `'HYVOLT II'` o al modelo `'HYPRENE BO150'`?
2. **Expresión en álgebra:**
   ```text
   P_hyvolt  = pi claveproducto, modeloproducto (sigma modeloproducto = 'HYVOLT II' (producto))
   P_hyprene = pi claveproducto, modeloproducto (sigma modeloproducto = 'HYPRENE BO150' (producto))
   P_hyvolt union P_hyprene
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 4 en RelaX](./evidencias/04-union.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT claveproducto, modeloproducto FROM producto WHERE modeloproducto = 'HYVOLT II'
   UNION
   SELECT claveproducto, modeloproducto FROM producto WHERE modeloproducto = 'HYPRENE BO150'
   ORDER BY claveproducto;
   ```
   *Comprobación:* Devuelve las mismas **8 filas** (`HPB-01` a `HPB-04` de `HYPRENE BO150` y `HV2-01` a `HV2-04` de `HYVOLT II`) en PostgreSQL y en RelaX.

#### Consulta 5 (Intersección $\cap$) — [`05-interseccion.sql`](./consultas/05-interseccion.sql)
1. **Pregunta:** ¿Qué números de cliente (entre los clientes 1001, 1002, 1004 y 1052) son clientes nacionales y además tienen registrada una segunda sucursal con clave `'S02'`?
2. **Expresión en álgebra:**
   ```text
   C_nac = pi numerocliente (sigma tipocliente = 'NACIONAL' and (numerocliente = 1001 or numerocliente = 1002 or numerocliente = 1004 or numerocliente = 1052) (cliente))
   C_s02 = pi numerocliente (sigma clavesucursal = 'S02' and (numerocliente = 1001 or numerocliente = 1002 or numerocliente = 1004 or numerocliente = 1052) (sucursal))
   C_nac intersect C_s02
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 5 en RelaX](./evidencias/05-interseccion.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT numerocliente FROM cliente WHERE tipocliente = 'NACIONAL' AND numerocliente IN (1001, 1002, 1004, 1052)
   INTERSECT
   SELECT numerocliente FROM sucursal WHERE clavesucursal = 'S02' AND numerocliente IN (1001, 1002, 1004, 1052)
   ORDER BY numerocliente;
   ```
   *Comprobación:* Ambas relaciones proyectan `numerocliente` (`INTEGER`) y devuelven exactamente las mismas **2 filas** (`1004` y `1052`) en PostgreSQL y en RelaX.

#### Consulta 6 (Diferencia $-$) — [`06-diferencia.sql`](./consultas/06-diferencia.sql)
1. **Pregunta:** ¿Cuáles de los clientes 1001, 1002, 1008 y 1026 no realizaron ningún pedido dentro de los primeros cuatro folios del año (`folio <= 100004`)?
2. **Expresión en álgebra:**
   ```text
   C_sel    = pi numerocliente (sigma numerocliente = 1001 or numerocliente = 1002 or numerocliente = 1008 or numerocliente = 1026 (cliente))
   P_cuatro = pi numerocliente (sigma folio <= 100004 (pedido))
   C_sel - P_cuatro
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 6 en RelaX](./evidencias/06-diferencia.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT numerocliente FROM cliente WHERE numerocliente IN (1001, 1002, 1008, 1026)
   EXCEPT
   SELECT numerocliente FROM pedido WHERE folio <= 100004 ORDER BY numerocliente;
   ```
   *Comprobación:* Devuelve las mismas **2 filas** (`1001` y `1002`) en PostgreSQL y en RelaX, ya que `1008` y `1026` sí hicieron los pedidos `100004` y `100001`.

---

### C) Producto cartesiano ($\times$) — 1 consulta

#### Consulta 7 — [`07-producto-cartesiano.sql`](./consultas/07-producto-cartesiano.sql)
1. **Pregunta:** ¿Qué combinaciones genera el producto cartesiano sin filtro entre los modelos `'HYVOLT II'` y `'HYPRENE BO150'` y las presentaciones `'HV2-04'` y `'HPB-04'`, demostrando por qué casi nunca se usa solo?
2. **Expresión en álgebra:**
   ```text
   M_dos = rho m (pi modeloproducto, tipoproducto (sigma modeloproducto = 'HYVOLT II' or modeloproducto = 'HYPRENE BO150' (modelo_producto)))
   P_dos = rho p (pi claveproducto, modeloproducto, preciounitariousd (sigma claveproducto = 'HV2-04' or claveproducto = 'HPB-04' (producto)))
   M_dos cross join P_dos
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 7 en RelaX](./evidencias/07-producto-cartesiano.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT m.modeloproducto AS m_modeloproducto, m.tipoproducto, p.claveproducto, p.modeloproducto AS p_modeloproducto, p.preciounitariousd
   FROM (SELECT modeloproducto, tipoproducto FROM modelo_producto WHERE modeloproducto IN ('HYVOLT II', 'HYPRENE BO150')) AS m
   CROSS JOIN (SELECT claveproducto, modeloproducto, preciounitariousd FROM producto WHERE claveproducto IN ('HV2-04', 'HPB-04')) AS p
   ORDER BY m.modeloproducto, p.claveproducto;
   ```
   *Comprobación:* Devuelve las mismas **4 filas** ($2 \times 2$) en PostgreSQL y en RelaX. Demuestra por qué casi nunca se usa solo: 2 de las 4 filas son combinaciones falsas que mezclan `HV2-04` con el modelo `HYPRENE BO150` y `HPB-04` con `HYVOLT II`.

---

### D) Reunión natural ($\bowtie$), Theta ($\bowtie_\theta$) y Externa (⟕) — 3 consultas

#### Consulta 8 (Reunión natural $\bowtie$) — [`08-reunion-natural.sql`](./consultas/08-reunion-natural.sql)
1. **Pregunta:** ¿A qué línea comercial (`tipoproducto`) pertenece cada presentación cuyo costo unitario de producción supera los 2,000 USD?
2. **Expresión en álgebra:**
   ```text
   P_caros = sigma costounitariousd > 2000 (producto)
   pi claveproducto, modeloproducto, tipoproducto, costounitariousd, preciounitariousd (P_caros natural join modelo_producto)
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 8 en RelaX](./evidencias/08-reunion-natural.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT DISTINCT claveproducto, modeloproducto, tipoproducto, costounitariousd, preciounitariousd
   FROM producto NATURAL JOIN modelo_producto WHERE costounitariousd > 2000 ORDER BY claveproducto;
   ```
   *Comprobación:* Devuelve las mismas **4 filas** en PostgreSQL y en RelaX (`HG5-04` de `OMNIGOLD`, y `HV2-02`, `HV2-03`, `HV2-04` de `HYVOLT`). Se conservan solo los 2 modelos con costo $> 2000$ y se pierden los otros 8 modelos del catálogo.

#### Consulta 9 (Reunión theta $\bowtie_\theta$) — [`09-reunion-theta.sql`](./consultas/09-reunion-theta.sql)
1. **Pregunta:** Entre los primeros cuatro pedidos del año (`folio <= 100004`), ¿cuáles tuvieron un envío con costo de flete mayor a 3,000 USD y qué guía y transportista los atendió?
2. **Expresión en álgebra:**
   ```text
   P_cuatro = rho p (sigma folio <= 100004 (pedido))
   E_cuatro = rho e (sigma folio <= 100004 (envio))
   pi p.folio, p.numerocliente, p.estatus, e.numeroguia, e.clavetransportista, e.costoflete (P_cuatro join p.folio = e.folio and e.costoflete > 3000 E_cuatro)
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 9 en RelaX](./evidencias/09-reunion-theta.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT DISTINCT p.folio, p.numerocliente, p.estatus, e.numeroguia, e.clavetransportista, e.costoflete
   FROM pedido AS p JOIN envio AS e ON p.folio = e.folio AND e.costoflete > 3000
   WHERE p.folio <= 100004 ORDER BY p.folio;
   ```
   *Comprobación:* Devuelve las mismas **2 filas** (`100001` con flete `3982.88` y `100004` con flete `11919.80`) en PostgreSQL y en RelaX; se pierden el folio `100002` (flete `178.59`) y el `100003` (`CANCELADO`, sin envío).

#### Consulta 10 (Reunión externa izquierda ⟕) — [`10-reunion-externa.sql`](./consultas/10-reunion-externa.sql)
1. **Pregunta:** Para todos los pedidos con folio menor o igual a 100004, ¿cuál es su número de guía y costo de flete, conservando con `NULL` los pedidos cancelados que no tienen envío?
2. **Expresión en álgebra:**
   ```text
   P_cuatro = pi folio, numerocliente, estatus (sigma folio <= 100004 (pedido))
   E_guia   = pi folio, numeroguia, costoflete (envio)
   P_cuatro left outer join E_guia
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 10 en RelaX](./evidencias/10-reunion-externa.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT p.folio, p.numerocliente, p.estatus, e.numeroguia, e.costoflete
   FROM (SELECT folio, numerocliente, estatus FROM pedido WHERE folio <= 100004) AS p
   LEFT JOIN (SELECT folio, numeroguia, costoflete FROM envio) AS e ON p.folio = e.folio ORDER BY p.folio;
   ```
   *Comprobación:* Devuelve las mismas **4 filas** en PostgreSQL y en RelaX (`100001`, `100002`, `100004` con su guía y flete, y **conserva `100003` `'CANCELADO'` con `numeroguia = NULL` y `costoflete = NULL`**).

---

### E) Agregación y agrupación ($\gamma$) — 2 consultas

#### Consulta 11 — [`11-agregacion-modelos.sql`](./consultas/11-agregacion-modelos.sql)
1. **Pregunta:** ¿Cuántos modelos comerciales están registrados en cada línea de producto (`tipoproducto`)?
2. **Expresión en álgebra:** $\gamma_{\text{tipoproducto};\; \text{count}(\text{modeloproducto}) \to \text{total\_modelos}}(\text{modelo\_producto})$
   ```text
   gamma tipoproducto; count(modeloproducto)->total_modelos (modelo_producto)
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 11 en RelaX](./evidencias/11-agregacion-modelos.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT tipoproducto, COUNT(modeloproducto) AS total_modelos
   FROM modelo_producto GROUP BY tipoproducto ORDER BY tipoproducto;
   ```
   *Comprobación:* Devuelve los mismos **3 grupos** (`HYPRENE`: 3, `HYVOLT`: 1, `OMNIGOLD`: 6) en PostgreSQL y en RelaX.

#### Consulta 12 — [`12-agregacion-precios.sql`](./consultas/12-agregacion-precios.sql)
1. **Pregunta:** Para los modelos `'HYVOLT II'` y `'HYGOLD 5000BS'`, ¿cuántas presentaciones tiene cada uno y cuáles son su costo unitario promedio, precio mínimo y precio máximo?
2. **Expresión en álgebra:**
   ```text
   P_dos_modelos = sigma modeloproducto = 'HYVOLT II' or modeloproducto = 'HYGOLD 5000BS' (producto)
   gamma modeloproducto; count(claveproducto)->presentaciones, avg(costounitariousd)->costo_promedio, min(preciounitariousd)->precio_min, max(preciounitariousd)->precio_max (P_dos_modelos)
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 12 en RelaX](./evidencias/12-agregacion-precios.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT modeloproducto, COUNT(claveproducto) AS presentaciones, ROUND(AVG(costounitariousd), 2) AS costo_promedio,
          MIN(preciounitariousd) AS precio_min, MAX(preciounitariousd) AS precio_max
   FROM producto WHERE modeloproducto IN ('HYVOLT II', 'HYGOLD 5000BS') GROUP BY modeloproducto ORDER BY modeloproducto;
   ```
   *Comprobación:* Devuelve las mismas **2 filas** (`HYGOLD 5000BS`: 4, prom `1692.95`, min `1844.93`, max `2747.90`; `HYVOLT II`: 4, prom `2462.15`, min `2742.70`, max `3868.94`) en PostgreSQL y en RelaX.

---

### F) División ($\div$) — 1 consulta

#### Consulta 13 — [`13-division.sql`](./consultas/13-division.sql)
1. **Pregunta:** ¿Qué pedidos (`folio`) han incluido **todos** los productos cuyo proveedor de transporte es `'Tráileres Monterrey'` (`HPB-02` y `HPL-01`)?
2. **Expresión en álgebra:**
   ```text
   R = pi folio, claveproducto (detalle)
   S = pi claveproducto (sigma provtransporte = 'Tráileres Monterrey' (producto))
   R / S
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 13 en RelaX](./evidencias/13-division.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT d.folio FROM detalle AS d
   WHERE d.claveproducto IN (SELECT claveproducto FROM producto WHERE provtransporte = 'Tráileres Monterrey')
   GROUP BY d.folio
   HAVING COUNT(DISTINCT d.claveproducto) = (SELECT COUNT(DISTINCT claveproducto) FROM producto WHERE provtransporte = 'Tráileres Monterrey')
   ORDER BY d.folio;
   ```
   *Comprobación:* Devuelve exactamente los mismos **2 folios** (`100023` y `100031`) en PostgreSQL y en RelaX.

---

## Ejercicio 2.3. El álgebra del proyecto asignado (`PublicMunicipalWorks_DWH`)

Tomamos tres consultas que el sistema asignado ejecuta en su backend (`backend/routes/public.py` y `db/arquitectura/FUNCIONES Y TRIGGERS.sql`):

### 1. Conteo de informes por obra (`backend/routes/public.py`, línea 75)
* **Expresión en álgebra:** $\gamma_{\text{id\_obra};\; \text{count}(\text{id\_informe}) \to \text{total\_informes}}(\text{informes})$
* **Árbol:** `γ id_obra; count(id_informe) → total_informes` ← `informes`
* **Operador que hace el trabajo pesado:** La **agrupación y agregación ($\gamma$)**, porque recorre toda la tabla `informes` agrupando por `id_obra` para contar cuántos reportes mensuales tiene cada obra.

### 2. Participación ciudadana por región (`warehouse.v_participacion_ciudadana`)
* **Expresión en álgebra:**
  $$V \leftarrow \text{fact\_eventos\_auditoria} \bowtie \pi_{\text{tipo\_evento\_key}}\big(\sigma_{\text{codigo\_evento} = \text{'VOTO\_EMITIDO'}}(\text{dim\_tipo\_evento})\big)$$
  $$\gamma_{\text{region, anio\_convocatoria};\; \text{count}(\text{propuesta\_id}) \to \text{total\_propuestas},\; \text{count}(\text{evento\_key}) \to \text{total\_votos}}\big(\text{dim\_propuesta} \text{ ⟕ } V\big)$$
* **Árbol:** `γ region, anio_convocatoria; count(...)` ← `⟕ (dim_propuesta, ⋈ (fact_eventos_auditoria, π (σ 'VOTO_EMITIDO' (dim_tipo_evento))))`
* **Operador que hace el trabajo pesado:** La **reunión externa izquierda (⟕) seguida de la agrupación ($\gamma$)**, ya que cruza todas las propuestas ciudadanas con los eventos de votación (conservando propuestas con 0 votos) y agrupa por región y año.

### 3. Alertas de auditoría (`warehouse.v_alertas_auditoria`)
* **Expresión en álgebra:**
  $$J \leftarrow ((\text{fact\_eventos\_auditoria} \bowtie \text{dim\_tiempo}) \bowtie \text{dim\_tipo\_evento}) \bowtie \text{dim\_obra}$$
  $$\pi_{\text{evento\_key, fecha, codigo\_evento, obra\_id, nombre\_obra, monto\_costo}}\big(\sigma_{\text{requiere\_atencion} = \text{true} \;\lor\; \text{nivel\_importancia} \ge 8}(J)\big)$$
* **Árbol:** `π evento_key, fecha, ...` ← `σ requiere_atencion = true ∨ nivel_importancia ≥ 8` ← `⋈ (⋈ (⋈ (fact_eventos_auditoria, dim_tiempo), dim_tipo_evento), dim_obra)`
* **Operador que hace el trabajo pesado:** Las **reuniones ($\bowtie$)** sobre `fact_eventos_auditoria` junto con la **selección ($\sigma$)** que filtra los eventos críticos de auditoría.
