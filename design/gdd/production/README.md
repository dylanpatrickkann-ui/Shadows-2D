# Book One production register

**Status: started 2026-12-07.** The register turns the approved Book One design into a list of buildable units, so
that development can pick the next unit, see what blocks it and track it to a playable level. It adds no design: every
row points at the document that defines it, and that document stays the authority.

- **Register:** [units.csv](units.csv), one row per scene unit in play order (182 rows at the start).
- **Report and checks:** `python tools/production_report.py` (prints OK or the errors; `--write` saves
  `build/production_status.md`; `--act 3` reports on one act).
- **Brief template:** [brief_template.md](brief_template.md).

## Where the rows come from

| Group | Units | Source of truth |
|---|---|---|
| Act I | 1.00–1.21 | [campaign_map.md](../campaign_map.md) Act I, the Act I briefs in [briefs/](../briefs/) |
| Act II prelude | 2.01–2.17 | [campaign_map.md](../campaign_map.md) Act II Part 1: the fall, Tulio's ship, Alex's cell, Couronne, up to Sophetia meeting Tulio and Gretta. These stay the canon anchors before the hubs. |
| Act II hubs | E1–E5, A1–A5, S1–S5 and their 76 quests (`E2.q4` = Evan's second hub, quest 4) | [mardenne_hub_outline.md](../mardenne_hub_outline.md), structure in [mardenne_five_hub_structure.md](../mardenne_five_hub_structure.md) |
| Act III Kantsville | K01–K19 | [kantsville_act3_outline.md](../kantsville_act3_outline.md) |
| Act IV Pursuit | P01–P14 | [pursuit_act4_outline.md](../pursuit_act4_outline.md) |
| Act V Gate | G01–G19 | [gate_act5_outline.md](../gate_act5_outline.md) |
| Side quests, Acts III–V | K.q1–K.q9, P.q1–P.q4, G.q1–G.q4 | [acts3-5_side_quests.md](../acts3-5_side_quests.md) |

Unit ids are planning labels, not level ids. A unit gets a `level_id` only when it is registered with `tools/new.py`;
several units can share one level (the Fang's Point units 1.16–1.21 will, and so does 1.04 inside `level1_errand`).

## Columns

| Column | Meaning |
|---|---|
| `seq` | Play order (increasing). Act II hubs are listed route by route; they are played in five tiers (see below). |
| `unit_id`, `act`, `group` | As above. |
| `lead` | Who the player controls (`—` for cinematics; Emera/Rose/Gretta for vignettes). |
| `kind` | level · hub · quest · boss · cinematic · vignette · dialogue · interlude · group scene · cut (a `/` joins two). |
| `role` | mandatory · optional · tbd (the outline has not said; the first hubs' non-boss quests are tbd). |
| `boss` | `regional` for a hub's capping boss, `optional` for an optional boss, otherwise the boss reference (B01–B07…). |
| `design` | A approved · P proposal · C canon, as tagged in the source document. |
| `design_doc`, `brief` | Where the unit is defined; its level brief once one exists. |
| `level_id` | The `content/levels/` folder once registered. |
| `status` | cut → planned → designed → briefed → registered → partial → built → tested. |
| `blockers` | Engine (E#), art, bestiary or decision items that stop the next step. |

## Workflow

1. **Brief.** Copy [brief_template.md](brief_template.md) to `design/gdd/briefs/<working_label>.md`, fill it from the
   unit's outline section and the chapter plan, set `brief` and `status = briefed`.
2. **Author approval.** Nothing in a brief becomes canon or locked without the author ([P] stays [P]).
3. **Register.** `python tools/new.py level <id> --name "..."`, move the brief to `content/levels/<id>/brief.md`
   (update the `brief` column), set `level_id` and `status = registered`, add the TRACKER.csv row.
4. **Build.** `partial` while integrated with gaps, `built` when it plays end to end and TRACKER says integrated,
   `tested` when the harness covers it. `python tools/production_report.py` warns when the register and TRACKER.csv
   disagree.
5. Keep `blockers` current; the report lists every blocked unit.

`content/campaigns/book_one.campaign.json` still lists three levels. Syncing it with the built chain is engine work
(GDD §11 step 2) and is not changed here.

**Act II prelude (2026-12-29):** all 17 units have their final words and staged scenes; they stay `partial` until the missing art is in and the author has
reviewed them (`design/levels/act2/FINISHED.md`).

**Act II (2026-12-26):** all 17 prelude units, 15 hubs and 76 hub quests are playable greyboxes, so they are `partial`:
placeholder text, stand-in characters and enemies, draft numbers. They become `built` when their art and dialogue are in. Coverage,
art needs and blockers per level: [design/levels/act2/](../../levels/act2/README.md).

## Superseded rows in the campaign map

On 2026-12-07 the author approved the five-hubs-per-lead Act II and full outlines for Acts III–V. The campaign map's
Act II Part 2 and its Act III–V tables predate them. Where each old row went (best match, for finding things; the
outlines decide):

| Old unit (campaign map) | Now |
|---|---|
| 2.18 refugee caravan, B09 Gareth | S1 Refugee Camp; Gareth is the S4 boss (S4.q2) |
| 2.19 road bandits, B10, Devour | A1 Alainne, A1.q1 |
| 2.20–2.22 forest patrol, Rainoc's camp, training | E1 First Camp; sparring is E1.q1 |
| 2.23 Remereux's tower (optional) | Not placed in the hub outline yet |
| 2.24 camp evening, the chain gift | E2.q4 A Piece of Home |
| 2.25 blindfold trial (B-T) | Open: folded into E1's sparring, moved or kept (hub outline, integration questions) |
| 2.26 the deer, the scout | E4 opening cinematic and E4.q1 The Night Watch |
| 2.27 second town inn, Rose's pistol | A2 Calais (the Refuge cinematic) |
| 2.30 villages, the pull | A5 Mireval |
| 2.31 Roadwarden checkpoint (B-R) | A5.q2 The Long Way Home |
| 2.32 Fort Arres, B12 Warhawk | S3 Fort Grossir, S3.q1 (Fort Grossir replaces the name Fort Arres) |
| 2.33 Imperial camp, Monte's map | S5 Captain Monte's Encampment |
| 3.1 Mays's pitch · 3.5 camp before the ritual | E5.q1 An Invitation · E5.q5 The Guy Who Saved Me |
| 3.2 · 3.3 · 3.4 | K01 · K02, K03, K05 · K04 |
| 3.6 ritual · 3.7 Mist pulse | K06, K07 · K08, K09 |
| 3.8 serpent (B07) · 3.10 breach (B03) | K10 · K12 |
| 3.11 Honeyed Ham · 3.13 escape | K13–K15 · K17–K19 |
| 4.1–4.9 | P01 campfire · P02 · P03 "D-dad?" · P04 sensor · P05 · P06–P07 Mouselles · P08–P10 Mist crossing · P11 bunker · P12–P14 bunker entry |
| 5.1 labs · 5.2 descent · 5.3 skate | G01–G02 · G03–G04 · G05 |
| 5.4 void · 5.5 Rainoc (B04) · 5.6 Case | G06 · G07 · G08 (now in the mandatory sequence) |
| 5.7 journal · 5.8 Gate dais · 5.9 standoff | G10 · G12 · G13 |
| 5.10 Alex (B05) · 5.11 Yarth (B06) · 5.12–5.13 | G14 · G16 · G17–G19 |

## Open questions this register does not settle

- **Act II play order: decided 2026-12-26.** Five tiers; the player picks the order inside a tier and nobody enters hub N+1 before
  all three leads have finished hub N. Hubs are listed by route here.
- **Role of first-hub quests** (E1, A1, S1): the outline does not say which besides the boss quest are mandatory.
- **Shared Couronne geography** between routes, and the blindfold trial's fate (hub outline, integration questions).

These are recorded once, as blockers, in [open_decisions.json](open_decisions.json) (`hub_interleaving`,
`first_hub_mandatory_quests`, `blindfold_trial`); `./shadows campaign check` reports them on the units they affect and
never resolves them. All three are decided now (2026-12-09 and 2026-12-26). **History: proposal (2026-12-07, PR #16 commit `041380d`, not integrated):** H1 hubs in
five tiers (all three leads finish hub N before hub N+1, any order within a tier); H2 blindfold trial folded into E1.q1;
H3 only the boss quest mandatory in E1, A1 and S1. The author has since approved H1 in chat; H2 and H3 were settled on 2026-12-09, with S1.q3 mandatory as well.

## Boss encounters

The register's `boss` column says where a boss is; the approved encounter designs are in
[book_one_boss_planning.md](../../book_one_boss_planning.md) (all 25 Book One boss designs approved on 2026-12-09) and the
roster in [book_one_boss_tracker.md](../../book_one_boss_tracker.md). Rows with an approved design point to its section
in their notes. Planning rows never become playable: the campaign model shows them as `planned` until a level id, a
build and probes exist, and the build injects only implemented levels and non-planning quests.
