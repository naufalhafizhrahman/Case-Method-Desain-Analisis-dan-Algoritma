"""Optimasi komposisi bahan satu porsi Makan Bergizi Gratis (MBG).

Paket ini membandingkan tiga strategi Greedy (by profit, by weight, by density)
dengan Program Dinamis multitahap untuk memilih tepat satu bahan dari setiap
kelompok pangan "Isi Piringku" di bawah batas anggaran per porsi.
"""

from .model import Item, Instance, Solution
from .greedy import greedy, STRATEGIES
from .dp import dp_multistage, dp_table
from .bruteforce import brute_force

__all__ = [
    "Item",
    "Instance",
    "Solution",
    "greedy",
    "STRATEGIES",
    "dp_multistage",
    "dp_table",
    "brute_force",
]
