#!/usr/bin/env python3
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = "2026-10-24T232431.842267Z-e6b49e89"
YEARS = range(2020, 2026)

# Ordre du projet  : on retrouve ainsi les memes CSV a la comparaison.
TABLES = {
    "developers": "data/developers.csv",
    "git_pushes": "data/git_pushes.csv",
    "economy_collaborators": "data/economy_collaborators.csv",
    "languages": "data/languages.csv",
    "licenses": "data/licenses.csv",
    "topics": "data/topics.csv",
    "repositories": "data/repositories.csv",
    "organizations": "data/organizations.csv",
    "distinct_dataset_counts_by_quarter_by_economy": "representativeness_data/distinct_dataset_counts_by_quarter_by_economy.csv",
    "distinct_economy_counts_by_quarter_by_dataset": "representativeness_data/distinct_economy_counts_by_quarter_by_dataset.csv",
}
CODE_COLUMNS = ("iso2_code", "source", "destination")
OVERRIDE_COLUMNS = {
    "github_code", "wb_iso3", "ne_adm0_a3", "reviewed_by",
    "reviewed_on", "reason", "source_url",
}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_wb(folder):
    rows = []
    for page in sorted(folder.glob("page-*.json")):
        rows.extend(json.loads(page.read_text(encoding="utf-8"))[1])
    return rows


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def check_raw_files():
    manifest = json.loads((ROOT / "data/metadata/snapshot.json").read_text())
    bad = []
    for name, record in manifest["files"].items():
        path = ROOT / record["path"]
        if not path.is_file() or sha256(path) != record["sha256"]:
            bad.append(name)
    if bad:
        raise SystemExit("Fichiers bruts absents ou modifiés : " + ", ".join(bad))
    print(f"Sources vérifiées : {len(manifest['files'])} fichiers, empreintes SHA-256 identiques.")


def valid_iso2(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Z]{2}", value) is not None


def is_aggregate(economy):
    return economy["region"]["id"] == "NA"


def load_overrides():
    path = ROOT / "config/geography_overrides.csv"
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if set(reader.fieldnames or []) != OVERRIDE_COLUMNS:
            raise SystemExit("En-tête incorrect dans config/geography_overrides.csv")
        overrides = {}
        for row in reader:
            code = row["github_code"]
            valid = (
                valid_iso2(code)
                and code not in overrides
                and (row["wb_iso3"] or row["ne_adm0_a3"])
                and all(row[k] for k in ("reviewed_by", "reviewed_on", "reason", "source_url"))
                and re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["reviewed_on"])
                and row["source_url"].startswith("https://")
            )
            if not valid:
                raise SystemExit(f"Override invalide ou insuffisamment documenté : {code}")
            overrides[code] = row
    return overrides


