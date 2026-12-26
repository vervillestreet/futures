# Atlas 2126 • common elicitation protocol v1
As of 25 December 2026. Independent submissions only. Every analyst covers all 10 regions and 14 propositions, and investigates one region in depth. No reading other panel submissions. No global apocalypse or magic post-scarcity. Give your own best central assumptions including secular headwinds, with plausible reversals. Your lens is a challenge, not a mandated bias. All monetary amounts in constant 2015 USD at market exchange rates. Panel is a shared-model sensitivity exercise, not independent human experts or calibrated odds.

Before estimating, inspect data/anchors.csv and data/sources.json here, compute at least two derived comparisons from the CSV using code, and inspect the methodology in /home/drew/pequalsnp/research/ideas/andrew_1b.md sections 1-2, /home/drew/pequalsnp/research/sources/INDEX.md priorities, /home/drew/fiam/quarcc-black-fiam/quarcc-black/experiments/17_3/README.md ladder and /home/drew/quebec-expense-audit/README.md evidence rules. Apply relevant ideas for identification limits, benchmarks, regime dependence, missingness and provenance. No stock model transfer. Research your regional institutional context using public primary sources, via curl if necessary. Verify at least two specific relevant documents by actually reading them. Give URLs, document titles and the provision/fact used. Distinguish failures and avoid invented citations. Do not respond from prior impressions.

Return exactly TWO files research/panel/NN.json and research/panel/NN.md where NN is your assigned two digits. No other edits. JSON object {"id":"NN","lens":"short title","regions":[[...],...],"events":[...]}.
regions is 10 arrays ordered by region id 0 through 9. Read the actual member codes in anchors.csv. 0 Northern America incl Greenland, 1 Latin America & Caribbean incl Mexico, 2 Europe excluding Russia and Belarus, 3 Russia Belarus & Central Asia, 4 Middle East & North Africa incl Iran and Türkiye, 5 West & Central Africa, 6 East & Southern Africa, 7 South Asia excl Iran, 8 East Asia, 9 Southeast Asia & Oceania.
Each region row = [popTilt,g1,g2,defense,forceRatio,powerGrowth]. Six numeric values:
- popTilt from -1 (UN WPP 2024 Low) to 0 (Medium) to 1 (High). Linear blend toward variant, ramping from zero 2026 to full by 2050. After 2100 extend each blended path's average 2090–2100 log growth with 25y exponential decay.
- g1, g2 = annual real GDP per capita growth in percent in 2026–2050 and 2050–2126 respectively, common to region's countries. Range -2 to 6. Account for productivity convergence, institutional capacity, labor, capital, climate. Base is latest WDI real GDP per person carried to 2026.
- defense = long-run military expenditure target as % GDP in 2126 [0,12]. Country burdens approach it linearly from most recent reported share. A zero baseline stays zero.
- forceRatio = multiplier on current personnel per resident by 2126 [0.05,2]. Linear transition. Personnel series is stale and includes some paramilitaries. This is a headcount proxy, not effectiveness.
- powerGrowth = annual electricity use per capita growth % from 2026 to 2126 [-1,5]. Check 100y compounding against current comparators.
Missing inputs excluded, never imputed zeros. GDP/population, defense/GDP, electricity and headcount computed per member per country before averaging levels. No double counting for alliances.

events = 14 numbers 0–100, your subjective probability in percent that the following condition holds in 2126, in order. These are separate marginal questions, not mutually exclusive. Dates of transitions are illustrative and NOT elicited.
0 Greenland is sovereign outside the Danish realm.
1 Canada, US and Mexico retain separate sovereignty but have an enforceable common external industrial tariff for at least autos AND batteries.
2 Brazil Argentina Paraguay and Uruguay have a common currency with a single issuer.
3 France Germany Italy Belgium Netherlands Luxembourg share a federal treasury with direct taxation and majority budget votes.
4 Russia is no longer one polity controlling Moscow AND Vladivostok.
5 Mali Niger Burkina Faso have one federal government with direct taxation and common citizenship.
6 Kenya Uganda Tanzania Rwanda share one sovereign federation.
7 Israel and a sovereign Palestine have mutual recognition and a binding joint water authority.
8 India has higher real GDP than mainland China at fixed 2015 USD rates.
9 Taiwan remains self-governed outside Beijing's effective political control.
10 Both Koreas share a binding joint legislature or are a unified state.
11 Indonesia Malaysia Singapore Vietnam Philippines and Thailand share binding mutual defense obligations.
12 Tuvalu Kiribati and Marshall Islands retain international statehood and share a treaty guaranteeing residence abroad to all three peoples.
13 A treaty binds Brazil Colombia Peru and Ecuador to a common, independently audited, sanction-backed Amazon clearing limit.

Markdown 700–1300 words. Include reproducible numeric evidence with years and ISO codes, explain assumptions and show an endpoint arithmetic check, a deep regional political argument with named coalition, opposition, money, law, sequence, threshold, alternative and falsifier, plus succinct rationales for the other probabilities. Show what would change your mind. No fake certainty. Check JSON shapes and numeric ranges yourself. Tool work and evidence are mandatory, delay for delay's sake is not. If a tool is blocked, record exactly what could not be checked. Do not launch agents, change project setup, or use any private external data.

## Additional sovereignty ballot, requested by the user
Also supply a "states" array in the same JSON, seven percentage probabilities of the condition holding in 2126 in this order. (0) Scotland sovereign outside UK, (1) Québec sovereign outside Canada, (2) Bougainville sovereign outside Papua New Guinea, (3) Somaliland sovereign outside Somalia and recognized by a majority of UN members, (4) Catalonia sovereign outside Spain, (5) Northern Ireland forms part of a united sovereign Ireland, (6) New Caledonia sovereign outside France. Independence means effective self-government and broad external recognition as a state, including sovereign free association. Give a short specific reason for each and check at least one relevant primary constitutional or referendum document. These are marginal assessments not conditional on another ballot passing. Keep events length 14. Additional words allowed.
