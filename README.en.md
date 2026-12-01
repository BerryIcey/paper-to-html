<div align="center">

**[简体中文](README.md) · English**

# paper-to-html

An Agent Skill for guided reading of biology research papers.<br>
Paper-to-html keeps figure walkthroughs, concept explanations, and the study workflow alongside the original text for close reading and journal clubs.

![Give a paper PDF to an agent such as Codex to create a guide with figure walkthroughs, concept cards, and the study workflow.](docs/images/overview-flow-en.svg)

[![Open live preview](docs/images/live-preview-en.svg)](https://berryicey.github.io/paper-to-html/)

**[Download v2.7](https://github.com/BerryIcey/paper-to-html/releases/download/v2.7/paper-to-html-v2.7.zip) · [Start](#start-in-three-steps) · [Release notes](docs/latest-changes.en.md)**

[2.7 Remake](https://github.com/BerryIcey/paper-to-html/releases/tag/v2.7-remake.1) · [Comparison with the original (Chinese)](docs/v2.7-remake.md)

</div>

## Install with one command

Run in your terminal:

```bash
npx -y skills add BerryIcey/paper-to-html --skill paper-to-html-v2.7 -a codex -g -y
```

Invoke `$paper-to-html-v2.7`.

[![Switch Figure 3 panels with synchronized explanations](docs/images/v27-motion-figure-panels.webp)](https://berryicey.github.io/paper-to-html/)

A Chinese guide to Watson and colleagues’ *Nature* article on clonal evolution before AML. [Attribution and license](THIRD_PARTY_NOTICES.md)

[Figures](#figure-walkthroughs) · [Concepts](#concept-cards) · [Study workflow](#study-workflow-and-presentation) · [Reading tools](#reading-tools) · [Get started](#start-in-three-steps)

## Figure walkthroughs

![Figures: from plot to evidence](docs/images/feature-figures-en.svg)

> **What did the authors do? What did they conclude? Which plotted evidence supports it?**

The action summary, author findings and detailed walkthrough answer different questions. Each switchable panel has its own explanation; complex workflows follow their actual branches.

- **Identify the comparison:** who or what is compared, and how data become a point, cell or bar.
- **Read the encoding:** labels, axes, colors, shapes, units and method outputs explained beside the figure.
- **Check the statistics:** what a star tests, its reference, P values or thresholds and corrections; missing definitions stay explicit.
- **Follow the inference:** a real plotted example connects observations to author findings, including exceptions and limits.

### Figure 3c example · clonal competition

Read the lineage and variant trajectories beside the caption, translation, and walkthrough. Follow when the black population fitness curve overtakes individual clone fitness and how the corresponding trajectories reverse. The frame keeps the same size while switching panels.

[![Scroll the Figure 3c walkthrough beside the original](docs/images/v27-motion-figure-walkthrough.webp)](https://berryicey.github.io/paper-to-html/#fig3-c)

![Open, zoom, and pan the original lineage and trajectories](docs/images/v27-motion-figure-zoom.webp)

## Concept cards

![Concepts: understand and return](docs/images/feature-concepts-en.svg)

**Open a term → understand it → return to the same panel and reading position.** Lookup links appear in the text, translations and captions.

| Understanding | What the card explains |
|---|---|
| Identity | What is it, and what could be confused with it? |
| Mechanism | How does it work, and how is the readout produced? |
| Article-specific role | Why do the authors use it here? |

Concepts follow the paper and reader baseline, rather than a fixed vocabulary quota. Distinct concepts receive self-contained explanations before relationships are introduced.

![Open the IDH2 R140Q concept card and return to the same panel](docs/images/v27-motion-concept-card.webp)

## Study workflow and presentation

Start with the lead investigator and research question. The Workflow links study inputs and methods to the relevant evidence. The summary, authors’ discussion and limitations, and presenter’s commentary follow the Results.

[![Jump from the AML workflow to the sequencing method in Figure 1b](docs/images/v27-motion-study-workflow.webp)](https://berryicey.github.io/paper-to-html/#study-workflow)

## Reading tools

| 🔎 Lookup and navigation | 🖍️ Marks and colors | 📝 Notes (optional) |
|---|---|---|
| Figure navigation, panel switching, zoom/pan and exact lookup return | Enable highlighting, undo marks; term colors are independent | Save text or screenshots in this paper’s local folder for a later assistant session |
| Desktop reading through the local service | Local marks | Writing notes to that folder needs the local service; no instant model response |

## Start in three steps

### 1 · Install v2.7

[**Download paper-to-html-v2.7.zip**](https://github.com/BerryIcey/paper-to-html/releases/download/v2.7/paper-to-html-v2.7.zip) · [SHA-256](https://github.com/BerryIcey/paper-to-html/releases/download/v2.7/paper-to-html-v2.7.sha256)

Place the complete `paper-to-html-v2.7` folder in your configured Codex Skill directory, commonly `~/.codex/skills/`. Back up an existing installation outside discovery directories, then start a new chat to confirm discovery.

### 2 · Provide the paper

```text
$paper-to-html-v2.7
Create a Chinese HTML walkthrough of this paper.
Translate core text and choose detailed, brief or shared explanations as needed.
Organize the guide for a journal club, including the workflow, Results, discussion, and presenter’s commentary.
```

Use a PDF you are entitled to provide. The default preserves the authors’ discussion and limitations and includes evidence-based presenter commentary. Methods, algorithms or proofs carrying the main contribution remain core. Supplementary walkthroughs and reproduction details are optional.

### 3 · Open and read

Start the paper's local service and open the delivered reading address in a desktop browser for panel switching, zoom, cards, marks and saved notes. A desktop shortcut can point to that same reader. [Setup and FAQ](docs/getting-started.en.md).

## Release and scope

**Current release v2.7** · [Full changes](docs/v2.7-changes.en.md) · [Skill source](skills/paper-to-html-v2.7/SKILL.md) · [Version history](docs/versions.en.md)

- Current focus: biomedical experimental papers. Only Codex is tested; other agents remain untested.
- Create and maintain one desktop reader served locally, without a separate desktop offline HTML copy. Phone/tablet adaptation and acceptance checks are optional.
- Source review is required; structural and interaction tests do not prove scientific accuracy or reader comprehension.
- Assembly and local services use Python; PDF crops need PyMuPDF. Optional browser regressions require Node.js, Playwright and a browser.
- Publication overwrites the stable latest file. Backup-count settings and history rotation are removed; existing notes, attachments and historical files are preserved.

<details>
<summary>Measured creation runs: time and tokens</summary>

| Date | Paper / Skill | Model / reasoning effort | Creation time | Total tokens | Cached input subset |
|---|---|---|---|---:|---:|
| 2026-10-29 | eCHROMA / v2.4 | gpt-6.1-sol / low | About 19 min 29 sec | 5,858,896 | 5,668,096 |
| 2026-11-08 | NFE2 redox / v2.5 | gpt-6.1-sol / high | About 41 min 44 sec | 11,703,503 | 11,373,952 |
| 2026-11-30 | Clonal evolution before AML / v2.6 | gpt-6.2-sol / high | About 20 min 19 sec | 6,967,874 | 6,741,504 |

These are three measured creation runs, including repeated context across calls, rather than a fixed per-paper cost or an API bill. [Full records and counting scope](docs/usage-observation.md).

</details>

## Feedback and contributions

[Report an issue](https://github.com/BerryIcey/paper-to-html/issues) with your version, browser and expected/observed behavior. For unclear teaching, identify the object, comparison or inference. Do not upload private notes, credentials or paper full texts without permission.

Code and general documentation use the[MIT license](LICENSE). Papers and third-party images retain their own rights. [Contributing](CONTRIBUTING.md) · [Third-party notices](THIRD_PARTY_NOTICES.md).
