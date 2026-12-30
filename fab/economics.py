"""Which node makes the cheapest working transistor?"""
import csv
from pathlib import Path

from .yields import gross_dies, poisson

DATA = Path(__file__).resolve().parent.parent / "data" / "nodes.csv"
WAFER_AREA_MM2 = 70_686


def load_nodes(path=DATA):
    with open(path, newline="") as f:
        return {int(r["node_nm"]): {k: float(v) for k, v in r.items() if k != "node_nm"}
                for r in csv.DictReader(f)}


def cost_per_billion(node, yield_fraction):
    """US dollars per billion working transistors, ignoring wafer-edge loss."""
    billions = node["density_mtr_per_mm2"] * WAFER_AREA_MM2 / 1000
    return node["wafer_price_usd"] / (billions * yield_fraction)


def break_even_yield(new, old, old_yield):
    """Yield the new node needs to match the old node's cost per transistor.

    Above 1 means it can never match.
    """
    return cost_per_billion(new, 1.0) / cost_per_billion(old, old_yield)


def cost_per_good_chip(node, transistors_billion, defects_per_cm2):
    """Same chip design (by transistor count) made on a given node."""
    area = transistors_billion * 1000 / node["density_mtr_per_mm2"]
    good = gross_dies(area) * poisson(area, defects_per_cm2)
    return node["wafer_price_usd"] / good if good else float("inf")


def factory_cost(node, wafers_per_month):
    """Capital needed, in US dollars, from the source's cost per yearly wafer."""
    return node["capex_per_wafer_per_year_usd"] * wafers_per_month * 12


__all__ = ["load_nodes", "cost_per_billion", "break_even_yield",
           "cost_per_good_chip", "factory_cost"]
