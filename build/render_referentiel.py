"""Build docs/referentiel.html from data/referentiel.json (single source of truth).

Usage: python build/render_referentiel.py [--check]
"""
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "referentiel.json"
PAGE = ROOT / "docs" / "referentiel.html"
e = html.escape

UI = {
    "fr": {
        "title": "Le référentiel", "h1": "Quelle compétence travaillez-vous ?",
        "intro": "Pour les enseignants d’anglais scientifique et les scientifiques qui enseignent en anglais, du L1 au M2.",
        "ask": "À la fin, mes étudiants doivent surtout savoir…",
        "components": "Ce qui fait la qualité de l’action", "situations": "Situations à proposer",
        "levels": "Trois niveaux de développement", "ac": "Apprentissages critiques",
        "cefr_c": "Activités de langue mobilisées", "example": "Exemple de situation",
        "targets": "Apprentissages visés", "product": "Production", "traces": "Traces", "science": "Critère scientifique", "language": "Critère de langue",
        "level": "Niveau", "axes": "Deux repères à ne pas confondre",
        "axes_t": "Le niveau de développement décrit ce que l’étudiant sait faire en science, dans une situation donnée. Le CECRL décrit ce que son anglais lui permet, activité par activité. Un étudiant peut lire en B2 et parler en B1.",
        "cefr": "Repères CECRL par activité", "activity": "Activité", "supports": "Adapter l’aide, pas l’ambition",
        "profiles": "Selon votre métier", "rules": "Évaluer sans se tromper d’objet", "checks": "Votre situation tient-elle ?",
        "limits": "Limites", "sources": "Sources", "legacy": "Anciens codes du projet", "code": "Code", "becomes": "Rattaché à", "nature": "Nature réelle",
        "back": "← Scientific English Agents", "official": "Échelle officielle"},
    "en": {
        "title": "The framework", "h1": "Which competency are you teaching?",
        "intro": "For teachers of scientific English and for scientists who teach in English, from first year to Master 2.",
        "ask": "By the end, my students should above all be able to…",
        "components": "What makes the action good", "situations": "Situations to offer",
        "levels": "Three levels of development", "ac": "Critical learning",
        "cefr_c": "Language activities involved", "example": "Example of a situation",
        "targets": "Learning targeted", "product": "Product", "traces": "Evidence", "science": "Science criterion", "language": "Language criterion",
        "level": "Level", "axes": "Two scales to keep apart",
        "axes_t": "The level of development describes what students can do in science, in a given situation. The CEFR describes what their English allows, activity by activity. A student may read at B2 and speak at B1.",
        "cefr": "CEFR landmarks by activity", "activity": "Activity", "supports": "Adapt the support, not the ambition",
        "profiles": "Depending on your job", "rules": "Assess the right thing", "checks": "Does your situation hold up?",
        "limits": "Limits", "sources": "Sources", "legacy": "Earlier project codes", "code": "Code", "becomes": "Now under", "nature": "What it really is",
        "back": "← Scientific English Agents", "official": "Official scale"},
}

