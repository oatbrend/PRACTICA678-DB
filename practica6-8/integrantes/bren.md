# Trabajo Individual — Brenda Roa Venegas

**Integrante:** Brenda Roa Venegas  
**Grupo:** 3BV1 — Ingeniería en Inteligencia Artificial (ESCOM - IPN)

---

## 1. Tres consultas propias en álgebra relacional y SQL

Estas tres consultas son propias (no repiten las del equipo ni las de mi compañero) e incluyen una consulta con **división ($\div$)** y una con **reunión externa izquierda (⟕)**. Todas fueron ejecutadas en **RelaX** con `grupo.txt` y verificadas en **PostgreSQL 17**.

---

### Consulta Individual 1 — División ($\div$)

1. **Pregunta del dominio:** ¿Qué pedidos (`folio`) han incluido **todos** los productos cuyo proveedor de transporte es `'Tres Guerras Logística'` (`HPB-03` y `HPB-04`)?
2. **Expresión en álgebra relacional:**
   $$R_{\text{det}} \leftarrow \pi_{\text{folio, claveproducto}}(\text{detalle})$$
   $$S_{\text{prov}} \leftarrow \pi_{\text{claveproducto}}\big(\sigma_{\text{provtransporte} = \text{'Tres Guerras Logística'}}(\text{producto})\big)$$
   $$\text{Resultado} \leftarrow R_{\text{det}} \div S_{\text{prov}}$$
   ```text
   R_det  = pi folio, claveproducto (detalle)
   S_prov = pi claveproducto (sigma provtransporte = 'Tres Guerras Logística' (producto))
   R_det / S_prov
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 1 de Brenda en RelaX](../evidencias/relax-bren-1.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT d.folio
   FROM detalle AS d
   WHERE d.claveproducto IN (
     SELECT claveproducto FROM producto WHERE provtransporte = 'Tres Guerras Logística'
   )
   GROUP BY d.folio
   HAVING COUNT(DISTINCT d.claveproducto) = (
     SELECT COUNT(*) FROM producto WHERE provtransporte = 'Tres Guerras Logística'
   )
   ORDER BY d.folio;
   ```
   | folio |
   | ---: |
   | 100136 |
   | 100245 |
   *Comprobación:* Devuelve exactamente los mismos **2 folios** (`100136` y `100245`) tanto en RelaX como sobre los 1,500 renglones en PostgreSQL.

---

### Consulta Individual 2 — Reunión externa izquierda (⟕)

1. **Pregunta del dominio:** Para los clientes `1001`, `1002`, `1008` y `1026`, ¿qué pedidos dentro de los primeros cuatro folios (`folio <= 100004`) han realizado, conservando con `NULL` a los clientes que no tienen pedidos en ese bloque?
2. **Expresión en álgebra relacional:**
   $$C_{\text{cuatro}} \leftarrow \pi_{\text{numerocliente, razonsocial}}\big(\sigma_{\text{numerocliente} \in \{1001, 1002, 1008, 1026\}}(\text{cliente})\big)$$
   $$P_{\text{cuatro}} \leftarrow \pi_{\text{numerocliente, folio, estatus}}\big(\sigma_{\text{folio} \le 100004}(\text{pedido})\big)$$
   $$\text{Resultado} \leftarrow C_{\text{cuatro}} \text{ ⟕ } P_{\text{cuatro}}$$
   ```text
   C_cuatro = pi numerocliente, razonsocial (sigma numerocliente = 1001 or numerocliente = 1002 or numerocliente = 1008 or numerocliente = 1026 (cliente))
   P_cuatro = pi numerocliente, folio, estatus (sigma folio <= 100004 (pedido))
   C_cuatro left outer join P_cuatro
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 2 de Brenda en RelaX](../evidencias/relax-bren-2.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT c.numerocliente, c.razonsocial, p.folio, p.estatus
   FROM (
     SELECT numerocliente, razonsocial FROM cliente WHERE numerocliente IN (1001, 1002, 1008, 1026)
   ) AS c
   LEFT JOIN (
     SELECT numerocliente, folio, estatus FROM pedido WHERE folio <= 100004
   ) AS p ON c.numerocliente = p.numerocliente
   ORDER BY c.numerocliente;
   ```
   | numerocliente | razonsocial | folio | estatus |
   | ---: | :--- | ---: | :--- |
   | 1001 | `Distribuidora Metrópoli S.A.B. de C.V.` | `NULL` | `NULL` |
   | 1002 | `Eléctrica Nova S.A. de C.V.` | `NULL` | `NULL` |
   | 1008 | `Manufacturas Cobalto S.A.P.I. de C.V.` | 100004 | `ENTREGADO` |
   | 1026 | `Energía Nexus S.A.P.I. de C.V.` | 100001 | `ENTREGADO` |
   *Comprobación:* Devuelve las mismas **4 filas** en PostgreSQL y en RelaX, mostrando cómo `1001` y `1002` se conservan con `NULL`.

