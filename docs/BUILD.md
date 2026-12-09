# Building the page

The app ships as one self-contained HTML file. This repository holds the chain that produces it.

## What this is, and what it is not

There is no React source project here: no `package.json`, no `src/`, no Parcel or Tailwind config.
The starting point is a compiled single-file build (`original/`, built with Parcel, React 19.3.0, Tailwind CSS already compiled).
Every change since then is applied as anchored text patches on top of that build.

| File | Role |
| --- | --- |
| `original/Planches_de_référence_pour_Seedance.html` | The original compiled build (input). Its header and CSS lines are reused as is. |
| `new/pretty.js` | The original script, reformatted with `prettier --parser babel`. Every patch anchors on this exact text: do not regenerate it with another Prettier version. |
| `seedream_new.js` | Added layer: Seedream 5.0 Pro prompts (also used by Nano Banana 3: `t.model` stays `seedream`, `t.sdNano` set; its one prompt difference is `sdNanoSmooth()`, the smooth-skin clause of the body sheet's gravity sentence when no cellulite is asked, see the prompt log; engine names in `SD_ENG`, renamed in the whole build by `patch_new.py`) (dedicated photographic person and child/baby builders; person photo sources and 3D/2D styles, animals, objects and places adapted from GPT prompts, minus conversation instructions), retouch flow, outfit moods, age-aware Auto, messages, tooltips. Injected as is. |
| `design.css` | Style layer from the owner's v152 (builder screen restyle): frame, contrasts, tabs (a sideways-scrolling row), sections, fields. `patch_new.py` inserts it on one line, comments removed, right after the compiled CSS. No markup or text change; the one change of behaviour is the tab row, which scrolls sideways instead of wrapping. |
| `build_i18n.py`, `ui_fr2.json`, `i18n/` | Generate `sd_i18n.js`: the French-to-English interface dictionary, applied at render time. Prompts are never translated. |
| `patch_new.py` | Applies the anchored replacements to `new/pretty.js` (each anchor must match exactly once, or the build stops), injects `seedream_new.js` and `sd_i18n.js`, and reassembles the single HTML file. |
| `tests/smoke.py` | Renders the built page in headless Chromium and checks it opens in English, logs no JavaScript error, shows a prompt, and that no visible string stays French in the states it visits: every tab for each model and subject, the male presentation, the multi-character option and the reset confirmation. It also checks that deselecting a retouch preset clears its text, that the retouch prompt stops asking to keep a body part the change mentions, in English or French, and that of two overlapping head copies, the one finishing last cannot mark the latest head sheet as out of date, nor a head copy for another model, or an animal sheet copy for another subject, cancel a pending one. It checks as well that the retouch prompt calls a neutral subject under 21 an adult; that for a headless body, "Combine head and body" is filled in by a click while it is only the default; that the beauty level and corpulence of the last copied GPT head are kept across a reload, a switch to another subject and back, and a save made before they were recorded: the prompts still build on the copied head afterwards, and a later change of beauty level (after a reload or an older save) or of corpulence (after a subject switch) makes a new face; and that a person's beauty level does not change an animal's prompts after its animal sheet copy. Since v95 it also checks that objects and places get one image per view, views 2 and up made from view 1, with nothing left of the six-view sheet; that a garment's optional view 3 is laid flat, without the invisible mannequin of views 1 and 2; that with a source photo, "Day and night" still adds the night card, whose "Attach" row asks for the photo too, but not with "Sheet layout only"; that with a source photo, with or without "Sheet layout only", views 2 and up of an object or a place may use view 1, and a place's night card (only without "Sheet layout only") the day view, attached after the photo, as their "Attach" row orders them, instead of being told never to use an earlier image; that an animal's whole-animal sheet comes first and carries the identity, its head close-ups are made from it, no head-tracking notice is shown for it, and each subject's mobile bar copies its own cards; that once an animal sheet is copied, changing the same animal makes an updated version of that sheet, while copying only the head close-ups tracks nothing; that with a source photo, an animal's head close-ups ask for the photo only, not the animal sheet; that on Seedream a build change after the head copy makes the head sheet out of date, while a head copy saved before the signature covered the build is reported as older, not as changed; that with a source photo the hidden Beauty slider does not change the head prompt; that Seedream offers head/body cards for a source photo and restores the dedicated retouch card when the source photo is disabled; that a retouch join rewritten without image 2 is flagged, "Free retouch" leaves the operation, and a precision added to "Add the heads" keeps its two images; that an "Ordinaire" face does not deny very angular features or a marked jaw on a heavy build, and that a Beauty 3 face lists no empty item when both of its opening traits are dropped; and that a saved GPT session from before the model choice was recorded keeps GPT, as does one an earlier build saved without a hand pick for a subject Seedream can do. Since Seedream makes animals, objects and places, it also checks that their Seedream prompts keep nothing that only ChatGPT acts on (an earlier image of the conversation, the regenerate loop), even after a GPT copy of the same animal or with "several in the same GPT conversation" left on; that each card names the file to attach and no help text or placeholder speaks of GPT or of a conversation; that after a person, an animal shows none of a person's Seedream parts and copying it names no head sheet; and that people in 3D and 2D get usable Seedream prompts without conversation instructions. For objects, not places, it checks that a triptych card comes first, its three views side by side in one 16:9 image with nothing left of the six-view sheet (a garment on the invisible mannequin in the first two panels, laid flat in the third), made from the photo alone when there is one, and, without a photo, saying it is the triptych or the separate views; and that on an object or a place, "Sheet layout only" is named for what it keeps and its help speaks of no face or outfit; and that a garment kept as in the photo goes on the invisible mannequin only once "On an invisible mannequin", an unticked box shown only there and explained by its "?", is ticked: views 1 and 2 and the triptych's left and middle panels on the mannequin, view 3 and the right panel laid flat, on both models, and that "New object" unticks the box; and that the help above the retouch change says what its text is for (your own retouch, in English or French; a preset's text, already in the prompt; or nothing to write while "Combine head and body" is only the default), in English and French. It also checks that on Seedream the very slim body the owner tested (muscles at "Discrets" except the arms, very marked veins) gets one phrase for its muscles at "Discrets", a pear bust with nothing athletic, and a hard light that brings out the veins, not the muscles; and that three separate conditions keep the light on the muscles: a body that is not lean (musculature over "Athlétique", biceps or trapezius at "Développés" or "Massifs"), whose shared phrase also drops "no muscle bulk"; an arm at "Marqués", where a lean body's shared phrase keeps it; and fewer zones at "Discrets" than at "Présents" or "Marqués" in the Muscles line, where each zone keeps its own phrase; that a man's chest at "Discrets" joins the shared phrase and counts, so that two zones at "Discrets" against two at "Présents" share it; and that abs with segments on Auto keep their clear shadow lines. From the owner's second v95 line, it also checks that the bust slider has six steps, "Fairly generous" stored as 2.5 between "Medium" and "Generous", which a man's chest reads as one step below "Developed"; that at "Very generous" on Seedream the loose top replaces the triangle and comes with bike shorts, while the fitted top stays an option drawn in red, with a warning once picked, is the plain option again at "Generous" and gives GPT its shorts, the red texts keeping a 4.5:1 contrast in both themes; that "Dress" writes the outfit of the with-head body sheet word for word (a man's top over his chest, a very slim woman's lower neckline), both cards carrying the red warning at "Very generous"; that "Free retouch" is an operation of its own, which clears the text a preset put in the box, even after a setting changed that preset's wording, and, empty, copies nothing: its card is disabled and its mobile button opens help; that a body copy before any head copy says the head prompt was not copied yet; that arms at "Marqués" are "not bulky" only up to "Athlétique"; that lettering asked in the marks field, in English or in French, is in the prompts and allowed on both models while captions stay forbidden, also on GPT with a source photo whose clothing is kept, whose own logos and prints stay allowed; and that an engine nobody picked follows the subject live and stays the same after a reload. It also checks that the sides of the torso (side lines of the abs, obliques, lower-belly V, serratus) add one line after the abdomen on both models, leave the body prompt as it was on Auto and the body light unchanged, are said once next to GPT's own abdomen texts, are hidden and ignored with a soft belly, belly or flank fat from "Visible" or the "Strong" build, and replace Seedream's "No visible muscle definition." when every zone is at "No". |
| `tests/golden_prompts.py`, `tests/golden/prompts.json` | Generates the prompts of the default state of each model and subject, with fixed randomness, and compares them with the reference. Run it with `--update` only after an intended prompt change. |
| `tests/v110b/` | Acceptance checks for the v110b integration, called by `tests/smoke.py`: forehead/hair, Forte, own-outfit retouch, child/baby isolation and filters, delayed copies, exact preset migration, selected views, fantasy/grey-house prompts, keyboard and mobile controls. `child_words.json`, `vehicle_words.json` and the five `grids/` inputs come from the supplied archive; historical prompt outputs are not imported. |
| `docs/PROMPT-LOG.md`, `docs/PROMPT-LOG-ARCHIVE.md` | What was changed in the prompts and what the real renders showed: works, does not work, rejected, to test. Read before any change (`AGENTS.md`). |
| `.claude/settings.json`, `.claude/hooks/prompt_log_gate.py`, `tests/test_prompt_log_gate.py` | Claude Code project hooks that make every session read the prompt log, and read it again once it changes (see the hook's docstring). The test runs the hook and the commands of `.claude/settings.json` on synthetic inputs, and checks that the real log stays under 50,000 bytes and 2,000 lines of under 2,000 characters, so that one Read returns it whole. |

## Build

Requires Python 3 (CI uses 3.12). No other package is needed to build.

```sh
python build_i18n.py && python patch_new.py
```

Output: `new/merged.html`. Open it in a browser: that is the whole app.

## Test

```sh
pip install -r requirements.txt
python -m playwright install chromium
python tests/smoke.py
python tests/golden_prompts.py
python tests/test_prompt_log_gate.py
python version.py --check
```

The v111/v112 acceptance cases extend `tests/v110b/test_upgrade.py`, already called by smoke.
They cover photo-clothing choices and legacy saves, new Seedream person styles and photo sources,
child/baby style leads, attachment/copy consistency, existing automatic engine choices, and bilingual
keyboard/mobile photo controls. The object, animal, calibration and copy-order checks remain in place.
The supplied standalone tests are not copied: their relevant cases use the repository's strict assertions.

The v113/v114b cases in the same suite cover free outfit text (normalization, logos, excluded
modes, saves and copied-face tracking), 74 vehicle classification cases plus separate views and
triptychs, and face Character with fixed seeds, manual traits and Beauty priority. They also
cover applicable and saved retouches, child options without losing adult settings, contextual
help, and mobile buttons/tabs at 320, 340 and 390 px in both languages. Default prompt fixtures
are kept; the 894-state comparison below checks the existing fixed-input surface separately.
The supplied ZIP rebuilds byte for byte to its HTML witness. Its source delta is ported into
this chain so that separate views, animal-first sheets and existing calibration stay intact.

The v115 to v158 integration adapts the existing checks where the owner changed a behaviour on purpose: the
"Dress for assembly" preset and its help, the step 4 card ("Final photo pass") after the retouch card, the
"Place" type with its own tab, the sex shown in the header, the named sections of the Body tab (card titles are
the `h3` outside them), the sideways-scrolling tab row, the v126 "Combine head and body" text, the v128 male
"Canon" and abs wording, the v157 bare neck of a head sheet and the v117 child words. The object and place checks
also run on an outdoor location. Its own render-free checks (`tests/ui_v115.py` to `tests/ui_v158.py` in the
supplied ZIP) were run against this build to find port errors; they are not copied, since many assume the
source's grids and face texts.

The golden suite includes Child and Baby for both engines, and a Place (v137) from a fresh page. The smoke suite also
checks the Child and Baby tabs and the image-integration form in both interface languages. The word-filter test runs
in the same Chromium dependency; there are no new Python or JavaScript dependencies.

To review prompt changes against an earlier built page, using the owner's 894 input states:

```sh
python tests/v110b/compare.py /path/to/baseline.html new/merged.html /tmp/seedance-comparison
```

This fixes randomness, uses separate browser contexts, rejects browser errors and empty active
prompts, and writes captures plus differences for review. The optional empty, disabled retouch
card is checked separately. This comparison is a manual review aid; it does not accept new
golden output automatically or measure generated images.

The v110b input HTML is a witness of its ZIP build, not a new build source. The integration
keeps the repository's separate-view and triptych builders; selections change only the
separate cards. Without selections, older saves retain their existing views. The complete
French source notes are preserved under `docs/sources/`; their reported image results are
summarized, with conflicts and current decisions, in `docs/PROMPT-LOG.md`.

## Continuous integration

`.github/workflows/ci.yml` builds and tests every pull request.
On `main`, it also publishes `new/merged.html` to GitHub Pages as `index.html`
(in a fork, set Settings → Pages → Source to "GitHub Actions" first).

`version.py` reads the Conventional Commits since the last `vX.Y.Z` tag: a breaking change
(`feat!:`, `BREAKING CHANGE:`) bumps the major version, a `feat` the minor one, a `fix` or `perf`
the patch; other types make no release, and the first release is `v1.0.0`. Every tag starting
with `v` is a release tag: if the last one is not exactly `vX.Y.Z`, the run stops. CI builds the
page with that version (`SD_VERSION`), shown at the top of the page with the date of the last commit
(`SD_DATE` overrides it), and the smoke test checks both are there.
After a deploy that brings a new version, the `release` job tags the commit and creates a GitHub
release with the page built and tested above attached as `seedance-reference-sheets-vX.Y.Z.html`,
and again as `seedance-reference-sheets.html`, so that
`https://github.com/MMMProd-Org/seedance-reference-sheets/releases/latest/download/seedance-reference-sheets.html`
always downloads the newest version;
it runs no code of the repository, since its token can write to it, and a re-run only replaces
the page. A local build shows the version `version.py` gives for its commit, marked `-pre` (it is not a tag yet), and that
commit's date. `python version.py --check` runs its own checks.

## Making changes

- Interface text: add the French string and its English translation to `i18n/extra.json`. Placeholder patterns (`ex. …`, `autre : ex. …`) are translated by the rules in `build_i18n.py` (`SD_EN_RX`).
- Behaviour of the original app (React components, styles): add an anchored replacement to `patch_new.py`, not JSX.
- Only Tailwind classes already present in the compiled CSS have an effect. A new class produces no style.

## Limits

If the original React source project is ever recovered and rebuilt, none of this layer will be in it: `seedream_new.js` and the replacements in `patch_new.py` would have to be ported into the source.
