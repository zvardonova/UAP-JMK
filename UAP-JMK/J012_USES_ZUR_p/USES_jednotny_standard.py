import arcpy
import os
from datetime import datetime

arcpy.env.overwriteOutput = True

# =========================================================
# KONFIGURACE
# =========================================================

START_FROM_SHP = True

ZAMERY_SHP = r"C:\GIS\GITHUB\1_USES\zamery\ZUR_JMK_2025_zamery.shp"
IN_GPKG = r"C:\GIS\GITHUB\1_USES\skripty\github_jeden_skript\USES_export_gpkg\J012_USES_ZUR_p.gpkg"
IN_FC_FROM_GPKG = IN_GPKG + r"\main.J012_USES_ZUR_p"

EXPORT_FOLDER = r"C:\GIS\GITHUB\1_USES\skripty\github_jeden_skript\USES_export_gpkg"
WORK_TRANSFORM = r"C:\GIS\GITHUB\1_USES\skripty\github_jeden_skript\transformace"
WORK_INTERSECT = r"C:\GIS\GITHUB\1_USES\skripty\github_jeden_skript\intersect"
FINAL_FOLDER = r"C:\GIS\GITHUB\1_USES\skripty\github_jeden_skript\final"

LAYER_NAME = "J012_USES_ZUR_p"

PREFIXY_USES = ["NRBC ", "RBC ", "RK ", "K "]

# NGÚP
CASH_VALUE = 12
PLATI_OD  = datetime(2025, 4, 18)
VYDAL_KDY = datetime(2025, 2, 24)
AKTU_DAT  = datetime(2026, 5, 18)

VYDAL_DOK = "Zásady územního rozvoje Jihomoravského kraje ve znění Aktualizace č. 1, 2, 3a, 3b, 4 (úplné znění)"
VYDAL_KDO = "Jihomoravský kraj"
VYDAL_ICO = "70888337"

AKTU_ZDR  = VYDAL_DOK
AKTU_EDITR = "KÚ JMK"

NGUP_FIELDS = [
    "CasH", "Typ", "Oznaceni", "Plati_od",
    "Vydal_Dok", "Vydal_Kdo", "Vydal_ICO", "Vydal_Kdy",
    "Poznamka", "URL_Zdr", "MDZ_ID",
    "Aktu_Dat", "Aktu_Zdr", "Aktu_Editr"
]

# =========================================================
# FUNKCE
# =========================================================

def ensure_folder(path):
    os.makedirs(path, exist_ok=True)

def ensure_gpkg(path):
    if not arcpy.Exists(path):
        arcpy.management.CreateSQLiteDatabase(path, "GEOPACKAGE")

def delete_if_exists(path):
    if arcpy.Exists(path):
        arcpy.management.Delete(path)

def ensure_field(fc, name, ftype, length=None):
    if name not in [f.name for f in arcpy.ListFields(fc)]:
        arcpy.management.AddField(fc, name, ftype, field_length=length)

def typ_z_kodu(kod):
    if not kod:
        return None
    prefix = str(kod).split()[0]
    return {"RK": "RBK", "K": "NRBK", "RBC": "RBC", "NRBC": "NRBC"}.get(prefix)

# =========================================================
# KROK 0
# =========================================================

def step_0_export_from_shp():

    print("➡️ Kontrola vstupu:", arcpy.Exists(ZAMERY_SHP))

    ensure_folder(EXPORT_FOLDER)

    out_gpkg = os.path.join(EXPORT_FOLDER, f"{LAYER_NAME}.gpkg")
    out_fc = out_gpkg + f"\\{LAYER_NAME}"

    ensure_gpkg(out_gpkg)
    delete_if_exists(out_fc)

    field = arcpy.AddFieldDelimiters(ZAMERY_SHP, "KOD_ZUR")

    where_clause = " OR ".join(
        [f"{field} LIKE '{p}%'" for p in PREFIXY_USES]
    )

    arcpy.conversion.FeatureClassToFeatureClass(
        ZAMERY_SHP, out_gpkg, LAYER_NAME, where_clause
    )

    print("✅ KROK 0 hotovo")
    return out_fc

# =========================================================
# KROK 1
# =========================================================

