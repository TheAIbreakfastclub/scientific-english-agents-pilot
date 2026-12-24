# Scientific English Agents

**Enseigner la science en anglais, compétence par compétence, de la L1 au M2.**
Site gratuit, en français et en anglais, sans compte et sans installation.

### [Ouvrir le site](https://theaibreakfastclub.github.io/scientific-english-agents-pilot/)

[English version below](#in-english)

![Aperçu du film d'accueil : une page de mots en relief](docs/assets/film-poster.jpg)

## Pour qui ?

- Les enseignants d'anglais qui travaillent sur des articles ou des thèmes scientifiques.
- Les enseignants de sciences qui font cours en anglais.

## Que trouve-t-on sur le site ?

| Page | Utilité |
|---|---|
| [Créer une séquence](https://theaibreakfastclub.github.io/scientific-english-agents-pilot/atelier.html) | Cinq questions, puis une fiche modifiable, à exporter en Word ou en PDF. Sans IA. |
| [Compétences](https://theaibreakfastclub.github.io/scientific-english-agents-pilot/referentiel.html) | Cinq compétences, trois niveaux de développement, repères CECRL de A2 à C1. |
| [L'APC](https://theaibreakfastclub.github.io/scientific-english-agents-pilot/apc.html) | L'essentiel de l'approche par compétences, avec exemples et références. |
| [Studio IA](https://theaibreakfastclub.github.io/scientific-english-agents-pilot/studio.html) | Six agents de feedback, en anglais. Le mode direct demande une clé Mistral personnelle. |
| [Evidence Lab](https://theaibreakfastclub.github.io/scientific-english-agents-pilot/evidence-lab.html) | Vérifier un DOI ou un PMID, et repérer une rétractation. En anglais. |

## Limites

- Le référentiel a été relu par un agent IA critique, puis corrigé. Aucun didacticien ne l'a encore validé.
- Il n'a pas été testé avec des étudiants.
- Les repères CECRL sont des reformulations. Le [texte du Conseil de l'Europe](https://rm.coe.int/16809ea0d4) fait foi.

## Modifier le site

Les contenus sont dans `data/`. Les pages sont générées : ne les modifiez pas à la main.

```bash
pip install -r requirements-test.txt
python build/build_site.py      # accueil, atelier, compétences, APC
python build/sync_sources.py    # prompts du studio, depuis src/
pytest tests/ -m "not integration"
```

| Dossier | Contenu |
|---|---|
| `data/` | Référentiel et modèles de séquences, en français et en anglais |
| `docs/` | Site publié par GitHub Pages |
| `build/` | Scripts de génération, et source du film d'accueil |
| `src/`, `skills/`, `providers/` | Agents IA pour Claude Code et Mistral |
| `doc/` | Documentation des agents, éthique, pédagogie |

Pour installer les agents IA, suivez [le guide dédié](doc/agents-setup.md) (en anglais).

---

## In English

**Teach science in English, one competency at a time, from first year to Master 2.**
Free website in French and English. No account, no installation.

### [Open the site](https://theaibreakfastclub.github.io/scientific-english-agents-pilot/?lang=en)

It is for teachers of English who work with scientific articles or topics, and for science teachers who teach in English.

- **[Plan a sequence](https://theaibreakfastclub.github.io/scientific-english-agents-pilot/atelier.html?lang=en):** five questions, then an editable plan to export to Word or PDF. No AI.
- **[Competencies](https://theaibreakfastclub.github.io/scientific-english-agents-pilot/referentiel.html?lang=en):** five competencies, three levels of development, CEFR landmarks from A2 to C1.
- **[Approach](https://theaibreakfastclub.github.io/scientific-english-agents-pilot/apc.html?lang=en):** the essentials of competency-based teaching, with references.
- **[AI studio](https://theaibreakfastclub.github.io/scientific-english-agents-pilot/studio.html):** six feedback agents. Live mode needs a personal Mistral key.
- **[Evidence Lab](https://theaibreakfastclub.github.io/scientific-english-agents-pilot/evidence-lab.html):** check a DOI or PMID and spot retractions.

**Limits.** A critical AI agent reviewed the framework, which was then corrected. No language-education specialist has validated it yet, and it has not been tested with students.

**Editing.** Content lives in `data/`; pages in `docs/` are generated with the commands above. To install the AI agents, see [the setup guide](doc/agents-setup.md).

## Licence

[CC BY 4.0](LICENSE.md). Guillaume Massol, Université de Toulouse. Citation : [CITATION.cff](CITATION.cff). Historique : [CHANGELOG.md](CHANGELOG.md).
