"""Pemuatan dataset bahan, perhitungan harga/gizi per porsi, dan skor gizi."""

from __future__ import annotations

import csv
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from .model import NUTRIENTS, Instance, Item

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEFAULT_CSV = DATA_DIR / "bahan.csv"

# Urutan tahap mengikuti pola "Isi Piringku"
GROUP_ORDER = ["Makanan Pokok", "Lauk Hewani", "Lauk Nabati", "Sayur", "Buah"]

# Angka Kecukupan Gizi harian (Permenkes RI No. 28 Tahun 2019)
AKG: Dict[str, Dict[str, float]] = {
    "7-9 tahun": {"energi": 1650, "protein": 40, "lemak": 55, "kh": 250, "serat": 23},
    "10-12 tahun (L)": {"energi": 2000, "protein": 50, "lemak": 65, "kh": 300, "serat": 28},
    "10-12 tahun (P)": {"energi": 1900, "protein": 55, "lemak": 65, "kh": 280, "serat": 27},
    "13-15 tahun (L)": {"energi": 2400, "protein": 70, "lemak": 80, "kh": 350, "serat": 34},
    "13-15 tahun (P)": {"energi": 2050, "protein": 65, "lemak": 70, "kh": 300, "serat": 29},
    "16-18 tahun (L)": {"energi": 2650, "protein": 75, "lemak": 85, "kh": 400, "serat": 37},
    "16-18 tahun (P)": {"energi": 2100, "protein": 65, "lemak": 70, "kh": 300, "serat": 29},
}

# Porsi makan siang MBG ditargetkan memenuhi 30-35% AKG; dipakai batas bawah 30%
MEAL_FRACTION = 0.30

# Zat gizi yang membentuk skor (keuntungan p) beserta bobotnya
SCORE_WEIGHTS = {"energi": 1 / 3, "protein": 1 / 3, "serat": 1 / 3}

# Skenario anggaran bahan per porsi (BGN, Februari 2026)
# Kebutuhan laki-laki dipakai untuk usia >= 10 tahun (kebutuhan tertinggi / kasus terberat)
SCENARIOS = {
    "SD kelas 1-3": {"akg": "7-9 tahun", "budget": 8000},
    "SD kelas 4-6": {"akg": "10-12 tahun (L)", "budget": 10000},
    "SMP": {"akg": "13-15 tahun (L)", "budget": 10000},
    "SMA": {"akg": "16-18 tahun (L)", "budget": 10000},
}


@dataclass
class Food:
    id: str
    nama: str
    kelompok: str
    harga_per_kg: float
    sumber_harga: str
    nama_tkpi: str
    per100: Dict[str, float]
    bdd: float
    porsi_g: List[float]


def load_foods(path: Optional[Path] = None) -> List[Food]:
    path = Path(path) if path else DEFAULT_CSV
    foods = []
    with open(path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if not row.get("id") or row["id"].startswith("#"):
                continue
            foods.append(
                Food(
                    id=row["id"],
                    nama=row["nama"],
                    kelompok=row["kelompok"],
                    harga_per_kg=float(row["harga_rp_per_kg"]),
                    sumber_harga=row["sumber_harga"],
                    nama_tkpi=row["nama_tkpi"],
                    per100={
                        "energi": float(row["energi_kkal"]),
                        "protein": float(row["protein_g"]),
                        "lemak": float(row["lemak_g"]),
                        "kh": float(row["kh_g"]),
                        "serat": float(row["serat_g"]),
                    },
                    bdd=float(row["bdd_persen"]),
                    porsi_g=[float(x) for x in row["porsi_g"].split(";")],
                )
            )
    return foods


def meal_target(akg_key: str, fraction: float = MEAL_FRACTION) -> Dict[str, float]:
    return {k: v * fraction for k, v in AKG[akg_key].items()}


def score(nutrients: Dict[str, float], target: Dict[str, float]) -> float:
    """Skor gizi aditif: rata-rata tertimbang persentase target per zat gizi."""
    return 100.0 * sum(w * nutrients[k] / target[k] for k, w in SCORE_WEIGHTS.items())


def portion_nutrients(food: Food, grams: float, nut_mult: float = 1.0) -> Dict[str, float]:
    edible = grams * food.bdd / 100.0
    return {k: food.per100[k] * edible / 100.0 * nut_mult for k in NUTRIENTS}


def make_item(food: Food, grams: float, target: Dict[str, float], price_mult: float = 1.0,
              nut_mult: float = 1.0, suffix: str = "") -> Item:
    nut = portion_nutrients(food, grams, nut_mult)
    price = food.harga_per_kg * price_mult * grams / 1000.0
    cost = int(round(price))
    return Item(
        name=f"{food.nama} {grams:g} g{suffix}",
        group=food.kelompok,
        cost=max(cost, 1),
        profit=round(score(nut, target), 6),
        mass_g=grams,
        nutrients=nut,
        price=price,
    )


def build_instance(foods: Sequence[Food], akg_key: str, budget: int,
                   groups: Optional[Sequence[str]] = None) -> Instance:
    target = meal_target(akg_key)
    present = [g for g in GROUP_ORDER if any(f.kelompok == g for f in foods)]
    groups = list(groups) if groups else present
    items = {g: [] for g in groups}
    for f in foods:
        if f.kelompok in items:
            for gr in f.porsi_g:
                items[f.kelompok].append(make_item(f, gr, target))
    return Instance(groups=groups, items=items, budget=budget)


def synthetic_instance(foods: Sequence[Food], n: int, akg_key: str, budget: int,
                       seed: int, price_spread: float = 0.20, nut_spread: float = 0.10) -> Instance:
    """Instans berukuran n yang dibangkitkan dari distribusi data riil.

    Setiap bahan sintetis = bahan riil acak pada kelompok yang sama, ukuran porsi
    acak dari pilihan porsinya, harga dikali U(1-a, 1+a) dan gizi dikali
    U(1-b, 1+b) untuk meniru variasi antar pemasok.
    """
    rng = random.Random(seed)
    target = meal_target(akg_key)
    groups = [g for g in GROUP_ORDER if any(f.kelompok == g for f in foods)]
    by_group = {g: [f for f in foods if f.kelompok == g] for g in groups}
    items = {g: [] for g in groups}
    for i in range(n):
        g = groups[i % len(groups)]
        f = rng.choice(by_group[g])
        gr = rng.choice(f.porsi_g)
        pm = rng.uniform(1 - price_spread, 1 + price_spread)
        nm = rng.uniform(1 - nut_spread, 1 + nut_spread)
        items[g].append(make_item(f, gr, target, pm, nm, suffix=f" #{i}"))
    return Instance(groups=groups, items=items, budget=budget)


def is_feasible(inst: Instance) -> bool:
    """Instans MCKP layak jika setiap kelompok berisi bahan dan jumlah harga termurah
    tiap kelompok tidak melebihi anggaran."""
    return all(inst.items[g] for g in inst.groups) and \
        sum(inst.min_cost(g) for g in inst.groups) <= inst.budget


def akg_percent(total: Dict[str, float], akg_key: str) -> Dict[str, float]:
    """Persentase pemenuhan target makan siang (30% AKG) per zat gizi."""
    target = meal_target(akg_key)
    return {k: 100.0 * total[k] / target[k] for k in NUTRIENTS}
