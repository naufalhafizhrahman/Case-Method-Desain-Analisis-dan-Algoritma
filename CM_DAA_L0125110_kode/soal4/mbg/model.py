"""Struktur data dasar: bahan per porsi, instans persoalan, dan solusi."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Sequence

NUTRIENTS = ("energi", "protein", "lemak", "kh", "serat")


@dataclass(frozen=True)
class Item:
    """Satu pilihan bahan pada satu ukuran porsi.

    cost   : harga porsi dalam rupiah (bobot w pada knapsack)
    profit : skor gizi porsi (keuntungan p pada knapsack)
    """

    name: str
    group: str
    cost: int
    profit: float
    mass_g: float = 0.0
    nutrients: Dict[str, float] = field(default_factory=dict, hash=False, compare=False)
    price: float = 0.0  # harga porsi sebelum dibulatkan ke rupiah

    @property
    def density(self) -> float:
        """Rasio p/w; memakai harga sebelum pembulatan agar porsi berbeda dari
        bahan yang sama memiliki densitas yang sama (tidak terganggu pembulatan)."""
        w = self.price if self.price > 0 else self.cost
        return self.profit / w if w > 0 else float("inf")


@dataclass
class Instance:
    """Persoalan multitahap: tahap k = kelompok pangan ke-k."""

    groups: List[str]
    items: Dict[str, List[Item]]
    budget: int

    @property
    def n(self) -> int:
        return sum(len(self.items[g]) for g in self.groups)

    def all_items(self) -> List[Item]:
        return [it for g in self.groups for it in self.items[g]]

    def min_cost(self, group: str) -> int:
        return min(it.cost for it in self.items[group])


@dataclass
class Solution:
    algorithm: str
    chosen: List[Item]
    feasible: bool
    meta: Dict[str, float] = field(default_factory=dict)

    @property
    def total_cost(self) -> int:
        return sum(it.cost for it in self.chosen)

    @property
    def total_profit(self) -> float:
        return sum(it.profit for it in self.chosen)

    def total_nutrients(self) -> Dict[str, float]:
        tot = {k: 0.0 for k in NUTRIENTS}
        for it in self.chosen:
            for k in NUTRIENTS:
                tot[k] += it.nutrients.get(k, 0.0)
        return tot

    def by_group(self, groups: Sequence[str]) -> Dict[str, Item]:
        return {it.group: it for it in self.chosen if it.group in groups}