CSS = """*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f8f6ef;color:#142e2a;font:17px/1.6 Arial,sans-serif;--teal:#005e53;--rust:#a73821;--line:#c8cfc6}
.wrap{width:min(1040px,91%);margin:auto}header{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:18px 0;border-bottom:1px solid var(--line);flex-wrap:wrap}a{color:var(--teal);text-underline-offset:4px}
.lang{display:flex;border:1px solid var(--teal);border-radius:4px;overflow:hidden}.lang button{font:inherit;font-weight:700;padding:8px 14px;border:0;background:none;color:var(--teal);cursor:pointer;min-height:44px}.lang button[aria-pressed=true]{background:var(--teal);color:#fff}
:focus-visible{outline:3px solid #e76d43;outline-offset:3px}h1,h2,h3{font-family:Georgia,serif;font-weight:400;line-height:1.12;letter-spacing:-.02em}h1{font-size:clamp(38px,6vw,68px);margin:44px 0 14px}h2{font-size:clamp(28px,3.6vw,42px);margin:0 0 16px}h3{font-size:22px;margin:26px 0 8px}
.intro{font-size:19px;max-width:620px;margin:0 0 6px}.status{color:var(--rust);font-weight:700;font-size:15px}section{padding:44px 0;border-top:1px solid var(--line)}
.choices{list-style:none;padding:0;margin:18px 0 44px;border-top:1px solid var(--line)}.choices a{display:flex;justify-content:space-between;gap:16px;padding:15px 4px;border-bottom:1px solid var(--line);color:inherit;text-decoration:none;font-size:19px}.choices a:after{content:'→';color:var(--rust)}.choices a:hover{background:#e8eee7}
.two{display:grid;grid-template-columns:1fr 1fr;gap:12px 48px}.levels{list-style:none;padding:0;margin:0}.levels>li{border-left:4px solid var(--teal);padding:2px 0 2px 20px;margin:0 0 22px}.levels>li:nth-child(2){border-color:#83a99b}.levels>li:nth-child(1){border-color:#dbbe8e}.levels b{display:block}.levels small{color:#50625c;font-size:14px}ul{padding-left:20px;margin:6px 0}
.example{background:#e8eee7;padding:22px 26px;margin-top:26px}.example h3{margin-top:0}.example dl{margin:0;display:grid;grid-template-columns:minmax(120px,auto) 1fr;gap:8px 22px}dt{font-weight:700}dd{margin:0}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:16px}th,td{text-align:left;vertical-align:top;padding:12px 14px 12px 0;border-bottom:1px solid var(--line)}td small{display:block;color:#50625c}ol li{margin:8px 0}footer{padding:28px 0 48px;font-size:15px}
@media(max-width:700px){.two{grid-template-columns:1fr}.example{padding:18px}.example dl{display:block}.example dd{margin-bottom:12px}.cefr thead{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}.cefr,.cefr tbody,.cefr tr,.cefr td,.cefr th{display:block}.cefr tr{border-bottom:1px solid var(--line);padding:14px 0}.cefr td,.cefr th{border:0;padding:4px 0}.cefr td:before{content:attr(data-l)' · ';font-weight:700;color:var(--teal)}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{header,.choices{display:none}section{break-inside:avoid-page;padding:18px 0}}"""


def render():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    scales = {s["id"]: s for s in d["cefr"]}
    names = {c["id"]: c for c in d["competences"]}

    def article(g):
        u = UI[g]
        ul = lambda xs: "<ul>" + "".join(f"<li>{e(x[g])}</li>" for x in xs) + "</ul>"
        o = [f'<div class="L" lang="{g}" data-title="{e(u["title"])}">',
             f'<h1>{e(u["h1"])}</h1><p class="intro">{e(u["intro"])}</p><p class="status">{e(d["status"][g])} · v{e(d["version"])}</p>',
             f'<h2 style="margin-top:40px;font-size:26px">{e(u["ask"])}</h2><ul class="choices">']
        for c in d["competences"]:
            o.append(f'<li><a href="#{c["id"]}-{g}">{e(c["purpose"][g])}</a></li>')
        o.append(f'</ul><section><h2>{e(u["axes"])}</h2><p style="max-width:720px">{e(u["axes_t"])}</p></section>')
        for c in d["competences"]:
            x = c["example"]
            o.append(f'<section id="{c["id"]}-{g}"><h2>{e(c["label"][g])}</h2><div class="two"><div><h3>{e(u["components"])}</h3>{ul(c["components"])}</div>'
                     f'<div><h3>{e(u["situations"])}</h3>{ul(c["situations"])}<h3>{e(u["cefr_c"])}</h3><p><a href="#cefr-{g}">{e(" · ".join(scales[s]["label"][g] for s in c["scales"]))}</a></p></div></div>'
                     f'<h3>{e(u["levels"])}</h3><ol class="levels">')
            for n, l in enumerate(c["levels"]):
                o.append(f'<li><small>{e(d["stages"][n][g])}</small><b>{e(l["label"][g])}</b>{ul(l["ac"])}</li>')
            o.append(f'</ol><div class="example"><h3>{e(u["example"])}</h3><p><b>{e(x["discipline"][g])} · {x["year"]} · {e(u["level"].lower())} {x["level"]} · {e(x["profile"][g])}</b></p><p>{e(x["task"][g])}</p><dl>'
                     f'<dt>{e(u["targets"])}</dt><dd><ul style="margin:0">{"".join("<li>" + e(c["levels"][x["level"] - 1]["ac"][i][g]) + "</li>" for i in x["ac_targeted"])}</ul></dd>'
                     f'<dt>{e(u["product"])}</dt><dd>{e(x["product"][g])}</dd><dt>{e(u["traces"])}</dt><dd>{e(" ; ".join(t[g] for t in x["traces"]) if g == "fr" else "; ".join(t[g] for t in x["traces"]))}</dd>'
                     f'<dt>{e(u["science"])}</dt><dd>{e(x["science"][g])}</dd><dt>{e(u["language"])}</dt><dd>{e(x["language"][g])}</dd></dl></div></section>')
        o.append(f'<section id="cefr-{g}"><h2>{e(u["cefr"])}</h2><table class="cefr"><thead><tr><th scope="col">{e(u["activity"])}</th><th scope="col">A2</th><th scope="col">B1</th><th scope="col">B2</th><th scope="col">C1</th></tr></thead><tbody>')
        for s in d["cefr"]:
            o.append(f'<tr><th scope="row">{e(s["label"][g])}<br><small style="font-weight:400" lang="en">{e(s["scale"])}</small></th>' + "".join(f'<td data-l="{k}">{e(s[k][g])}</td>' for k in ("A2", "B1", "B2", "C1")) + "</tr>")
        o.append(f'</tbody></table><h3>{e(u["supports"])}</h3><ul>' + "".join(f'<li><b>{s["level"]}.</b> {e(s["text"][g])}</li>' for s in d["supports"]) + "</ul></section>")
        o.append(f'<section><h2>{e(u["profiles"])}</h2><div class="two">' + "".join(f'<div><h3>{e(p["label"][g])}</h3><p>{e(p["text"][g])}</p></div>' for p in d["profiles"]) + "</div></section>")
        for k in ("checks", "rules"):
            o.append(f'<section><h2>{e(u[k])}</h2>{ul(d[k])}</section>')
        o.append(f'<section><h2>{e(u["limits"])}</h2>{ul(d["limits"])}<h3>{e(u["sources"])}</h3><ul>')
        for t, url in d["sources"]:
            o.append(f'<li>{f"<a href={chr(34)}{e(url)}{chr(34)}>{e(t)}</a>" if url else e(t)}</li>')
        o.append(f'</ul><h3>{e(u["legacy"])}</h3><div class="scroll" tabindex="0" role="region" aria-label="{e(u["legacy"])}"><table><thead><tr><th scope="col">{e(u["code"])}</th><th scope="col">{e(u["becomes"])}</th><th scope="col">{e(u["nature"])}</th></tr></thead><tbody>')
        for code, cid, kind in d["legacy"]:
            o.append(f'<tr><td>{e(code)}</td><td>{e(names[cid]["label"][g]) if cid else "–"}</td><td>{e(kind[g])}</td></tr>')
        o.append("</tbody></table></div></section></div>")
        return "".join(o)

    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Le référentiel · Scientific English Agents</title>
