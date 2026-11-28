# Graph Report - strategy  (2026-11-28)

## Corpus Check
- Corpus is ~14,856 words - fits in a single context window. You may not need a graph.

## Summary
- 278 nodes · 757 edges · 8 communities
- Extraction: 80% EXTRACTED · 20% INFERRED · 0% AMBIGUOUS · INFERRED: 153 edges (avg confidence: 0.9)
- Token cost: 138,509 input · 0 output

## Community Hubs (Navigation)
- Briefing and Eval Checklist
- Pitch, Novelties and Atenos Model
- Rehearsal Engine Core
- Actor Definitions
- Early Brainstorm and Sponsors
- LLM Client
- Grounding Check
- Assumptions Registry and Critique

## God Nodes (most connected - your core abstractions)
1. `World` - 32 edges
2. `build_actors()` - 27 edges
3. `Assumptions` - 26 edges
4. `Vireon mock data set (31 CSVs, case date 2026-11-23)` - 23 edges
5. `State` - 22 edges
6. `prompt_atenos: Strategic Response Rehearsal` - 21 edges
7. `build_issues()` - 19 edges
8. `Early brainstorm: Prompt Strategy hackathon pre-brief (archived)` - 17 edges
9. `case_figures()` - 16 edges
10. `Pitch, strengths and positioning` - 16 edges

## Surprising Connections (you probably didn't know these)
- `Watermelon projects (green outside, red inside)` --semantically_similar_to--> `Finding: Brno tripwire fired unrecorded (372/368 h vs 400 h; register says 410 h)`  [INFERRED] [semantically similar]
  docs/archive/early-brainstorm.md → README.md
- `Distance to failure (adversarial search for smallest breaking actor moves)` --semantically_similar_to--> `What-would-have-to-be-true ratio (SEA needs >=2.45x share points per euro vs US)`  [INFERRED] [semantically similar]
  docs/ROADMAP.md → README.md
- `Rule: build on data the sponsor already has, prove it with a measured number` --rationale_for--> `prompt_atenos: Strategic Response Rehearsal`  [INFERRED]
  docs/archive/early-brainstorm.md → README.md
- `Early brainstorm: Prompt Strategy hackathon pre-brief (archived)` --conceptually_related_to--> `Prompt Strategy Hackathon (Aaltoes, Espoo, 28-29 Nov 2026)`  [INFERRED]
  docs/archive/early-brainstorm.md → README.md
- `Facts we stand on (from the Vireon data)` --conceptually_related_to--> `Finding: US adds ~2x demand in euros (+EUR 98M/yr vs SEA +EUR 48M/yr)`  [INFERRED]
  docs/PITCH.md → README.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Atenos decision register chain (decisions -> assumptions -> instruments -> readings -> follow-ups)** — docs_pitch_atenos_decision_model, vireon_data_vireon_data_readme_decisions_csv, vireon_data_vireon_data_readme_assumptions_csv, vireon_data_vireon_data_readme_instruments_csv, vireon_data_vireon_data_readme_instrument_readings_csv, vireon_data_vireon_data_readme_follow_ups_csv [INFERRED 0.85]
- **Findings the code surfaces from the Vireon data** — readme_brno_tripwire_fired, readme_contradictory_tariff_assumptions, readme_incentive_plan_conflict, readme_us_demand_larger, readme_lead_time_losses, readme_price_protection_customers, readme_overdue_follow_ups, readme_tariff_deal_ship_dates, readme_what_would_have_to_be_true_ratio [EXTRACTED 1.00]
- **Non-gimmick novelties (backtest, cross-decision check, signposts, distance to failure)** — docs_roadmap_backtest_vireon_history, docs_roadmap_cross_decision_conflict_check, docs_roadmap_branch_map_signposts, docs_roadmap_distance_to_failure [EXTRACTED 1.00]

## Communities (8 total, 0 thin omitted)

### Community 0 - "Briefing and Eval Checklist"
Cohesion: 0.08
Nodes (32): main(), build_issues(), Issue, score(), case_figures(), check(), inject(), mutation_test() (+24 more)

