# Virtual Fab: what does it take to make an advanced chip?

By Deeptanshu

![tests](https://github.com/sahadeeptanshu100-tech/virtual-fab/actions/workflows/tests.yml/badge.svg)

Only a few companies can make chips at 7nm and below. This project asks why, using a small model of a chip factory and a 3D page you can play with. A second study designs a two-qubit quantum chip and asks how to make it tolerate imperfect manufacturing.

**[Explore a chip in 3D](https://sahadeeptanshu100-tech.github.io/virtual-fab/chip.html)**: zoom into a computer chip and a quantum chip, down to one transistor and one junction

**[Open the factory model](https://sahadeeptanshu100-tech.github.io/virtual-fab/)**: lithography, yield and cost

![Yield each node needs](figures/break_even.png)

## Main result

If a 28nm factory gets 80% working chips, a 7nm factory needs only about **41%** to match it on cost per transistor. 5nm needs about 42%, so it saves nothing more.

So cost per transistor alone doesn't keep new countries out of 7nm. That points to other barriers: access to the machines, the money to build, and the experience to reach good yield.

This uses 2020 price estimates for an experienced manufacturer. A newcomer would pay more.

## Second study: a two-qubit chip

Bigger qubit pads usually last longer. In this simulation, they stop being the best choice when two qubits sit close in frequency and the junctions vary from chip to chip. At 1% variation, a smaller pad cuts the error that 90% of chips beat by a factor of 4.3.

![Best pad size against junction spread](quantum/fig2_crossover.png)

This is a simulation result, not a measurement, and it has not been peer reviewed. Method, checks and limits are in [quantum/](quantum/), and the draft paper is in [paper/](paper/).

## What it models

| Part | Question | Method |
|---|---|---|
| `fab/lithography.py` | Can light print a line this small? | Rayleigh equation, pattern splitting |
| `fab/transistor.py` | Why did transistors go 3D? | Gated width per nanometre of wafer |
| `fab/yields.py` | How many chips work? | Poisson and Murphy models, Monte Carlo check |
| `fab/economics.py` | Which node gives the cheapest transistor? | Wafer price, density and yield |

## Checked against published numbers

| Check | Model | Published |
|---|---|---|
| Finest line, 0.55 NA EUV (k1 fitted on the 0.33 NA tool) | 7.8 nm | 8 nm [1] |
| Exposures for 7nm wiring with deep UV immersion | 2 | 2 [2] |
| 28nm factory, 50,000 wafers a month | $4.9 billion | about $11 billion (₹91,000 crore) for a project announced in India [6] |

The last one is a miss, by more than half. The source data gives equipment cost per wafer averaged over an established industry, not the cost of a first factory in a new country. Fixing this is the next step in [ROADMAP.md](ROADMAP.md).

## Run it

```bash
pip install -r requirements.txt
python run.py            # prints results and redraws the figures
(cd quantum && python run_study.py)   # the quantum study, about 20 minutes
python -m pytest         # runs the tests
```

Open `docs/chip.html` or `docs/index.html` in a browser for the 3D pages.

## Limits

- It does not model plasma chemistry, heat, stress, electron flow or random EUV errors.
- Exposure counts are lower bounds. Real processes add extra masks.
- The 3D models are illustrations, not simulations. Shapes are simplified and are not a real process recipe.
- Chip design cost, which is large at small nodes, is left out.
- "7nm" and "5nm" are names, not measurements. Their tightest wires are 20 and 14 nm wide.

## Sources

1. imec, [High-NA EUVL: a leap in resolution](https://www.imec-int.com/en/articles/high-na-euvl-next-major-step-lithography): 13 nm at 0.33 NA, 8 nm at 0.55 NA
2. WikiChip, [N7](https://en.wikichip.org/wiki/N7): 40 nm wire pitch, double patterning
3. Bouchoms et al., 2009, [38 nm half-pitch with 1.35 NA immersion](https://doi.org/10.1117/12.813649)
4. Khan and Mann, 2020, [AI Chips: What They Are and Why They Matter](https://cset.georgetown.edu/publication/ai-chips-what-they-are-and-why-they-matter/), tables 7 and 9: all of `data/nodes.csv`
5. AnandTech, 2019, [early 5nm yield report](https://anandtech.com/show/15219): about 80% yield; the 17.92 mm² chip area is the article's own estimate
6. Dholera fab project page, [status and facts](https://www.sir-dholera.com/megaprojects/tata-semiconductor-fab-dholera): ₹91,000 crore. The dollar figure is my conversion at about ₹83 to the dollar

## How this was made

The first version was made with an AI assistant (Claude). It wrote the code and pages, proposed the quantum question, ran those simulations and drafted the paper. I will record my own changes in [LOG.md](LOG.md).

Released under the MIT License.
