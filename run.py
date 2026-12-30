"""Print the main results and redraw the figures:  python run.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from fab import economics as eco, lithography as litho, yields as yl

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
VIOLET, GREY = "#5a2bd8", "#b9b5c9"
nodes = eco.load_nodes()

print("LITHOGRAPHY")
k1 = litho.k1_from_result(13, 13.5, 0.33)
print(f"  k1 fitted on 0.33 NA EUV: {k1:.3f}")
print(f"  predicted for 0.55 NA:    {litho.half_pitch(13.5, 0.55, k1):.1f} nm (published: 8 nm)")

print("YIELD")
d = yl.defects_from_yield(17.92, 0.80)
print(f"  early 5nm test chip, 80% yield on 17.92 mm2: {d:.2f} defects/cm2")
print(f"  same defect rate, 100 mm2 phone chip: {yl.poisson(100, d):.0%} yield")

print("COST: yield needed to match 28nm at 80% yield")
need = {n: eco.break_even_yield(nodes[n], nodes[28], 0.8) for n in nodes}
for n, y in need.items():
    print(f"  {n:>2} nm: {y:.0%}" + ("  (impossible)" if y > 1 else ""))

print("FACTORY: 50,000 wafers a month")
for n in (28, 7, 5):
    print(f"  {n:>2} nm: ${eco.factory_cost(nodes[n], 50_000) / 1e9:.1f} billion")

fig, ax = plt.subplots(figsize=(7, 4))
areas = range(10, 801, 10)
for dd, c in [(0.1, VIOLET), (0.5, "#8f6fe6"), (1.2, GREY)]:
    ax.plot(areas, [100 * yl.poisson(a, dd) for a in areas], color=c, lw=2.5)
    x = {0.1: 560, 0.5: 330, 1.2: 205}[dd]
    ax.annotate(f"{dd} defects/cm²", (x, 100 * yl.poisson(x, dd)), xytext=(10, 6),
                textcoords="offset points")
ax.set(xlabel="Chip area (mm²)", ylabel="Working chips (%)", ylim=(0, 100), xlim=(0, 800),
       title="Big chips need very clean factories")
fig.tight_layout(); fig.savefig("figures/yield.png", dpi=160)

fig, ax = plt.subplots(figsize=(7, 4))
shown = [n for n in need if n <= 28]
bars = ax.bar([f"{n} nm" for n in shown], [100 * need[n] for n in shown],
              color=[GREY if n == 28 else VIOLET for n in shown])
ax.bar_label(bars, fmt="%.0f%%", padding=3)
ax.set(ylabel="Yield needed (%)", ylim=(0, 100),
       title="Yield needed to match 28 nm on cost per transistor")
fig.tight_layout(); fig.savefig("figures/break_even.png", dpi=160)
