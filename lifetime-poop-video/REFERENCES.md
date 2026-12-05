# References and scientific notes

## Primary source

**Rose C, Parker A, Jefferson B, Cartmell E (2015).** *The Characterization of Feces and Urine:
A Review of the Literature to Inform Advanced Treatment Technology.* Critical Reviews in
Environmental Science and Technology 45(17): 1827–1879. doi:[10.1080/10643389.2014.1000761](https://doi.org/10.1080/10643389.2014.1000761)
(open access: [PMC4500995](https://pmc.ncbi.nlm.nih.gov/articles/PMC4500995/);
also in Cranfield CERES, [handle 1826/9736](https://dspace.lib.cranfield.ac.uk/handle/1826/9736)).

Values used, checked against the paper before rendering:

| Quantity | Paper (median, healthy adults, high-income settings) | Used in the film |
| --- | --- | --- |
| Faeces, wet mass | 128 g per person per day | 128 g/day |
| Urine volume | 1.42 L per person per day | 1.4 L/day (rounded, as narrated) |
| Faecal water content | ≈ 75 % | "≈ 75 % water" (science scene) |

Composition notes shown in the science scene (water, bacterial biomass, undigested fibre,
cells, bile pigments) follow the same review. Background on faecal sludge characterisation came from
the Eawag/Sandec faecal sludge methods book, chapter 7
([PDF](https://www.eawag.ch/fileadmin/Domain1/Abteilungen/sandec/publikationen/EWM/FS_Methods_Book/Ch07.pdf)).
The sanitation scene uses standard wastewater-treatment facts: screening, biological treatment by
microorganisms, disinfection, and anaerobic digestion of sludge into methane-rich biogas.

## Model assumptions (shown on screen)

* 80 years × 365 days (leap days ignored).
* **Childhood simplification:** adult daily medians applied to the whole lifetime. Babies and
  children produce less, so the film's totals are an upper-end, round-number estimate. The film
  says "roughly", and an on-screen footnote in the lifetime scene states the simplification
  ("adult median rate × 365 days × 80 years. Children produce less…").
* Individual output varies a lot with diet, fibre, fluid intake, climate and health. The
  paper reports wide ranges around these medians.

## Every number, derived (scripts/verify-facts.mjs → src/data/facts.json)

Mass is compared only with mass and volume only with volume.

| Result | Calculation | Value |
| --- | --- | --- |
| Lifetime faeces (mass) | 128 g × 365 × 80 | **3,737,600 g = 3,737.6 kg ≈ 3.74 t** |
| Lifetime urine (volume) | 1.4 L × 365 × 80 | **40,880 L = 40.88 m³** |
| SUVs (mass/mass) | 3,737.6 kg ÷ 1,870 kg (large SUV kerb mass) | **≈ 2.0** |
| Cement sacks (mass/mass) | 3,737.6 kg ÷ 50 kg | **74.75 ≈ 75** |
| Burgers (mass/mass) | 3,737,600 g ÷ 150 g | **≈ 24,917 ("nearly 25,000")** |
| Tanker loads (volume/volume) | 40,880 L ÷ 10,000 L | **4.088 (four full + 880 L)** |
| Bathtubs (volume/volume) | 40,880 L ÷ 150 L | **272.5 ≈ 273** |
| Half-litre bottles (volume/volume) | 40,880 L ÷ 0.5 L | **81,760** |
| Pool depth (volume ÷ area) | 40.88 m³ ÷ (8 m × 5 m) | **1.022 m** |

The narrated "four tonnes" in the hook is rounded up from 3.74 t (the film then says
"almost four metric tonnes" and shows 3,737.6 kg). In the tanker scene the neighbour's "five tanker
trucks" is a joke: four full tankers plus a small fifth one carrying the remaining 880 L.

## Narration

The master prompt's narration was trimmed slightly to fit the 3-minute Shorts limit. Character
dialogue is kept verbatim. The full spoken script, with its pronunciation markup, is in
`scripts/script.mjs`.