def geographic_matches(codes, economies, features):
    wb = defaultdict(list)
    ne = defaultdict(list)
    individuals = [e for e in economies if not is_aggregate(e)]
    for economy in individuals:
        wb[economy["iso2Code"]].append(economy)
    for feature in features:
        props = feature["properties"]
        field = "ISO_A2" if valid_iso2(props.get("ISO_A2")) else "ISO_A2_EH"
        if valid_iso2(props.get(field)):
            ne[props[field]].append(props)

    overrides = load_overrides()
    individual_ids = {e["id"] for e in individuals}
    feature_ids = {f["properties"]["ADM0_A3"] for f in features}
    for code, override in overrides.items():
        if override["wb_iso3"] and override["wb_iso3"] not in individual_ids:
            raise SystemExit(f"Cible World Bank invalide dans l'override : {code}")
        if override["ne_adm0_a3"] and override["ne_adm0_a3"] not in feature_ids:
            raise SystemExit(f"Cible Natural Earth invalide dans l'override : {code}")

    matches, unmatched = [], []
    # Un code ambigu reste sans jointure plutot que de choisir un pays au hasard.
    for code in sorted(codes):
        wb_candidates = list(wb[code])
        ne_candidates = list(ne[code])
        wb_method, ne_method = "iso2_exact", "ISO_A2"
        override = overrides.get(code, {})
        if override.get("wb_iso3"):
            wb_candidates = [e for e in individuals if e["id"] == override["wb_iso3"]]
            wb_method = "reviewed_override"
        if override.get("ne_adm0_a3"):
            ne_candidates = [f["properties"] for f in features
                             if f["properties"]["ADM0_A3"] == override["ne_adm0_a3"]]
            ne_method = "reviewed_override"

        wb_match = wb_candidates[0] if len(wb_candidates) == 1 else {}
        ne_match = ne_candidates[0] if len(ne_candidates) == 1 else {}
        if ne_match and ne_method != "reviewed_override" and not valid_iso2(ne_match["ISO_A2"]):
            ne_method = "ISO_A2_EH_fallback"
        matches.append({
            "github_code": code,
            "wb_iso3": wb_match.get("id", ""),
            "wb_iso2": wb_match.get("iso2Code", ""),
            "ne_adm0_a3": ne_match.get("ADM0_A3", ""),
            "ne_iso_a2": ne_match.get("ISO_A2", ""),
            "ne_iso_a2_eh": ne_match.get("ISO_A2_EH", ""),
            "wb_method": wb_method if wb_match else "unmatched",
            "ne_method": ne_method if ne_match else "unmatched",
        })
        for target, candidates in (("world_bank", wb_candidates), ("natural_earth", ne_candidates)):
            if len(candidates) != 1:
                unmatched.append({
                    "github_code": code,
                    "target": target,
                    "reason": "ambiguous" if candidates else "no_code_match",
                })
    return matches, unmatched


def prepare_github(tables, matches, out):
    by_code = {row["github_code"]: row for row in matches}
    for name, rows in tables.items():
        fields = ["developer_accounts" if f == "developers" else
                  "github_code" if f == "iso2_code" else f for f in rows[0]]
        code_fields = [f for f in CODE_COLUMNS if f in rows[0]]
        for field in code_fields:
            prefix = "" if field == "iso2_code" else field + "_"
            fields.extend([prefix + "wb_iso3", prefix + "ne_adm0_a3"])

        prepared = []
        for row in rows:
            item = {("developer_accounts" if key == "developers" else
                     "github_code" if key == "iso2_code" else key): value
                    for key, value in row.items()}
            for field in code_fields:
                prefix = "" if field == "iso2_code" else field + "_"
                match = by_code[row[field]]
                item[prefix + "wb_iso3"] = match["wb_iso3"]
                item[prefix + "ne_adm0_a3"] = match["ne_adm0_a3"]
            if int(row["year"]) in YEARS:
                prepared.append(item)
        write_csv(out / f"{name}.csv", fields, prepared)


def prepare_population(economies, population, out):
    economy_by_iso2 = {e["iso2Code"]: e for e in economies}
    regular, aggregates, coverage = [], [], []
    observed = {}
    for row in population:
        economy = economy_by_iso2[row["country"]["id"]]
        item = {
            "wb_iso3": economy["id"],
            "wb_iso2": economy["iso2Code"],
            "year": int(row["date"]),
            "population": row["value"],
        }
        if is_aggregate(economy):
            aggregates.append({**item, "name": economy["name"],
                               "reason": "WB_region_NA_aggregate"})
        else:
            regular.append(item)
            observed[(item["wb_iso3"], item["year"])] = item

    # Une année sans ligne dans l'API doit quand même figurer dans la couverture.
    for economy in economies:
        if is_aggregate(economy):
            continue
        for year in YEARS:
            item = observed.get((economy["id"], year))
            if item is None:
                status = "absent_observation"
            elif item["population"] is None:
                status = "missing_value"
            else:
                status = "observed"
            coverage.append({"wb_iso3": economy["id"], "year": year, "status": status})

    regular.sort(key=lambda r: (r["wb_iso3"], r["year"]))
    write_csv(out / "population.csv", ["wb_iso3", "wb_iso2", "year", "population"], regular)
    write_csv(out / "population_coverage.csv", ["wb_iso3", "year", "status"], coverage)
    fields = ["wb_iso3", "wb_iso2", "year", "population", "name", "reason"]
    write_csv(out / "excluded_wb_aggregates.csv", fields, aggregates)


