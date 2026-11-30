# Seed-data

Startdata voor de database, verzameld in november 2026.

| Bestand | Rijen | Inhoud |
| --- | --- | --- |
| `spots.csv` | 84 | Kitespots (stad/omgeving) met minstens één IKO-gecertificeerde school, met coördinaten, beste maanden, windtype, watertype en niveau. |
| `iko_scholen.csv` | 128 | IKO-scholen per spot, met link naar hun IKO-pagina. Koppelt via `spot_id` aan `spots.csv`. |
| `kitereisorganisaties.csv` | 18 | Reisorganisaties met land van herkomst, bestemmingen, niveaus en vanaf-prijs. |

**Let op:** de condities in `spots.csv` (beste maanden, wind, niveau) zijn aannames op basis van algemene kitekennis (kolom `bron_condities`). In stap 3 vervangen we die door echte windstatistieken. De lijst is ook nog niet volledig.

De CSV's zijn opgeslagen als UTF-8 met BOM (Excel-export). Lees ze in Python met `encoding="utf-8-sig"`.