def step_1_create_structure(input_fc):

    ensure_folder(WORK_TRANSFORM)

    out_gpkg = os.path.join(WORK_TRANSFORM, f"{LAYER_NAME}.gpkg")
    out_fc = out_gpkg + f"\\{LAYER_NAME}"

    ensure_gpkg(out_gpkg)
    delete_if_exists(out_fc)

    arcpy.management.CopyFeatures(input_fc, out_fc)

    ensure_field(out_fc, "CasH", "LONG")
    ensure_field(out_fc, "Typ", "TEXT", 20)
    ensure_field(out_fc, "Oznaceni", "TEXT", 100)
    ensure_field(out_fc, "Plati_od", "DATE")

    ensure_field(out_fc, "Vydal_Dok", "TEXT", 255)
    ensure_field(out_fc, "Vydal_Kdo", "TEXT", 255)
    ensure_field(out_fc, "Vydal_ICO", "TEXT", 20)
    ensure_field(out_fc, "Vydal_Kdy", "DATE")

    ensure_field(out_fc, "Poznamka", "TEXT", 255)
    ensure_field(out_fc, "URL_Zdr", "TEXT", 255)
    ensure_field(out_fc, "MDZ_ID", "TEXT", 100)

    ensure_field(out_fc, "Aktu_Dat", "DATE")
    ensure_field(out_fc, "Aktu_Zdr", "TEXT", 255)
    ensure_field(out_fc, "Aktu_Editr", "TEXT", 255)

    print("✅ KROK 1 hotovo")
    return out_fc

# =========================================================
# KROK 2
# =========================================================

def step_2_fill_attributes(fc):

    fields = [f.name for f in arcpy.ListFields(fc)]

    if "KOD_ZUR" not in fields:
        raise RuntimeError("❌ Chybí KOD_ZUR")

    upr = "UPRAVY" if "UPRAVY" in fields else None

    cursor_fields = ["KOD_ZUR"] + ([upr] if upr else []) + NGUP_FIELDS

    with arcpy.da.UpdateCursor(fc, cursor_fields) as cur:

        for row in cur:

            kod = row[0]
            uprava = row[1] if upr else None

            row[cursor_fields.index("CasH")] = CASH_VALUE
            row[cursor_fields.index("Typ")] = typ_z_kodu(kod)
            row[cursor_fields.index("Oznaceni")] = kod
            row[cursor_fields.index("Plati_od")] = PLATI_OD

            row[cursor_fields.index("Vydal_Dok")] = VYDAL_DOK
            row[cursor_fields.index("Vydal_Kdo")] = VYDAL_KDO
            row[cursor_fields.index("Vydal_ICO")] = VYDAL_ICO
            row[cursor_fields.index("Vydal_Kdy")] = VYDAL_KDY

            if upr:
                row[cursor_fields.index("Poznamka")] = uprava

            row[cursor_fields.index("Aktu_Dat")] = AKTU_DAT
            row[cursor_fields.index("Aktu_Zdr")] = AKTU_ZDR
            row[cursor_fields.index("Aktu_Editr")] = AKTU_EDITR

            cur.updateRow(row)

    print("✅ KROK 2 hotovo")

# =========================================================
# KROK 3
# =========================================================

def step_3_apply_intersect(input_fc):

    ensure_folder(WORK_INTERSECT)

    out_gpkg = os.path.join(WORK_INTERSECT, f"{LAYER_NAME}.gpkg")
    out_fc = out_gpkg + f"\\{LAYER_NAME}"

    ensure_gpkg(out_gpkg)
    delete_if_exists(out_fc)

    arcpy.management.CopyFeatures(input_fc, out_fc)

    arcpy.management.MakeFeatureLayer(out_fc, "rbc", "Typ = 'RBC'")
    arcpy.management.MakeFeatureLayer(out_fc, "nrbk", "Typ = 'NRBK'")

    arcpy.management.SelectLayerByLocation(
        "rbc", "INTERSECT", "nrbk", selection_type="NEW_SELECTION"
    )

    arcpy.management.CalculateField("rbc", "Typ", "'RBCNRBK'", "PYTHON3")

    print("✅ KROK 3 hotovo")
    return out_fc

# =========================================================
# KROK 4
# =========================================================

def step_4_cleanup(fc):

    all_fields = [f.name for f in arcpy.ListFields(fc)]

    fields_to_delete = [
        f for f in all_fields
        if f not in NGUP_FIELDS and f not in ["OBJECTID", "Shape"]
    ]

    if fields_to_delete:
        arcpy.management.DeleteField(fc, fields_to_delete)

    print("✅ KROK 4 hotovo")

# =========================================================
# KROK 5
# =========================================================

def step_5_export_final(fc):

    ensure_folder(FINAL_FOLDER)

    out_gpkg = os.path.join(FINAL_FOLDER, f"{LAYER_NAME}.gpkg")
    out_fc = out_gpkg + f"\\{LAYER_NAME}"

    ensure_gpkg(out_gpkg)
    delete_if_exists(out_fc)

    arcpy.management.CopyFeatures(fc, out_fc)

    print("✅ KROK 5 hotovo")
    print("Výstup:", out_gpkg)

# =========================================================
# MAIN
# =========================================================

def main():

    if START_FROM_SHP:
        source_fc = step_0_export_from_shp()
    else:
        source_fc = IN_FC_FROM_GPKG

    fc = step_1_create_structure(source_fc)
    step_2_fill_attributes(fc)

    fc = step_3_apply_intersect(fc)
    step_4_cleanup(fc)
    step_5_export_final(fc)

    print("\n🎯 HOTOVO")

if __name__ == "__main__":
    main()