def prepare_coverage(tables, out):
    rows = []
    for name, table in tables.items():
        counts = Counter()
        geography_fields = [f for f in CODE_COLUMNS if f in table[0]]
        for row in table:
            year, quarter = int(row["year"]), int(row["quarter"])
            if year not in YEARS:
                continue
            # Un flux renseigne à la fois la source et la destination.
            row_codes = {row[f] for f in geography_fields} or {""}
            for code in row_codes:
                counts[(code, year, quarter)] += 1
        table_codes = sorted({code for code, _, _ in counts}) or [""]
        for code in table_codes:
            for year in YEARS:
                for quarter in range(1, 5):
                    published = counts[(code, year, quarter)]
                    rows.append({
                        "table": name, "github_code": code, "year": year, "quarter": quarter,
                        "published_rows": published,
                        "status": "published" if published else "absent_observation",
                    })
    fields = ["table", "github_code", "year", "quarter", "published_rows", "status"]
    write_csv(out / "github_coverage.csv", fields, rows)


def compare_with_reference(out):
    reference = ROOT / "data/prepared"
    different = []
    for path in sorted(reference.glob("*.csv")):
        generated = out / path.name
        if not generated.exists() or sha256(path) != sha256(generated):
            different.append(path.name)
    return different


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "outputs/prepared")
    parser.add_argument("--allow-changes", action="store_true",
                        help="ne pas bloquer si les CSV diffèrent de la référence")
    args = parser.parse_args()
    out = args.output.resolve()
    check_raw_files()

    github_root = ROOT / "data/raw/github" / SNAPSHOT
    tables = {name: read_csv(github_root / relative) for name, relative in TABLES.items()}
    codes = {row[field] for rows in tables.values() for row in rows
             for field in CODE_COLUMNS if field in row}
    wb_root = ROOT / "data/raw/world_bank" / SNAPSHOT
    economies = read_wb(wb_root / "economies")
    population = read_wb(wb_root / "population")
    ne_path = ROOT / "data/raw/natural_earth" / SNAPSHOT / "geojson/ne_10m_admin_0_countries.geojson"
    features = json.loads(ne_path.read_text(encoding="utf-8"))["features"]

    matches, unmatched = geographic_matches(codes, economies, features)
    out.mkdir(parents=True, exist_ok=True)
    for old_file in out.glob("*.csv"):
        old_file.unlink()
    prepare_github(tables, matches, out)
    prepare_population(economies, population, out)
    write_csv(out / "geographic_correspondences.csv", list(matches[0]), matches)
    write_csv(out / "unmatched_github_codes.csv", ["github_code", "target", "reason"], unmatched)
    prepare_coverage(tables, out)

    different = compare_with_reference(out)
    report = {
        "snapshot": SNAPSHOT,
        "reference_preparation": "b41a504449cfd615",
        "csv_files": len(list(out.glob("*.csv"))),
        "unmatched_rows": len(unmatched),
        "identical_to_reference": not different,
        "different_files": different,
    }
    report_path = out.parent / "preparation_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if different and not args.allow_changes:
        raise SystemExit("CSV différents de la référence : " + ", ".join(different))
    print(f"Préparation terminée : {len(list(out.glob('*.csv')))} CSV dans {out}")
    print("Comparaison avec la référence : " + ("identique" if not different else "différente"))


if __name__ == "__main__":
    main()
