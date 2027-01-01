"""wiki.py page.wiki [heading-regex]: readable text of a Wikipedia page (raw wikitext), list items only, references cut out."""
import sys, re
s = open(sys.argv[1], encoding="utf8").read(); want = re.compile(sys.argv[2], re.I) if len(sys.argv) > 2 else None
s = re.sub(r"<!--.*?-->", "", s, flags=re.S); s = re.sub(r"<ref[^>/]*/>", "", s); s = re.sub(r"<ref.*?</ref>", "", s, flags=re.S)
s = re.sub(r"\[\[(?:File|Image):[^\[\]]*(?:\[\[[^\]]*\]\][^\[\]]*)*\]\]", "", s)
s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)
for _ in range(4): s = re.sub(r"\{\{[^{}]*\}\}", "", s)
s = s.replace("'''", "").replace("''", "").replace("&nbsp;", " "); s = re.sub(r"<[^>]+>", "", s)
head = ""; on = want is None
for l in s.split("\n"):
    m = re.match(r"^(=+)\s*(.*?)\s*=+\s*$", l)
    if m: head = m.group(2); on = want is None or bool(want.search(head)); print("##", head) if on else None; continue
    if on and l.strip().startswith("*"): print(re.sub(r"\s+", " ", l.strip()))
