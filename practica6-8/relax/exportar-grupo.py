#!/usr/bin/env python3
"""Ejercicio 2.1: Exporta una muestra (10 a 30 filas por tabla) de la base normalizada
al formato de grupo de RelaX (grupo.txt), conservando toda la integridad referencial.
"""
from __future__ import annotations

import argparse
import os
import zipfile
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = Path(__file__).resolve().parent / "grupo.txt"
DEFAULT_XLSX = ROOT / "datos" / "base_datos_pedidos2.xlsx"

CLIENT_IDS = (1001, 1002, 1003, 1004, 1008, 1014, 1019, 1026, 1031, 1037, 1049, 1052, 1065, 1071)
PRODUCT_IDS = (
    "HV2-01", "HV2-02", "HV2-03", "HV2-04", "HPB-01", "HPB-02", "HPB-03", "HPB-04",
    "OA1-01", "OA1-02", "OA1-03", "OA1-04", "HG5-01", "HG5-02", "HG5-03", "HG5-04",
    "HGL-04", "HP1-02", "HPL-01",
)
SUCURSAL_KEYS = (
    (1001, "S01"), (1002, "S01"), (1003, "S01"), (1004, "S01"), (1008, "S01"), (1014, "S01"),
    (1019, "S01"), (1026, "S01"), (1031, "S01"), (1037, "S01"), (1049, "S01"), (1052, "S01"),
    (1065, "S01"), (1071, "S01"), (1004, "S02"), (1004, "S03"), (1019, "S02"), (1019, "S03"),
    (1052, "S02"), (1052, "S03"),
)
FOLIO_IDS = (
    100001, 100002, 100003, 100004, 100010, 100016, 100023, 100031,
    100036, 100042, 100044, 100059, 100136, 100245, 100281,
)

SCHEMAS = [
    ("modelo_producto", [("modeloproducto", "string"), ("tipoproducto", "string")]),
    ("producto", [("claveproducto", "string"), ("modeloproducto", "string"), ("costounitariousd", "number"),
                  ("preciounitariousd", "number"), ("provmaquinaria", "string"),
                  ("provtransformador", "string"), ("provtransporte", "string")]),
    ("cliente", [("numerocliente", "number"), ("razonsocial", "string"), ("correocliente", "string"),
                 ("telefonocliente", "string"), ("tipocliente", "string"), ("rfc", "string"),
                 ("regimenfiscal", "string"), ("estadoorigen", "string"),
                 ("idfiscalglobal", "string"), ("paisreceptor", "string")]),
    ("estado_ubicacion", [("estado", "string"), ("pais", "string")]),
    ("ciudad_ubicacion", [("ciudad", "string"), ("estado", "string")]),
    ("sucursal", [("numerocliente", "number"), ("clavesucursal", "string"), ("nombreplanta", "string"),
                  ("telefonoencargado", "string"), ("calle", "string"), ("numero", "string"),
                  ("ciudad", "string"), ("cp", "string")]),
    ("transportista", [("clavetransportista", "string"), ("nombreempresa", "string"),
                       ("telefonoatencion", "string"), ("email", "string"), ("esnacional", "boolean"),
                       ("esinternacional", "boolean"), ("rfc", "string"),
                       ("codigoaduanal", "string"), ("agenciaaduanal", "string")]),
    ("pedido", [("folio", "number"), ("numerocliente", "number"), ("estatus", "string"),
                ("dia", "number"), ("mes", "number"), ("anio", "number"), ("activo", "boolean")]),
    ("detalle", [("folio", "number"), ("claveparcial", "number"), ("claveproducto", "string"),
                 ("costoproduccion", "number"), ("precioaplicado", "number"), ("cantidad", "number")]),
    ("envio", [("numeroguia", "string"), ("folio", "number"), ("clavetransportista", "string"),
               ("numerocliente", "number"), ("clavesucursal", "string"), ("costoflete", "number"),
               ("dia", "number"), ("mes", "number"), ("anio", "number")]),
]


def fmt_val(val, tipo: str) -> str:
    if val is None or val == "":
        return "null"
    if tipo == "boolean":
        return "'true'" if (val is True or str(val).strip().lower() in ("1", "true", "t")) else "'false'"
    if tipo == "number":
        if isinstance(val, (int, Decimal)):
            return str(val)
        f = float(val)
        return str(int(f)) if f.is_integer() else f"{f:.2f}".rstrip("0").rstrip(".")
    return "'" + str(val).replace("'", "\\'") + "'"