### Community 1 - "Pitch, Novelties and Atenos Model"
Cohesion: 0.07
Nodes (55): Atenos decision-monitoring model (decisions -> assumptions -> instruments -> readings -> tripwires -> follow-ups), Facts we stand on (from the Vireon data), Anticipated judge questions, June 2025 US pump surcharge episode (8% then 12%; lost-on-price 14% -> 33-40% -> 50%), Leadership usage flow (before / in / after the meeting), One-line pitch: Vireon is betting the tariff stays low and stays high, Pitch, strengths and positioning, Typical entry (LLM personas chat for a few rounds, then a summary) (+47 more)

### Community 2 - "Rehearsal Engine Core"
Cohesion: 0.10
Nodes (33): Rehearsal round loop (move -> actors react -> world update -> company responds -> surprises), Actor, common_context(), dumps(), system_prompt(), Assumptions, breakeven_tariff_end(), val() (+25 more)

### Community 3 - "Actor Definitions"
Cohesion: 0.12
Nodes (29): _brno_apply(), _brno_brief(), _brno_offline(), build_actors(), clamp(), customer_actor(), apply(), brief() (+21 more)

### Community 4 - "Early Brainstorm and Sponsors"
Cohesion: 0.10
Nodes (28): Atenos (AI-centred management startup), Idea 2: Atenos bad-news channel ('Who killed Nokia?'), Bahn Desk (past winner; caught 10 of 13 planted problems), Early brainstorm: Prompt Strategy hackathon pre-brief (archived), Eevo by Upright (expected-value decision API), Maritime (always-on agent computers, side prize), Hackathon plan and pitch structure (problem -> live demo -> measured number -> revenue math), Rejected earlier ideas (Viran Marketplace, consortium matching, pooled export launches, lost-quote recovery, Atenos mandates/forecasting) (+20 more)

### Community 5 - "LLM Client"
Cohesion: 0.16
Nodes (7): chat(), chat_json(), chat_many(), one(), _extract_json(), LLMError, _post()

### Community 6 - "Grounding Check"
Cohesion: 0.33
Nodes (6): check(), _claims(), _ignorable(), _numbers(), rate(), _variants()

### Community 7 - "Assumptions Registry and Critique"
Cohesion: 0.29
Nodes (3): Critique -> status table (weaknesses and fixes), Per-customer agents (11 US accounts, each seeing peers' moves), A

## Knowledge Gaps
- **7 isolated node(s):** `Finding: overdue follow-ups, incl. tariff-exposure list due before the tariff meeting`, `Risto Siilasmaa`, `Vertailutaulukko (Finnish tender award comparison table)`, `Vuori & Huy research on Nokia (middle-manager fear filtered bad news)`, `Yövahti` (+2 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 59 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `prompt_atenos: Strategic Response Rehearsal` connect `Pitch, Novelties and Atenos Model` to `Briefing and Eval Checklist`, `Rehearsal Engine Core`, `Actor Definitions`, `Early Brainstorm and Sponsors`, `LLM Client`, `Grounding Check`, `Assumptions Registry and Critique`?**
  _High betweenness centrality (0.214) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `World` (e.g. with `build_actors()` and `common_context()`) actually correct?**
  _`World` has 21 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Finding: overdue follow-ups, incl. tariff-exposure list due before the tariff meeting`, `Risto Siilasmaa`, `Vertailutaulukko (Finnish tender award comparison table)` to the rest of the system?**
  _7 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Briefing and Eval Checklist` be split into smaller, more focused modules?**
  _Cohesion score 0.08234126984126984 - nodes in this community are weakly interconnected._
- **Why does `Vireon mock data set (31 CSVs, case date 2026-11-23)` connect `Pitch, Novelties and Atenos Model` to `Briefing and Eval Checklist`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Are the 22 inferred relationships involving `build_actors()` (e.g. with `_brno_apply()` and `_brno_brief()`) actually correct?**
  _`build_actors()` has 22 INFERRED edges - model-reasoned connections that need verification._
- **Should `Pitch, Novelties and Atenos Model` be split into smaller, more focused modules?**
  _Cohesion score 0.07017543859649122 - nodes in this community are weakly interconnected._