# Roadmap

**Research question:** what would a new chip-making country need to reach 7nm at a competitive cost?

## 1. Understand it (about 2 weekends)
- [ ] Work through the Rayleigh, Poisson and break-even equations by hand
- [ ] Change one input in each module, predict the result, then run it
- [ ] Trace every number in `data/nodes.csv` to the source table

Done when you can explain any function without notes.

## 2. Fix the factory cost (about 3 weekends)
The model gives $4.9 billion for a 28nm factory. A real project was announced at about $11 billion.
- [ ] Collect the announced cost and capacity of 6 to 10 real factories, with sources
- [ ] Fit a "first factory" multiplier and add it to `economics.py`
- [ ] Spread the cost over the wafers made, for different levels of use
- [ ] Recalculate the break-even yield. Does 7nm still win?

## 3. Add learning over time (about 2 weekends)
- [ ] Let defect density fall as more wafers are made
- [ ] Estimate how long a newcomer loses money before breaking even

## 4. Test how sure the answer is (about 2 weekends)
- [ ] Vary price, density and yield together with Monte Carlo
- [ ] Report a range, not one number

## 5. Share it
- [ ] Write a 4 to 6 page report with method, result and limits
- [ ] Ask a teacher or engineer to criticise it, and record what changed

## Optional
- [ ] Simulate etching with an open-source process simulator
- [ ] Design a tiny digital circuit with free tools, without paying to make it

## Quantum study
- [ ] Work through how pad size sets charging energy, and how junctions set frequency
- [ ] Change one input in `quantum/`, predict the result, then run it
- [ ] Read every reference in the draft paper
- [ ] Add a third qubit. Do small pads still win?
- [ ] Ask a physicist to check the method