def cargar_desde_postgres() -> dict[str, list[tuple]]:
    import psycopg2
    conn = psycopg2.connect(
        dbname=os.environ.get("DB_NAME", "ventas_industriales"),
        user=os.environ.get("DB_USER", "postgres"),
        password=os.environ.get("POSTGRES_PASSWORD", "ergon_test_pwd_2026"),
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        port=os.environ.get("DB_PORT", "5434"),
    )
    t: dict[str, list[tuple]] = {}
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT modeloproducto, tipoproducto FROM modelo_producto ORDER BY modeloproducto")
            t["modelo_producto"] = cur.fetchall()
            cur.execute("SELECT claveproducto, modeloproducto, costounitariousd, preciounitariousd, provmaquinaria, provtransformador, provtransporte FROM producto WHERE claveproducto IN %s ORDER BY claveproducto", (PRODUCT_IDS,))
            t["producto"] = cur.fetchall()
            cur.execute("SELECT numerocliente, razonsocial, correocliente, telefonocliente, tipocliente, rfc, regimenfiscal, estadoorigen, idfiscalglobal, paisreceptor FROM cliente WHERE numerocliente IN %s ORDER BY numerocliente", (CLIENT_IDS,))
            t["cliente"] = cur.fetchall()
            cur.execute("SELECT numerocliente, clavesucursal, nombreplanta, telefonoencargado, calle, numero, ciudad, cp FROM sucursal WHERE (numerocliente, clavesucursal) IN %s ORDER BY numerocliente, clavesucursal", (SUCURSAL_KEYS,))
            t["sucursal"] = cur.fetchall()
            ciudades = tuple({r[6] for r in t["sucursal"]})
            cur.execute("SELECT ciudad, estado FROM ciudad_ubicacion WHERE ciudad IN %s ORDER BY ciudad", (ciudades,))
            t["ciudad_ubicacion"] = cur.fetchall()
            estados = tuple({r[1] for r in t["ciudad_ubicacion"]})
            cur.execute("SELECT estado, pais FROM estado_ubicacion WHERE estado IN %s ORDER BY estado", (estados,))
            t["estado_ubicacion"] = cur.fetchall()
            cur.execute("SELECT folio, numerocliente, estatus, dia, mes, anio, activo FROM pedido WHERE folio IN %s ORDER BY folio", (FOLIO_IDS,))
            t["pedido"] = cur.fetchall()
            cur.execute("SELECT numeroguia, folio, clavetransportista, numerocliente, clavesucursal, costoflete, dia, mes, anio FROM envio WHERE folio IN %s ORDER BY folio", (FOLIO_IDS,))
            t["envio"] = cur.fetchall()
            tr_usados = tuple({r[2] for r in t["envio"]})
            cur.execute(
                "SELECT clavetransportista, nombreempresa, telefonoatencion, email, esnacional, esinternacional, rfc, codigoaduanal, agenciaaduanal FROM transportista WHERE clavetransportista IN %s "
                "UNION (SELECT clavetransportista, nombreempresa, telefonoatencion, email, esnacional, esinternacional, rfc, codigoaduanal, agenciaaduanal FROM transportista WHERE clavetransportista NOT IN %s ORDER BY clavetransportista LIMIT %s) "
                "ORDER BY clavetransportista",
                (tr_usados, tr_usados, max(0, 15 - len(tr_usados))),
            )
            t["transportista"] = cur.fetchall()
            cur.execute(
                "SELECT folio, claveparcial, claveproducto, costoproduccion, precioaplicado, cantidad FROM ("
                "  SELECT folio, claveparcial, claveproducto, costoproduccion, precioaplicado, cantidad FROM detalle "
                "  WHERE folio IN %s AND claveproducto IN %s "
                "  ORDER BY (CASE WHEN claveproducto LIKE 'HPB%%' OR claveproducto LIKE 'HPL%%' OR claveproducto LIKE 'HV2%%' THEN 0 ELSE 1 END), folio, claveparcial LIMIT 28"
                ") sub ORDER BY folio, claveparcial",
                (FOLIO_IDS, PRODUCT_IDS),
            )
            t["detalle"] = cur.fetchall()
    finally:
        conn.close()
    return t


