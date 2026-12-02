"""Add lines that the random play-through misses: number combinations and every picture word.
Writes them into voice/lines.json (keeps what is there)."""
import json, re
h = open("index.html", encoding="utf8").read()
L = set(json.load(open("voice/lines.json", encoding="utf8")))
add = set()
for n in range(0, 101):
    for end in ("", ".", "!", "?"):
        add.add(f"{n}{end}")
    add.update({f"{n} is bigger!", f"{n} is smaller!"})
for a in range(0, 21):
    for b in range(0, 21):
        add.update({f"{a} plus {b} is {a+b}!", f"{a} plus {b}."})
        if a >= b:
            add.update({f"{a} take away {b} is {a-b}!", f"{a} take away {b}."})
for t in range(1, 10):
    for o in range(0, 10):
        add.update({f"{t} tens and {o} ones.", f"{t} tens and {o} ones is {t*10+o}!"})
for g in range(2, 6):
    for k in range(1, 11):
        add.add(f"{g} groups of {k} make {g*k}!")
for hr in range(1, 13):
    add.update({f"It is {hr} o'clock!", f"{hr} o'clock!"})
import string
for c in string.ascii_uppercase:
    add.update({f"That's {c}!", f"{c}.", f"{c}!", f"Find the letter {c}.", f"{c}. Which picture starts with {c}?", f"Which picture starts with {c}?"})
for n in range(0, 21):
    add.update({f"Which picture shows {n}?", f"Circle {n}."})
# every picture word from the P('emoji name|...') lists
for lst in re.findall(r"P\('([^']+)'\)", h):
    for item in lst.split("|"):
        item = item.strip()
        name = item[item.find(" ") + 1:] if " " in item else ""
        if name and not re.search(r"[^\w '\-]", name):
            add.update({name, name.capitalize() + ".", name.capitalize() + "!"})
L |= {"en|" + x for x in add}
json.dump(sorted(L), open("voice/lines.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
print("lines now", len(L))