---

### Consulta Individual 3 — Selección ($\sigma$), Reunión Natural ($\bowtie$) y Proyección ($\pi$)

1. **Pregunta del dominio:** ¿Cuál es la clave de sucursal, nombre de la planta, ciudad, estado y país de las sucursales `'S01'`, `'S02'` y `'S03'` del cliente `1004`?
2. **Expresión en álgebra relacional:**
   $$S_{1004} \leftarrow \sigma_{\text{numerocliente} = 1004 \;\land\; \text{clavesucursal} \in \{\text{'S01'}, \text{'S02'}, \text{'S03'}\}}(\text{sucursal})$$
   $$S_{\text{geo}} \leftarrow (S_{1004} \bowtie \text{ciudad\_ubicacion}) \bowtie \text{estado\_ubicacion}$$
   $$\text{Resultado} \leftarrow \pi_{\text{clavesucursal, nombreplanta, ciudad, estado, pais}}(S_{\text{geo}})$$
   ```text
   S_1004 = sigma numerocliente = 1004 and (clavesucursal = 'S01' or clavesucursal = 'S02' or clavesucursal = 'S03') (sucursal)
   S_geo  = (S_1004 natural join ciudad_ubicacion) natural join estado_ubicacion
   pi clavesucursal, nombreplanta, ciudad, estado, pais (S_geo)
   ```
3. **Captura de RelaX con árbol y resultado:**
   ![Consulta 3 de Brenda en RelaX](../evidencias/relax-bren-3.png)
4. **Consulta SQL equivalente y comprobación en PostgreSQL:**
   ```sql
   SELECT s.clavesucursal, s.nombreplanta, s.ciudad, c.estado, e.pais
   FROM sucursal AS s
   NATURAL JOIN ciudad_ubicacion AS c
   NATURAL JOIN estado_ubicacion AS e
   WHERE s.numerocliente = 1004 AND s.clavesucursal IN ('S01', 'S02', 'S03')
   ORDER BY s.clavesucursal;
   ```
   | clavesucursal | nombreplanta | ciudad | estado | pais |
   | :--- | :--- | :--- | :--- | :--- |
   | `S01` | `Unidad Productiva Aguascalientes II` | `Aguascalientes` | `Aguascalientes` | `México` |
   | `S02` | `Unidad Productiva Lázaro Cárdenas III` | `Lázaro Cárdenas` | `Michoacán` | `México` |
   | `S03` | `Planta Veracruz III` | `Veracruz` | `Veracruz` | `México` |
   *Comprobación:* Devuelve las mismas **3 filas** en PostgreSQL y en RelaX.

---

## 2. Explicación con mis palabras de una descomposición de la Parte 1 (`sucursal`)

En el esquema inicial, la tabla `sucursal` tenía una clave primaria compuesta por dos atributos: `(numeroCliente, claveSucursal)`, ya que una sucursal es una entidad débil que se identifica junto con el cliente al que pertenece. Dentro de esa misma tabla guardábamos todos los componentes de su dirección física: `calle`, `numero`, `CP`, `ciudad`, `estado` y `pais`.

Al revisar sus dependencias funcionales encontramos dos problemas:
1. **Violaba 2FN (dependencia parcial):** Por regla de negocio de ERGON, un cliente nacional solo tiene plantas en México y un cliente de exportación recibe en su único país receptor registrado. Por eso, conocer solo `numeroCliente` (una mitad de la clave primaria compuesta) ya determinaba el `pais` de la sucursal (`numeroCliente -> pais`), dejando a `sucursal` en **1FN**.
2. **Violaba 3FN (dependencias transitivas):** La clave `(numeroCliente, claveSucursal)` determinaba la `ciudad`, pero a su vez cada `ciudad` determina su `estado` (`ciudad -> estado`) y cada `estado` determina su `pais` (`estado -> pais`). Como hay 100 sucursales ubicadas en 51 ciudades y 31 estados, se repetía en muchas filas qué ciudad pertenece a qué estado y país, generando anomalías si se tenía que corregir un estado o si se daba de baja la única sucursal de una ciudad.

La normalizamos en dos pasos: primero creamos **`estado_ubicacion(estado [PK], pais)`** y eliminamos `pais` de `sucursal` (con lo que desapareció la dependencia parcial de `numeroCliente` y la tabla subió a **2FN**). En el segundo paso creamos **`ciudad_ubicacion(ciudad [PK], estado [FK])`** y eliminamos `estado` de `sucursal`, dejando `sucursal.ciudad` como llave foránea hacia `ciudad_ubicacion`. Así las tres tablas quedaron en **3FN y BCNF**, con **reunión sin pérdida** (porque las columnas comunes `ciudad` y `estado` son las claves primarias de `ciudad_ubicacion` y `estado_ubicacion`, como se ve en mi Consulta Individual 3) y **preservando todas las dependencias**.
