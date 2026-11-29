#!/usr/bin/env python3
"""Script del contenedor (Parte 3):
1. Carga los 2,702 datos base y aplica la migración 003-normalizacion.sql (solo la primera vez).
2. Ejecuta en orden las 13 consultas SQL mostrando pregunta, álgebra y resultado.
3. Regenera practica6-8/relax/grupo.txt desde PostgreSQL y termina sin errores.
"""
from __future__ import annotations

import csv
import os
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
from io import StringIO
from pathlib import Path

import psycopg2
from psycopg2 import sql

ROOT = Path(__file__).resolve().parent
XLSX_FILE = ROOT / "datos" / "base_datos_pedidos2.xlsx"
MIG_003 = ROOT / "migraciones" / "003-normalizacion.sql"
CONSULTAS_DIR = ROOT / "consultas"
EXPORTAR_SCRIPT = ROOT / "relax" / "exportar-grupo.py"

BASE_TABLES = [
    ("cliente", ["numerocliente", "razonsocial", "correocliente", "telefonocliente", "tipocliente", "rfc", "regimenfiscal", "estadoorigen", "idfiscalglobal", "paisreceptor"]),
    ("transportista", ["clavetransportista", "nombreempresa", "telefonoatencion", "email", "esnacional", "esinternacional", "rfc", "codigoaduanal", "agenciaaduanal"]),
    ("producto", ["claveproducto", "modeloproducto", "costounitariousd", "preciounitariousd", "tipoproducto", "provmaquinaria", "provtransformador", "provtransporte"]),
    ("sucursal", ["numerocliente", "clavesucursal", "nombreplanta", "telefonoencargado", "calle", "numero", "ciudad", "estado", "pais", "cp"]),
    ("pedido", ["folio", "numerocliente", "estatus", "dia", "mes", "anio", "activo"]),
    ("detalle", ["folio", "claveparcial", "claveproducto", "costoproduccion", "precioaplicado", "cantidad"]),
    ("envio", ["numeroguia", "folio", "clavetransportista", "numerocliente", "clavesucursal", "costoflete", "dia", "mes", "anio"]),
]


def conectar():
    return psycopg2.connect(
        dbname=os.environ.get("DB_NAME", "ventas_industriales"),
        user=os.environ.get("DB_USER", "postgres"),
        password=os.environ.get("POSTGRES_PASSWORD", "ergon_test_pwd_2026"),
        host=os.environ.get("DB_HOST", "db"),
        port=os.environ.get("DB_PORT", "5432"),
    )


def leer_xlsx(ruta: Path) -> dict[str, list[list[str | None]]]:
    z = zipfile.ZipFile(ruta)
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    sheets = {}
    for idx, sh in enumerate(wb.iter(ns + "sheet"), 1):
        if sh.attrib["name"] == "Notas":
            continue
        root = ET.fromstring(z.read(f"xl/worksheets/sheet{idx}.xml"))
        rows = []
        for r in list(root.iter(ns + "row"))[1:]:
            vals = [
                ("".join(x.text or "" for x in c.iter(ns + "t")) if c.attrib.get("t") == "inlineStr"
                 else (c.find(ns + "v").text if c.find(ns + "v") is not None else ""))
                for c in r.iter(ns + "c")
            ]
            vals = [None if v == "" else v for v in vals]
            if any(x is not None for x in vals):
                rows.append(vals)
        sheets[sh.attrib["name"]] = rows
    return sheets


def poblar_y_migrar(conn) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema='public' AND table_name='modelo_producto')")
        if not cur.fetchone()[0]:
            print("==> Cargando 2,702 registros base y aplicando migración 003-normalizacion.sql...")
            sheets = leer_xlsx(XLSX_FILE)
            for tabla, cols in BASE_TABLES:
                buf = StringIO()
                csv.writer(buf, lineterminator="\n").writerows(sheets[tabla])
                buf.seek(0)
                cols_sql = sql.SQL(", ").join(sql.Identifier(c) for c in cols)
                cur.copy_expert(sql.SQL("COPY public.{} ({}) FROM STDIN WITH (FORMAT CSV, NULL '')").format(sql.Identifier(tabla), cols_sql).as_string(cur), buf)
            cur.execute(MIG_003.read_text(encoding="utf-8"))
            conn.commit()
        else:
            print("==> Base ya poblada y normalizada en 3FN/BCNF.")

        for t in ["modelo_producto", "producto", "cliente", "estado_ubicacion", "ciudad_ubicacion", "sucursal", "transportista", "pedido", "detalle", "envio"]:
            cur.execute(sql.SQL("SELECT COUNT(*) FROM public.{}").format(sql.Identifier(t)))
            print(f"  - {t:<18}: {cur.fetchone()[0]:>5} filas")


def tabla_ascii(cols: list[str], filas: list[tuple]) -> str:
    txt = [[("NULL" if v is None else str(v)) for v in f] for f in filas]
    w = [max([len(c)] + [len(f[i]) for f in txt]) for i, c in enumerate(cols)]
    sep = "+-" + "-+-".join("-" * x for x in w) + "-+"
    out = [sep, "| " + " | ".join(c.ljust(w[i]) for i, c in enumerate(cols)) + " |", sep]
    out.extend("| " + " | ".join(f[i].ljust(w[i]) for i in range(len(cols))) + " |" for f in txt)
    return "\n".join(out + [sep, f"({len(filas)} filas)"])


def ejecutar_consultas(conn) -> None:
    print("\n=== EJECUCIÓN DE LAS 13 CONSULTAS (PARTE 2) ===")
    with conn.cursor() as cur:
        for idx, archivo in enumerate(sorted(CONSULTAS_DIR.glob("*.sql")), 1):
            pregunta, algebra, sql_lines = "", "", []
            for ln in archivo.read_text(encoding="utf-8").splitlines():
                if ln.startswith("-- PREGUNTA:"):
                    pregunta = ln.replace("-- PREGUNTA:", "").strip()
                elif ln.startswith("-- ALGEBRA:"):
                    algebra = ln.replace("-- ALGEBRA:", "").strip()
                elif not ln.strip().startswith("--"):
                    sql_lines.append(ln)
            cur.execute("\n".join(sql_lines))
            filas = cur.fetchall()
            cols = [d[0] for d in cur.description]
            print(f"\n[{idx:02d}] {archivo.name}\nPregunta: {pregunta}\nÁlgebra : {algebra}\n{tabla_ascii(cols, filas)}")


def main() -> int:
    conn = conectar()
    try:
        poblar_y_migrar(conn)
        ejecutar_consultas(conn)
    finally:
        conn.close()
    print("\n=== REGENERANDO GRUPO DE RELAX ===")
    return subprocess.run([sys.executable, str(EXPORTAR_SCRIPT)], check=True).returncode


if __name__ == "__main__":
    raise SystemExit(main())
