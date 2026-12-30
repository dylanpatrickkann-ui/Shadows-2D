# Godot transition: roadmap

| Phase | Work | State |
|---|---|---|
| 0. Proof | Exporter, runtime, Act I levels, tests against the page | Done |
| 1. Desktop | Windows, Linux and macOS builds; texture budget; Steam layout | Built. The author played the Windows build on 2026-12-26 ("a much smoother experience"). **Open: frame meter (F10) figures; a start on macOS** |
| 2. Finish Act I play | Arts, Sanity, level-up, menu, perception, light changes, saves, gamepad | Done; equal to the page in the recordings |
| 3. Finish Act I look | Dust, embers, shafts, soft shadows, costumes, portraits, first magick | Done except the title screen's art. **Open: the author plays Act I and approves it. That is the acceptance criterion.** |
| 4. One set of masters | Levels, sheets, casts and kits come from registries both engines read ([art-registry.md](../rules/art-registry.md)); streets and interiors drawn natively; Studio button "Play in Godot" with unsaved edits; tests on GitHub | Done 2026-12-26 |
| 5. Act II systems | Four groups, below | Group 1 on `main` since 2026-12-28; so are the author's five decisions; groups 2 and 3 too; group 4 since 2026-12-29. Phase done |
| 6. Switch | Godot is the game and the only engine that ships; the page stays as the Studio's preview engine ([DIVERGENCES.md](DIVERGENCES.md)). Sound system with placeholders ([audio.md](../rules/audio.md)) | Decided and built 2026-12-29. **Open: original audio, made and approved separately** |
| 7. Act II production | The Act II greyboxes become finished, connected scenes in play order ([FINISHED.md](../levels/act2/FINISHED.md)) | Units 2.01 to 2.06 done 2026-12-29 (Chapter Six and Chapter Seven up to Rose's rescue). Units 2.07 to 2.17 done 2026-12-29 (to the end of Chapter Ten): the prelude is complete from Act I's card to the first refugee camp. Chapter Eleven's scenes in A1 and E1 done 2026-12-30. The words of E1, A1 and S1 are complete as drafts (2026-12-30). **Next: the second tier, A2 (Chapter Twelve), E2 and S2, and a dressing pass of the first. Open: the author's look at the scenes; the art listed there** |

Phase 5 comes before new Act II content. With group 4 everything the Act II drafts name has an implementation here.

## Phase 5, group by group (author, 2026-12-27: in this order, one pull request each, each validated against the page)

| Group | Work | State |
|---|---|---|
| 1 | Quests; statuses; factions, dispositions and targeting; guard, vanish, barriers, false images, support and flight for enemies; encounter persistence and objectives; investigations; enemies, rooms and objects without artwork | Done |
| 2 | Followers and ally actions, wards, Mist, hazards, breakables and plates, stealth and restraint, routes and the crossroads, catch-up | Done |
| 3 | Telepathy, repair, charm, steal, arcane, strength, sketch sites, scrying, mind sweep and trails, memories, scripted Devour, Precognition display, drills and deflecting | Done |
| 4 | Alex's combat art, character actions and paired actions (`charfx`), room fog, light zones; Sophetia's light effects | Done |

Decisions that affect future content are in [ARCHITECTURE.md](ARCHITECTURE.md).
