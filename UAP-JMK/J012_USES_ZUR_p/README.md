Co dát na GitHub
👉 minimálně:
📁 repo
├── USES_pipeline_J012.py   ✅ tvůj skript
└── README.md               ✅ popis (to teď uděláme)


✅ README – HOTOVÝ TEXT (klidně zkopíruj)
🔷 Název
# NGÚP pipeline – J012_USES_ZUR_p (ÚSES ze ZÚR JMK)

🔷 Popis
Tento skript slouží k automatizovanému převodu dat ÚSES ze záměrů ZÚR Jihomoravského kraje
do struktury požadované Národním geoportálem územního plánování (NGÚP).

Pipeline provádí celý proces:
- výběr ÚSES prvků ze záměrů
- převod do GeoPackage
- vytvoření NGÚP struktury
- naplnění atributů
- výpočet prostorové logiky (RBCNRBK)
- vyčištění dat
- export finálního datasetu pro validátor NGÚP



🔷 Vstupní data
## Vstup

- SHP: Záměry ZÚR JMK
  - pole: KOD_ZUR (obsahuje prefixy NRBC, RBC, RK, K)


🔷 Výstup
## Výstup

- GeoPackage: J012_USES_ZUR_p.gpkg
- vrstva: J012_USES_ZUR_p

Dataset splňuje strukturu NGÚP:
- obsahuje pouze NGÚP atributy
- obsahuje typ RBCNRBK (pro průnik RBC a NRBK)


🔷 Pipeline kroky
## Postup pipeline

### 0) Výběr ÚSES
Filtrování prvků podle KOD_ZUR:
- NRBC
- RBC
- RK
- K

### 1) NGÚP struktura
Vytvoření atributů:
- CasH
- Typ
- Oznaceni
- Plati_od
- Vydal_*
- Aktu_*

### 2) Naplnění atributů
Hodnoty jsou doplněny:
- z pole KOD_ZUR
- z konstant (CasH, data, vydal)

### 3) Prostorová logika
Výpočet:
- RBC ∩ NRBK → Typ = RBCNRBK

### 4) Cleanup
Odstranění všech ne-NGÚP atributů

### 5) Export
Uložení finální vrstvy pro NGÚP validátor


🔷 Jak skript spustit
## Spuštění

1. Otevři ArcGIS Pro Notebook
2. Spusť skript USES_pipeline_J012.py
3. Výsledek je ve složce /final/

Volby:
- START_FROM_SHP = True → běží od SHP
- START_FROM_SHP = False → běží od existujícího GPKG


🔷 Struktura složek
## Struktura

/export        → výstup kroku 0
/transformace  → pracovní data
/intersect     → data po RBCNRBK
/final         → finální dataset pro NGÚP


🔷 Poznámky
## Poznámky

- NGÚP nevyžaduje úpravu pole Shape / OBJECTID
- RBCNRBK nelze zjistit z atributů – je dopočten prostorově
- Skript je opakovatelný a přepisuje výstupy

Autor: Markéta Zvardoňová