def cargar_desde_excel(ruta: Path) -> dict[str, list[tuple]]:
    z = zipfile.ZipFile(ruta)
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    sh = {}
    for idx, s in enumerate(wb.iter(ns + "sheet"), 1):
        if s.attrib["name"] == "Notas":
            continue
        root = ET.fromstring(z.read(f"xl/worksheets/sheet{idx}.xml"))
        sh[s.attrib["name"]] = [
            [("".join(x.text or "" for x in c.iter(ns + "t")) if c.attrib.get("t") == "inlineStr"
              else (c.find(ns + "v").text if c.find(ns + "v") is not None else "")) for c in r.iter(ns + "c")]
            for r in root.iter(ns + "row")
        ][1:]
    suc = [r for r in sh["sucursal"] if (int(r[0]), r[1]) in set(SUCURSAL_KEYS)]
    ciudades = sorted({(r[6], r[7]) for r in suc})
    estados_set = {e for _, e in ciudades}
    folio_set = {str(f) for f in FOLIO_IDS}
    env = sorted([r for r in sh["envio"] if r[1] in folio_set], key=lambda r: int(r[1]))
    tr_usados = {r[2] for r in env}
    tr_set = tr_usados | set([r[0] for r in sh["transportista"] if r[0] not in tr_usados][: max(0, 15 - len(tr_usados))])
    det = [r for r in sh["detalle"] if r[0] in folio_set and r[2] in PRODUCT_IDS]
    det.sort(key=lambda r: (0 if r[2].startswith(("HPB", "HPL", "HV2")) else 1, int(r[0]), int(r[1])))
    return {
        "modelo_producto": sorted({(r[1], r[4]) for r in sh["producto"]}),
        "producto": sorted([(r[0], r[1], r[2], r[3], r[5], r[6], r[7]) for r in sh["producto"] if r[0] in PRODUCT_IDS]),
        "cliente": sorted([tuple(r) for r in sh["cliente"] if int(r[0]) in CLIENT_IDS], key=lambda x: int(x[0])),
        "estado_ubicacion": sorted({(r[7], r[8]) for r in suc if r[7] in estados_set}),
        "ciudad_ubicacion": ciudades,
        "sucursal": sorted([(int(r[0]), r[1], r[2], r[3], r[4], r[5], r[6], r[9]) for r in suc]),
        "transportista": sorted([tuple(r) for r in sh["transportista"] if r[0] in tr_set]),
        "pedido": sorted([(int(r[0]), int(r[1]), r[2], int(r[3]), int(r[4]), int(r[5]), r[6]) for r in sh["pedido"] if int(r[0]) in FOLIO_IDS]),
        "detalle": sorted([(int(r[0]), int(r[1]), r[2], r[3], r[4], int(r[5])) for r in det[:28]]),
        "envio": [(r[0], int(r[1]), r[2], int(r[3]), r[4], r[5], int(r[6]), int(r[7]), int(r[8])) for r in env],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Exporta muestra normalizada a grupo.txt de RelaX.")
    parser.add_argument("--salida", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    try:
        if args.offline:
            raise RuntimeError("offline")
        tablas, origen = cargar_desde_postgres(), "PostgreSQL (ventas_industriales)"
    except Exception:
        tablas, origen = cargar_desde_excel(DEFAULT_XLSX), f"Excel ({DEFAULT_XLSX.name})"

    lineas = ["group: Proyecto Propio ERGON (Normalizado)", ""]
    for nombre, cols in SCHEMAS:
        filas = tablas[nombre]
        if not (10 <= len(filas) <= 30):
            raise ValueError(f"{nombre} tiene {len(filas)} filas (debe ser 10 a 30).")
        lineas.append(f"{nombre} = {{")
        lineas.append("  " + ", ".join(f"{c}:{'string' if t == 'boolean' else t}" for c, t in cols))
        lineas.extend("  " + ", ".join(fmt_val(v, t) for v, (_, t) in zip(f, cols)) for f in filas)
        lineas.extend(["}", ""])

    args.salida.write_text("\n".join(lineas), encoding="utf-8")
    print(f"Grupo de RelaX regenerado desde {origen}: {args.salida}")
    for nombre, _ in SCHEMAS:
        print(f"  - {nombre}: {len(tablas[nombre])} renglones")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
