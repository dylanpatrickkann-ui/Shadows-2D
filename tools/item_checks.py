"""Cross-file checks for the Book One item system (design/rules/book-one-item-system.md); run by validate.py.

Catches: equipment for unknown characters or slot types, upgrades usable by more than one lead, modifiers naming unknown
abilities/trees/groups, consumable buffs with unknown keys, shop stock / loot drops / rewards naming unknown items,
loot profiles mapped to unknown enemies, aliases and personal items that point nowhere.
"""


def item_checks(docs):
    errors = []
    items = {d["id"]: (rel, d) for rel, kind, d in docs if kind == "item"}
    chars = {d["id"] for _, kind, d in docs if kind == "character"}
    abilities = {d["id"]: d for _, kind, d in docs if kind == "ability"}
    trees = {d.get("tree_family") for d in abilities.values()}
    enemies = {d["id"] for _, kind, d in docs if kind == "enemy"}
    econ = next((d for _, kind, d in docs if kind == "economy"), None)
    if econ is None:
        return ["content/rules: no economy file (book_one_items.economy.json)"]
    accepts = set(econ.get("slot_accepts", {}).values())
    groups = set(econ.get("modifiers", {}).get("groups", {}))

    def check_mods(where, mods):
        for m in mods or []:
            for a in (m.get("abilities") or []) + ([m["requires_mod"]] if m.get("requires_mod") else []):
                if a not in abilities:
                    errors.append(f"{where}: modifier names unknown ability '{a}'")
            if m.get("tree") and m["tree"] not in trees:
                errors.append(f"{where}: modifier names unknown tree family '{m['tree']}'")
            if m.get("group") and m["group"] not in groups:
                errors.append(f"{where}: modifier names unknown group '{m['group']}' (economy modifiers.groups)")
            if "v" not in m and "add" not in m:
                errors.append(f"{where}: modifier '{m.get('k')}' has neither v nor add")

    for iid, (rel, d) in items.items():
        eq = d.get("equip")
        if eq:
            if eq["slot"] not in accepts and d.get("kind") in ("gear", "upgrade"):
                errors.append(f"{rel}: equip.slot '{eq['slot']}' is not a slot type ({', '.join(sorted(accepts))})")
            for w in eq.get("who") or []:
                if w not in chars:
                    errors.append(f"{rel}: equip.who names unknown character '{w}'")
            if d.get("kind") == "upgrade" and len(eq.get("who") or []) != 1:
                errors.append(f"{rel}: a signature upgrade belongs to exactly one lead")
            if d.get("kind") in ("gear", "upgrade") and "level" not in d:
                errors.append(f"{rel}: equipment needs a level requirement")
            check_mods(rel, eq.get("mods"))
        use = d.get("use") or {}
        b = use.get("buff")
        while b:
            check_mods(f"{rel} use.buff", b.get("mods"))
            b = b.get("then")
        if d.get("kind") == "valuable" and "sell" not in d:
            errors.append(f"{rel}: a valuable needs its approved sale price ('sell')")
        if d.get("kind") in ("consumable", "gear", "upgrade") and "price" not in d and "price_marks" not in d:
            errors.append(f"{rel}: needs a price")
    for alias, target in (econ.get("aliases") or {}).items():
        if target not in items:
            errors.append(f"economy aliases: '{alias}' -> unknown item '{target}'")
        if alias in items:
            errors.append(f"economy aliases: '{alias}' is also a real item id (an alias would duplicate it)")
    for cid, iid in (econ.get("personal") or {}).items():
        if cid not in chars or iid not in items or items[iid][1].get("kind") != "personal":
            errors.append(f"economy personal: {cid} -> {iid} must be a character and a kind 'personal' item")

    def check_grant(where, g):
        if "item" in g and g["item"] not in items:
            errors.append(f"{where}: unknown item '{g['item']}'")
        for x in g.get("grenade") or []:
            if x not in items:
                errors.append(f"{where}: unknown grenade item '{x}'")
        if "chance" in g and not (0 < g["chance"] <= 1):
            errors.append(f"{where}: chance must be in (0, 1]")
        if "gear" in g:
            for x in g["gear"].get("pool") or []:
                if x not in items or items[x][1].get("kind") not in ("gear", "upgrade"):
                    errors.append(f"{where}: gear pool names non-equipment '{x}'")

    loot = econ.get("loot") or {}
    for pid, P in (loot.get("profiles") or {}).items():
        for i, g in enumerate(P.get("drops") or []):
            check_grant(f"economy loot.profiles.{pid}[{i}]", g)
    for eid, m in (loot.get("enemies") or {}).items():
        if eid not in enemies:
            errors.append(f"economy loot.enemies: unknown enemy '{eid}'")
        if m.get("profile") not in (loot.get("profiles") or {}):
            errors.append(f"economy loot.enemies.{eid}: unknown profile '{m.get('profile')}'")
    for rid, R in (loot.get("rewards") or {}).items():
        for i, g in enumerate(R.get("grants") or []):
            check_grant(f"economy loot.rewards.{rid}[{i}]", g)
    for rel, kind, d in docs:
        if kind == "shop":
            for i, s in enumerate(d.get("stock") or []):
                it = items.get(s["item"])
                if not it:
                    errors.append(f"{rel}: stock[{i}] unknown item '{s['item']}'")
                elif it[1].get("kind") in ("key", "personal", "valuable"):
                    errors.append(f"{rel}: stock[{i}] '{s['item']}' is a {it[1]['kind']} item and can't be sold by a merchant")
        if kind in ("level", "dialogue"):
            # reward / shop effects must point at real data
            stack = [d]
            while stack:
                o = stack.pop()
                if isinstance(o, dict):
                    for k, v in o.items():
                        if k == "open_shop" and isinstance(v, str) and not any(s_kind == "shop" and s_d["id"] == v for _, s_kind, s_d in docs):
                            errors.append(f"{rel}: open_shop -> unknown shop '{v}'")
                        if k == "grant_reward" and isinstance(v, str) and v not in (loot.get("rewards") or {}):
                            errors.append(f"{rel}: grant_reward -> unknown reward '{v}'")
                        stack.append(v)
                elif isinstance(o, list):
                    stack.extend(o)
    return errors