<meta name="description" content="Approche par compétences et CECRL pour enseigner l’anglais scientifique, du L1 au M2. Competency-based teaching and CEFR for scientific English.">
<!-- Generated by build/render_referentiel.py from data/referentiel.json. Do not edit by hand. -->
<style>{CSS}</style></head><body><div class="wrap"><header><a href="./index.html">← Scientific English Agents</a><div class="lang" role="group" aria-label="Langue / Language" hidden><button type="button" data-g="fr" lang="fr">Français</button><button type="button" data-g="en" lang="en">English</button></div></header>
<main>{article("fr")}{article("en")}</main><footer>Guillaume Massol · <a rel="license" href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></footer></div>
<script>
(()=>{{const box=document.querySelector('.lang'),blocks=[...document.querySelectorAll('.L')];box.hidden=false;
let saved=null;try{{saved=localStorage.getItem('sea-lang')}}catch{{}}
const hash=/-(fr|en)$/.exec(location.hash)?.[1],query=new URLSearchParams(location.search).get('lang');
function set(g,keep){{blocks.forEach(b=>b.hidden=b.lang!==g);document.documentElement.lang=g;document.title=blocks.find(b=>b.lang===g).dataset.title+' · Scientific English Agents';box.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.g===g));if(keep)try{{localStorage.setItem('sea-lang',g)}}catch{{}}}}
const ok=g=>g==='fr'||g==='en'?g:null;set(hash||ok(query)||ok(saved)||(/^fr/i.test(navigator.language)?'fr':'en'));
if(hash)document.querySelector(location.hash)?.scrollIntoView();
box.onclick=e=>{{const g=e.target.dataset.g;if(!g)return;const at=blocks.find(b=>!b.hidden),near=[...at.querySelectorAll('[id]')].filter(s=>s.getBoundingClientRect().top<innerHeight/2).pop();set(g,true);if(near)document.getElementById(near.id.replace(/-(fr|en)$/,'-'+g))?.scrollIntoView()}}}})();
</script></body></html>
"""


if __name__ == "__main__":
    out = render()
    if "--check" in sys.argv:
        sys.exit(0 if PAGE.exists() and PAGE.read_text(encoding="utf-8") == out else "docs/referentiel.html is out of date: run build/render_referentiel.py")
    PAGE.write_text(out, encoding="utf-8")
