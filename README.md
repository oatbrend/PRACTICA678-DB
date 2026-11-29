# Practices 6, 7, and 8 — Normalization & Relational Algebra (ERGON)

## Run with a Single Command

From the root of the freshly cloned repository, run:

```bash
docker compose up --build --abort-on-container-exit
```

### What You Should See

Using test credentials from `.env.example` (no user prompts), the command automatically:
1. Starts **PostgreSQL 17** (`db`) with a persistent volume (`pgdata_p68`), loads the 2,702 rows from `practica6-8/datos/base_datos_pedidos2.xlsx`, and runs migration `003-normalizacion.sql` to move rows into the normalized 3FN/BCNF tables (`modelo_producto`: 10, `producto`: 40, `cliente`: 80, `estado_ubicacion`: 31, `ciudad_ubicacion`: 51, `sucursal`: 100, `transportista`: 30, `pedido`: 500, `detalle`: 1,500, `envio`: 452).
2. Runs all **13 SQL queries** (`practica6-8/consultas/01-seleccion.sql` .. `13-division.sql`) in order, printing the domain question, relational algebra expression, and result table for each one.
3. Regenerates **`practica6-8/relax/grupo.txt`** directly from PostgreSQL (10–28 rows per table, preserving referential integrity).
4. Exits cleanly (`runner-practica6-8 exited with code 0`).

To reset the database volume from scratch, run `docker compose down -v`.

---

## Project Files

* `practica6-8/normalizacion.md` — Part 1 (Ex. 1.1–1.3): informal guidelines, FDs, closures, minimal cover, equivalence, and 3FN/BCNF normalization.
* `practica6-8/almacen-y-formas-normales.md` — Part 1 (Ex. 1.4): assigned Data Warehouse dimensions vs. normal forms.
* `practica6-8/algebra.md` — Part 2 (Ex. 2.1–2.3): RelaX export, 13 relational algebra queries on ERGON, and 3 queries from the assigned project.
* `practica6-8/teoria-practica6-8.md` — Simple study guide covering all topics in plain language.
* `practica6-8/migraciones/` — Numbered migrations (`000` to `003-normalizacion.sql`).
* `practica6-8/relax/` — Export script (`exportar-grupo.py`) and generated RelaX group (`grupo.txt`).
* `practica6-8/consultas/` — The 13 SQL query files executed by the container.
* `practica6-8/integrantes/` — Individual work signed by **Omar Flores Olivares** (`omar.md`) and **Brenda Roa Venegas** (`bren.md`).
* `practica6-8/evidencias/` — RelaX execution trees and result captures.

---

## Clean Clone Verification (La Prueba)

* **Team:** Omar Flores Olivares & Brenda Roa Venegas (Group 3BV1, IIA — ESCOM, IPN).
* **Verified on clean clone:** Tested with `docker compose up --build --abort-on-container-exit`. The command worked perfectly, with an exit code of 0. Test evidence is attached.
```bash
pg-practica6-8      | 2026-11-29 17:10:05.324 UTC [1] LOG:  database system is shut down
Container pg-practica6-8 Stopped 
pg-practica6-8 exited with code 0
```


## Generative AI Declaration

We used generative AI tools (Claude / Anthropic and Gemini / Google) to assist with generating the synthetic dataset (`base_datos_pedidos2.xlsx` from Practice 4), structuring the Python automation scripts, and drafting the study guide and documentation. All functional dependencies, normalizations, and query outputs were verified against the business rules and real database results.
