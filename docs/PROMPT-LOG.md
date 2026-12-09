# Prompt log

What was changed in the prompts, and what the real renders showed: what works, what does not, what is still to test.
Read it before any change (`AGENTS.md`).

## How to add an entry

- One entry per change or per test, newest first. Never delete an entry: a result that turns out wrong gets a new entry that says so.
- Status: **WORKS**, **DOES NOT WORK**, **TO TEST**, **REJECTED** (dropped before a test, with why), **LEAD** (one conclusive try, not a rule) or **RULE** (a design decision, not an image result).
- Give the model (GPT Image 2.5, Seedream 5.0), the subject and card, the settings that matter, the prompt lines before and after, and the evidence: the user's own words, the render in one line, the release.
- Only the user's test judges a render: the tests of this repository check the prompt text, never the image.
- Do not try again what is marked **DOES NOT WORK** or **REJECTED** without a new reason, written in a new entry.
- Keep this file under 50,000 bytes and 2,000 lines, each line under 2,000 characters, so that one Read returns it whole (`tests/test_prompt_log_gate.py` checks it). Past that, move the oldest entries, whole, to `docs/PROMPT-LOG-ARCHIVE.md`, and leave one line for each here: its title, its status and its lesson.

## 2026-12-09 · Nano Banana 3 · Person, headless body sheet: cellulite drawn on very large glutes, whatever the text

**DOES NOT WORK**, five renders in Nano Banana 3 (owner, 2026-12-09: « ça a ajouté de la graisse à nouveau dans les fesses et la poitrine est trop petite », « non toujours pas bon », « c déjà mieux au niveau poitrine on est bon toujours un peu de cellulite c bizarre », then two renders sent without a comment; « oui » to the notice below). A 32-year-old woman, 177 cm, 62 to 64 kg, slim above the hips, very large, high, projecting glutes, a D bust; the owner's Seedream 5.0 Pro render of the same prompt as the reference. Render 1, the owner's Seedream prompt as it is (`light cellulite on the backs of the thighs and just under the glutes`, `a thin layer of soft fat on the glutes`): fat added to the glutes, the bust too small. Render 2, the glute fat and the hip softness removed, the glutes `built of muscle, not fat`, the cellulite cut to `a few faint, shallow dimples on the backs of the upper thighs only, subtle`, the bust bigger, `not a fitness model` removed: the bust bigger but still short of the owner's wish, the glutes smaller with no projection in profile, the cellulite still there.

Render 3, the glutes by their geometry (`stick out behind the lower back by about the depth of a hand (12 cm)`), the bust a DD, no word of cellulite or dimples, `the skin of the glutes and thighs taut, smooth and uniform`: the bust right (the one gain of the series), a little cellulite. Render 4, as render 3 without `Unretouched`, `deliberately imperfect` and `slightly uneven tone`, the skin `taut and smooth as polished stone over the glutes, hips and thighs`: cellulite still there. Render 5, as render 4 with a flat frontal light (`no grazing light across the glutes and thighs`): cellulite still there, the glutes smaller again. Renders 3 to 5 ask no cellulite; the 2026-10-11 lesson (a negated word is still a word) kept `no cellulite` out. They also say the skin over the glutes smooth, as the clause that worked on a slim body (ALEXIS entry below): it does not hold on very large glutes. No prompt change: the Nano Banana 3 notice now also says that on very large glutes it adds cellulite even when none is asked, and sends those bodies to Seedream 5.0 Pro.

## 2026-12-09 · Nano Banana 3 · Interface: the red notice sends extreme bodies to Seedream 5.0 Pro

**RULE** (owner, 2026-12-09, after the two CARA tests: « marche pas »). No prompt change. The Nano Banana 3 notice no longer says to run a refused generation again as it is (review of PR #101); it now says: may block body sheets more often, if so switch to Seedream 5.0 Pro; it also pulls extreme bodies toward the average (a very marked pear shape, very projected glutes, a dropped bust, sharp muscle definition), for those bodies use Seedream 5.0 Pro. Evidence: SIGRID (definition, veins, dropped bust) and CARA (pear shape, glutes, definition, three renders) entries below. The copy messages say « In Nano Banana 3 » instead of « In Seedream » when it is selected.

## 2026-12-09 · Nano Banana 3 · Person, headless body sheet: an extreme pear shape and its definition dropped

**LEAD** (owner's renders, 2026-12-09, one CARA prompt in both engines: « pour Cara ça va pas du tout … la bonne avec seedream »). CARA (34, 171 cm, 68 kg, `a dramatic pear shape`, hips `about 1.75 times the waist width`, `Extremely large, heavy glutes` `about a hand's width behind the line of the shoulder blades, a deep shelf`, a B to C bust, obliques, V-line, serratus, `Visible veins`, marked cellulite, hard light). Seedream 5.0 Pro: as asked, per the owner. Nano Banana 3: the hips far from 1.75 times the waist, glutes of average size with no shelf or projection in profile; no obliques, serratus, V-line or veins; the bust larger than a B to C; the cellulite as asked. Second body after SIGRID where Nano Banana 3 keeps the fat and the skin and drops the extremes and the definition, toward an average body; both prompts say `deliberately imperfect, not a fitness model`, ALBA, which passes, does not. **DOES NOT WORK**, two tests in Nano Banana 3 (owner's renders, 2026-12-09: « voilà le résultat de ton prompt », then « marche pas »). Test 1, the owner's prompt with three changes: `deliberately imperfect, not a fitness model` removed; the bust `about a B cup`, without `full for her slim frame`; added `In every view the hips and glutes are by far the widest and fullest part of the body.`: the hips barely wider, still no extreme pear, no shelf, average glutes, the bust still larger than a B. Test 2, the prompt rewritten (measures in cm, the pear shape first, the bust `small B`): the same result. The owner had called test 2 the last. No Nano Banana 3 prompt change for these bodies: they go to Seedream 5.0 Pro (entry above).

## 2026-12-09 · Nano Banana 3 · Person, body sheet: the skin over the soft parts smooth and even, no cellulite asked

**WORKS**, one render (owner, 2026-12-09, the ALEXIS prompt of the entry below with only `The hips and thighs stay soft, shaped by gravity, the skin over them smooth and even.`: « c mieux la cellulite a disparu »). **RULE**: on Nano Banana 3 only, while the sheet asks no cellulite, the gravity sentence ends `, the skin over them smooth and even` (`it` for one part) whenever it names the hips, thighs or glutes. Seedream 5.0 Pro, and any sheet that asks cellulite, keep it as before; golden prompts unchanged. Gate, from the review of PR #101: cellulite set to none (or a man), so a body-reference sheet with cellulite set does not get it either.

## 2026-12-09 · Nano Banana 3 · Person, headless body sheet: cellulite drawn though none is asked

**LEAD** (owner's render, 2026-12-09, the Seedream body prompt of a slim 24-year-old, 51 kg, used in Nano Banana 3: « ça marche mais il a tendance à faire de la cellulite alors qu'il y a nulle part de la cellulite de marqué »). The body as asked otherwise (slim, very small bust, no muscle definition, the knees drawn, the arms held out). Light dimpling on the backs of the thighs and just under the glutes in the back and side views. The prompt names no cellulite; the words near it are `a little softness on the hips and thighs`, `Soft body fat, real and uneven`, `The hips and thighs stay soft, shaped by gravity`, `deliberately imperfect`, `Unretouched`. One render: not known whether Seedream 5.0 Pro draws the same from this prompt. The 2026-10-11 lesson stands (a negated word is still a word), so no `no cellulite`. **TO TEST** in Nano Banana 3, by hand: `The hips and thighs stay soft, shaped by gravity.` replaced by `The hips and thighs stay soft, shaped by gravity, the skin over them smooth and even.`; then the original prompt in Seedream 5.0 Pro.

## 2026-12-09 · Nano Banana 3 · Person, headless body sheet: Seedream's prompt, a strong body passes, a defined body with a dropped bust does not

**LEAD** (owner's renders, 2026-12-09, the Seedream body prompt used in Nano Banana 3: « ça marche ALBA », « celui là ça ne marche plus », one SIGRID render seen). ALBA (26, 79 kg, « like a wrestler », flat male-athlete chest, `full, rounded muscles under a thin, even layer of soft fat`, soft light): as asked, per the owner. SIGRID (37, 67 kg, D to E bust with a very strong drop, sharply defined arms, shoulders and back, defined obliques and V-line, `Prominent veins` on hands, forearms, biceps, shoulders and lower legs, hard light `crisp shadows on the muscles and veins`, loose cropped top): an ordinary soft body; no visible muscle definition, no obliques or V-line, no veins anywhere; the bust medium, high and round under the top, no drop or crease; the scars on the left shoulder, the abdomen and below the knees drawn, the pooch drawn, cellulite drawn. The text Nano Banana 3 kept is what ALBA also asks (fat, skin, marks); what it dropped is the definition, the veins and the dropped bust, each also asked as « deliberately imperfect » against `A real, ordinary woman's body ... not a fitness model`, which SIGRID says and ALBA does not (`A real, strong woman's body ... not a 3D character`). One render, one engine: cause not isolated (the ordinary/not-a-fitness-model phrase, the bust drop words (the owner's v76 to v95 lessons: the « Tombante » wording blocked on Seedream), or the engine smoothing). **TO TEST**, the same SIGRID prompt in Nano Banana 3 with only `A real, ordinary woman's body, deliberately imperfect, not a fitness model:` replaced by `A real, strong woman's body, deliberately imperfect, not a 3D character:`; then the same prompt in Seedream 5.0 Pro, to tell the engine from the text. No prompt change until then.

## 2026-12-09 · All · Engines: GPT Image 2.6, Seedream 5.0 Pro, Nano Banana 3

**RULE** (owner, 2026-12-09: « expliquer pourquoi on reste sur Seedream 5.0 Pro … la qualité et la précision du rendu est supérieure à 5.5 qui ne modifie pas ce qu'on veut », « change GPT Image 2.5 par 2.6 », « ajouter nano banana 3 qu'on personnalisera au fur et à mesure des découvertes de soucis », « pour le moment nano banana réagit de la même façon que seedream », « nano banana va avoir plus de blocage de corps (il faut prévenir l'utilisateur) »). No prompt change: the names are interface text. The model switch offers GPT Image 2.6, Seedream 5.0 Pro and Nano Banana 3; Nano Banana 3 copies Seedream 5.0 Pro's prompts word for word (same model value, a flag of its own) and shows a red notice that it may block body sheets more often. Under the switch, why Seedream 5.0 Pro stays the reference. Earlier entries keep the names of their time (GPT Image 2.5, Seedream 5.0).

## 2026-11-24 · Blender agent · Person, "Agent 3D" (bust): V11 checks the areola mask, and a tint alone

**RULE** (review of PR #100). With only « Bord » set, or only « Teinte », V11 read `par côté : .` with no criterion, and a tint alone also printed `Noms  déjà pris`. V11 now checks `masque vrai` (`mask true`) whenever an edge or outline is set, with `, G ≠ D` for « Irrégulière » (in place of `contours G ≠ D`); with a tint alone it checks `maillage des aréoles inchangé` and step M no longer names vertex groups to reserve. Import now drops an "Agent 3D" chip value outside its list. The longest settings: 9,998 characters in French.

## 2026-11-24 · Blender agent · Person, "Agent 3D" (bust): an areola setting left on Auto keeps the mesh's own

**RULE** (review of PR #100). With the areola size on Auto, setting only « Bord » asked a disc centred on C, and setting only « Forme » asked weight 1 inside, 0 outside: the setting left on Auto overrode the mesh's own outline or edge, although its hint says the prompt says nothing of it. The mask now reads `contour du mesh` (`the mesh's outline`) for an outline left on Auto and `bord du mesh` (`the mesh's edge`) for an edge left on Auto. With a size set, the disc and the weight 1 inside, 0 outside stay, as the size already asked them. The longest settings are unchanged (9,994 characters in French).

## 2026-11-24 · Image edit (engine not stated) · Person, "Agent 3D" (bust) as an edit prompt: « Fondu, sans anneau », two renders

**WORKS** for the edge in render 2, **LEAD** overall: one render of two (owner's two renders, 2026-11-24, local build v1.15.0-pre at commit 2b44bb7, the settings of the « Net » entry with « Fondu », prompt line `aréoles pâles, presque couleur de peau ; bord fondu, sans anneau ; pas rondes : un peu ovales, mamelon décentré, les deux différentes`). Render 1: the areola on the screen's left still shows a concentric ring, a lighter band then a darker rim, like a target; the one on the right is blended, a little oval, nipple slightly off-centre. Render 2: both areolas blended into the skin with no ring or drawn rim, pale, the two different (the left fainter, the right pinker), outlines not round. Three areolas of four without a ring, against one in six with `bord fondu` alone: naming the ring helps. A render with a ring is still possible; keep the one without, or retouch the ringed side by hand.

## 2026-11-24 · Image edit (engine not stated) · Person, "Agent 3D" (bust) as an edit prompt: « Fondu », two renders

**DOES NOT WORK** for the edge (owner's two renders, 2026-11-24, local build v1.15.0-pre, the settings of the entry below with « Fondu » in place of « Net », as asked). Render 1: the areola on the screen's left still ringed by a thin darker line inside its edge, the one on the right soft-edged and a little irregular, as with « Net ». Render 2: both areolas larger (about 0.4 of the breast's width), round, each with a sharp, darker rim and a grainy inside, the rim showing as a drawn circle in both profiles. Across the three renders, one areola in six has the blended edge of the owner's photo; `bord fondu` (two words, the prompt box being full) did not remove the ring. **RULE**: « Fondu » now says `bord fondu, sans anneau` (`blended edge, no ring`); `bord inégal` leaves « Irrégulière » to keep the box under 10,000 characters. **TO TEST**, one render; if the ring stays, the owner's hand retouch (agreed stop).

## 2026-11-24 · Image edit (engine not stated) · Person, "Agent 3D" (bust) as an edit prompt: tint, edge and outline, first render

**LEAD** (owner's render, 2026-11-24, local build v1.15.0-pre, his body sheet edited with the agent prompt; « Grandes », « Plate », « Pâles », « Net », « Irrégulière », nipples Auto). Pale pink areolas, about a third of the breast's width in the front view (about 37 px for 107 px, read on the enlarged crop), flush. The two differ: the one on the screen's right a little irregular, softer at the edge, the nipple slightly off its centre; the one on the screen's left a regular disc ringed by a thin, sharp darker line, the nipple centred. « Net » gave that drawn ring, unlike the owner's photo (edge blended in). **TO TEST**: the same with « Fondu ».

## 2026-11-24 · Blender agent and Seedream 5.0 · Person, "Agent 3D" (bust): the areola's tint, edge and outline

**RULE** (owner, 2026-11-24, a photo of a real bust: « est ce que le HTML peut prévoir ce genre d'areole ? », « l'aréole n'est pas parfaite elle est un peu tordu »; « oui envoie le html ensuite pas besoin d'envoyer sur github avant la validation »). Three settings in the « Agent 3D » card, Auto by default (the prompt unchanged): « Teinte de l'aréole » (Pâles, Rosées, Foncées), « Bord de l'aréole » (Fondu, Net), « Forme de l'aréole » (Ronde, Irrégulière). The context line, read by an image model, adds e.g. `pale areolas, almost skin-coloured; blended edge; not round: slightly oval, uneven edge, nipple off-centre, the two different`. The Blender agent draws the edge and the outline in the areola vertex groups (`mask areole_G, areole_D: ellipse 0.85, wavy edge, off-centre, L ≠ R, weight 1→0 from 0.85 to 1.15 r`), checks `outlines L ≠ R`; the tint stays texture work, out of its scope. No published data read on an areola's tint, edge or outline: design choices. The longest agent prompt stays under 10,000 characters (9,994 in French). **TO TEST** on a render, local build only (not pushed, owner's validation first).

## 2026-11-24 · GPT Image 2.5 and Seedream 5.0 · Animal sheet: the eyes asked only in the views that show them

**RULE** (GPT's audit of v1.14.1, F05, a framing note, no render; owner: « fait ce qu'il faut en mode dev senior lead architect »). The animal sheet asked `The head is clearly visible in every view, with its eyes, ears and markings readable`, with a rear view among the four: the eyes cannot show there unless the head turns to the camera. Now `The head is clearly visible in every view, with its ears and markings readable, and its eyes in the views that show them`. Nothing new on the head's direction. Golden prompts change by these words (Animal, both engines). **TO TEST** on a render: the rear view shows the back of the head.

## 2026-11-24 · GPT Image 2.5 and Seedream 5.0 · Object, vehicle: the stated state wins over the closed doors

**RULE** (GPT's audit of v1.14.1, F03, reproduced in Chromium; owner: « fait ce qu'il faut en mode dev senior lead architect »). With « État du moment » `left front door open`, a car's sheet said `Current state ...: left front door open.` and then `all doors, hood and trunk closed`. With a state written, the presentation's closed openings now read `... closed, except an opening the current state above names as open; every other one stays closed` (car, boat, aircraft, tracked and other vehicles); with none, unchanged. Both engines. **TO TEST** on a render: the named door open, the others closed.

## 2026-11-24 · GPT Image 2.5 and Seedream 5.0 · Object without a photo or a real model: lettering it asks for is allowed

**RULE** (GPT's audit of v1.14.1, F04, reproduced in Chromium; owner: « fait ce qu'il faut en mode dev senior lead architect »). An original object whose description or « Marques et détails » ask for lettering (`HELLO printed in large black letters on the front`) ended with `No text, labels, numbers, watermarks or logos anywhere in the image.`, forbidding it. With the lettering words the person's marks already use (v94: `reading`, `letters`, `text`, a quoted word...), it now ends `No captions, labels, panel numbers, watermarks or logos added to the image; the only lettering is the one described above.`; without them, or with them only negated (`no text`), it keeps `No text`. A photo or a real model keeps its own ending. Both engines. **TO TEST** on a render: the word drawn, no caption added.

## 2026-11-24 · Interface · Export and import: the values the app saves itself come back

**RULE** (GPT's audit of v1.14.1, F01, reproduced in Chromium; owner: « fait ce qu'il faut en mode dev senior lead architect »). No prompt change. A GPT head copy records the beauty level and the corpulence it was made with (`headLooks`, `headFat`: numbers, or `2/3` with the face fat) in fields whose default is `""`; the import checked them against that type, dropped them (« 2 values outside the possible choices »), and the load filled them from the current settings, so after a change of looks the next head prompt changed its strategy. They now pass as a number or a text, and a head copy saved before these fields existed gets each missing one on its own, never overwriting the other. Found on the way, on the owner's own exports (`planches_perso_2026-11-23_*.json`): the eye and nose sliders save `xsmall`, `medium`, `xnarrow`, `xwide`, absent from the old chip lists the import checked, so « Taille des yeux » and « Nez, largeur » came back as Auto (his three files: eyes « Moyens » lost, « 1 value outside the possible choices »). Both fixed; an export now imports with no value announced outside the choices.

## 2026-11-24 · GPT Image 2.5 and Seedream 5.0 · Person, headless body sheet: the marks typed by hand, kept unless they sit on the face

**RULE.** A headless body sheet now leaves out only the parts of the marks that sit on the face, are worn on it or name only a face part, so a body tattoo written with a face word stays (TO TEST). [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-24--gpt-image-25-and-seedream-50--person-headless-body-sheet-the-marks-typed-by-hand-kept-unless-they-sit-on-the-face)

## 2026-11-24 · GPT Image 2.5 · Person, head sheet: the image comes out 16:9 although the prompt asks 2.7:1

**LEAD.** The GPT head sheet asks 2.7:1 and comes out 16:9, inside the [0.4, 2.5] width/height range of Seedance 2.5 reference images: no change. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-24--gpt-image-25--person-head-sheet-the-image-comes-out-169-although-the-prompt-asks-271)

## 2026-11-24 · Seedream 5.0 · Person, « Retouche ventre » card at « Très léger » on the target-B sheet (v1.14.1)

**LEAD.** Measured against the sheet, L = 284 px: below the navel the front line 15 to 19 px forward in the left profile on both renders (about 0.07 L, about 2 cm for about 1 cm asked); the right profile 2 to 5 px (render 1) and 11 to 15 px (render 2). [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-24--seedream-50--person--retouche-ventre--card-at--très-léger--on-the-target-b-sheet-v1141)


## 2026-11-23 · Seedream 5.0 · Person, « Retouche ventre » card: a red line when its pooch is « Aucun » with belly fat

**RULE.** Interface text only, no prompt changes: with « Graisse : ventre » from « Légère » and the card's « Bidon sous le nombril » on « Aucun », the card says in red that without a pooch in this retouch Seedream draws almost none. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--seedream-50--person--retouche-ventre--card-a-red-line-when-its-pooch-is--aucun--with-belly-fat)


## 2026-11-23 · Blender agent and Seedream 5.0 · Person, "Agent 3D : fesses": the opening line

**RULE** (owner, 2026-11-23, his edit of the start: « attends autre chose pour le bas, j'ai changé une partie juste le début, ça par ça, fais le changement »). The context line now breaks after the bottom (`Il porte un bas de maillot tanga ou un string.`) and the goal reads `Objectif : version enlever le bas, au repos, debout, …` instead of `Objectif : version nue des fesses, …`, his words as written; English `Goal: the version with the bottom removed, …`. **TO TEST**.

## 2026-11-23 · Seedream 5.0 · Person, body sheet: « Cuisses : Fines » says narrow thighs, only the thighs

**RULE.** With « Fines », the shoulders, arms and bust came out smaller as well, while the only clause that changed was `average, proportionate thighs that taper clearly to the knees, not bulky` → `slim thighs, clearly narrower than the hips`. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--seedream-50--person-body-sheet--cuisses--fines--says-narrow-thighs-only-the-thighs)


## 2026-11-23 · Seedream 5.0 · Person, body sheet: the card's pooch as one curve, at « Très léger » (PR #87 build)

**LEAD.** Against that sheet, in profile: the front line 14 to 18 px forward below the navel (left, about 2 cm, for about 1 cm asked), 11 to 15 px and 5 to 8 px (right); it now rises from the navel and its top is spread, and the step back in at the waistband is 5 to 13 px over about 2 cm of height, against 19 to 23 px at once before. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--seedream-50--person-body-sheet-the-cards-pooch-as-one-curve-at--très-léger--pr-87-build)


## 2026-11-23 · Seedream 5.0 · Person, body sheet: the pooch drawn in the sheet, « Graisse : ventre » on « Légère » (v1.12.0)

**DOES NOT WORK.** The prompt said `and a small, soft pooch of fat just below the navel` in its first sentence and `a small, smooth bulge of soft fat that rounds the lower belly slightly forward in profile`; the rest of the sheet asks for sharp abs (`clear shadow lines`, the outer grooves « Marquées »). [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--seedream-50--person-body-sheet-the-pooch-drawn-in-the-sheet--graisse--ventre--on--légère--v1120)


## 2026-11-23 · Seedream 5.0 · Person, body sheet: the pooch as one curve into the waistband, no sag

**RULE.** The card's pooch is now `one smooth, shallow curve of soft fat that starts at the navel and runs down into the bottom's waistband, its fullest point about a third of the way from the navel to the waistband`, and `the waistband sits on the curve without cutting into it: no fold, no crease, no overhang, nothing hanging over the waistband`. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--seedream-50--person-body-sheet-the-pooch-as-one-curve-into-the-waistband-no-sag)


## 2026-11-23 · Seedream 5.0 · Person, body sheet: the card at « Très léger » without depth (v1.12.0)

**DOES NOT WORK.** « Très léger » came out two to three times the size asked, its fullest point just above the waistband and a fold hanging over it: a smaller word does not give a smaller pooch. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--seedream-50--person-body-sheet-the-card-at--très-léger--without-depth-v1120)

## 2026-11-23 · Seedream 5.0 · Person, body sheet: the card at « Léger » and +33 % on the 63 kg sheet (test build)

**DOES NOT WORK / RULE.** On the 63 kg sheet the depth went mostly to the belly again (fifth render); the card's added depths are drawn in red with a warning (PR #86). [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--seedream-50--person-body-sheet-the-card-at--léger--and-33--on-the-63-kg-sheet-test-build)

## 2026-11-23 · Seedream 5.0 · Person, body sheet: « Pleins et lisses » without « lean frame », at 52 kg (test build)

**DOES NOT WORK.** Without `lean frame` at 52 kg the body came out drier still (eight abs for four, striated deltoids, veins); next, « Moyenne » at 64 kg. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--seedream-50--person-body-sheet--pleins-et-lisses--without--lean-frame--at-52-kg-test-build)

## 2026-11-23 · Seedream 5.0 · Person, body sheet: « Pleins et lisses » never with a lean frame

**RULE.** With « Pleins et lisses », a slim build no longer says `lean`, the hip bones or the ribs (TO TEST). [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--seedream-50--person-body-sheet--pleins-et-lisses--never-with-a-lean-frame)

## 2026-11-23 · Seedream 5.0 · Person, body sheet: the « Ventre et torse » card at « Léger » and +33 % (v1.8.0)

**DOES NOT WORK / LEAD.** At « Léger » and +33 % the depth went to the front with the pooch, so « Léger » looked « Marqué »; next, the pooch alone, without depth. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--seedream-50--person-body-sheet-the--ventre-et-torse--card-at--léger--and-33--v180)

## 2026-11-23 · Seedream 5.0 · Person, body sheet: « Pleins et lisses » at 52 kg (v1.8.0)

**DOES NOT WORK.** « Pleins et lisses » at 52 kg with « Mince » still gave a dry body, abs, back and forearm tendons sharp, the arms not large. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--seedream-50--person-body-sheet--pleins-et-lisses--at-52-kg-v180)

## 2026-11-23 · Seedream 5.0 · Person, body sheet: « Avant-bras » at « Développés » and « Très développés » (test build)

**LEAD / RULE.** « Développés » and « Très développés » forearms barely changed (+8 to 10 % below the elbow, the two levels alike); on Seedream big forearms are now also said in the first sentence (TO TEST). [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--seedream-50--person-body-sheet--avant-bras--at--développés--and--très-développés--test-build)

## 2026-11-23 · GPT Image 2.5 and Seedream 5.0 · Person, body sheet: « Avant-bras »

**RULE.** A chip row « Avant-bras » after « Triceps », Auto says nothing; from « Développés » up the forearms are full and smooth below the elbow, the wrists slim, and count as big arms (TO TEST). [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-23--gpt-image-25-and-seedream-50--person-body-sheet--avant-bras-)

## 2026-11-22 · Seedream 5.0 · Person, body sheet: the « Ventre et torse » card on Auto (v1.8.0)

**DOES NOT WORK / LEAD.** The card on Auto worked on one profile only (depth +20 % left, unchanged right); a button now replaces one profile with the other flipped (PR #82). [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-22--seedream-50--person-body-sheet-the--ventre-et-torse--card-on-auto-v180)

## 2026-11-19 · Seedream 5.0 · Person, body sheet: the « Ventre et torse » card's own settings

**RULE / TO TEST.** Two chip rows in the card, the pooch (half a finger to two fingers) and the profile depth (+10 % to +33 %), Auto keeping the prompts as before. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-body-sheet-the--ventre-et-torse--cards-own-settings)


## 2026-11-19 · Seedream 5.0 · Person, body sheet: the arms forward in profile, then the « Ventre et torse » card on it (v1.6.1-pre)

**WORKS / LEAD.** The arms hang down the middle of the side and the back line shows; a finger's width of pooch came out about as asked, a little too much for the owner. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-body-sheet-the-arms-forward-in-profile-then-the--ventre-et-torse--card-on-it-v161-pre)


## 2026-11-19 · GPT Image 2.5 and Seedream 5.0 · Person and child, body sheets: the arm of the side views

**RULE.** The hanging arm hid the back line in profile: every standing body sheet now ends its arms text with `; in the side views the arms hang slightly forward, the back line clear` (TO TEST). [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--gpt-image-25-and-seedream-50--person-and-child-body-sheets-the-arm-of-the-side-views)

## 2026-11-19 · Seedream 5.0 · Person, body sheet: the card with the front line held (v1.6.1-pre, `ventre-torse-3`)

**DOES NOT WORK / RULE.** The belly still moved forward and the back hardly gained: three wordings of the back/front split gave the same result, so text alone has reached its ceiling; the text stays. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-body-sheet-the-card-with-the-front-line-held-v161-pre-ventre-torse-3)

## 2026-11-19 · Seedream 5.0 · Person, body sheet: the corrected « Ventre et torse » card (v1.6.1-pre)

**WORKS in part / RULE.** Waist depth +19% but two thirds of it in front and a round belly; the depth line now puts all of it at the back and the pooch's fullest point below the navel. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-body-sheet-the-corrected--ventre-et-torse--card-v161-pre)

## 2026-11-19 · Seedream 5.0 · Person, body sheet: the « Ventre et torse » card on the third render

**DOES NOT WORK / RULE.** The depth line pushed the belly out a second time and the body came out softer; the depth now goes mostly to the back, and every muscle keeps its size and definition. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-body-sheet-the--ventre-et-torse--card-on-the-third-render)

## 2026-11-19 · Seedream 5.0 · Person, body sheet: eighth render (v1.6.0), the card's pooch from « Visible » too

**LEAD / RULE.** Large smooth muscles, a deeper trunk, the pooch barely there without retouche; the « Ventre et torse » card shows with belly fat « Visible » too. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-body-sheet-eighth-render-v160-the-cards-pooch-from--visible--too)

## 2026-11-19 · Seedream 5.0 · Person, body sheet: the « Ventre et torse » retouche card

**RULE.** Card « Retouche : ventre et torse » (button « Ventre »), shown with belly fat « Légère » or a torso depth: edits the torso only, the pooch about a finger's width past the upper abs, the depth as set. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-body-sheet-the--ventre-et-torse--retouche-card)

## 2026-11-19 · GPT Image 2.5 and Seedream 5.0 · Person, body sheet: « Épaisseur du torse »

**RULE.** « Épaisseur du torse (de profil) »: Auto, Fin (a shallow torso in profile) or Épais (a deep trunk, the waist nearly as deep as the chest), both engines. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--gpt-image-25-and-seedream-50--person-body-sheet--épaisseur-du-torse-)

## 2026-11-19 · Seedream 5.0 · Person, body sheet: the pooch by a free retouch of the sheet

**WORKS**, a little too much: « Retouche libre » on his best sheet drew a clear pooch in both profiles, more than his photo; next, the same retouch at half depth. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-body-sheet-the-pooch-by-a-free-retouch-of-the-sheet)

## 2026-11-19 · Seedream 5.0 · Person, body sheet: sixth and seventh renders, the pooch, « 4 carreaux + ligne centrale »

**DOES NOT WORK / RULE.** Three belly-fat texts drew no pooch on a muscular body: no more words, the retouch of the sheet instead; new abs style « 4 carreaux + ligne centrale », both engines. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-body-sheet-sixth-and-seventh-renders-the-pooch--4-carreaux--ligne-centrale-)

## 2026-11-19 · Seedream 5.0 · Person, body sheet: fifth render, « Pleins et lisses » and the lead's pooch

**LEAD.** « Pleins et lisses »: smooth arms and back, no cuts, arms thinner; the lead's pooch a slight rounding above the tanga, weaker than his photo; back dimples on Auto drawn, to test with « Aucune ». [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-body-sheet-fifth-render--pleins-et-lisses--and-the-leads-pooch)

## 2026-11-19 · Seedream 5.0 and GPT Image 2.5 · Person, body sheet: large muscles without the cuts, « Aspect des muscles »

**DOES NOT WORK / RULE.** « Discrets » on every zone still drew cut shoulders and back; new « Aspect des muscles »: « Pleins et lisses » keeps the sizes and reads every zone as « Discrets » (abs apart), full rounded muscles under a thin layer of soft fat. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50-and-gpt-image-25--person-body-sheet-large-muscles-without-the-cuts--aspect-des-muscles-)

## 2026-11-19 · Seedream 5.0 · Person, body sheet: third render, the lower-belly pooch not drawn, the line above the tanga

**DOES NOT WORK / RULE.** The lower-belly pooch not drawn on a muscular body; a faint line above the tanga on all three renders; with belly fat « Légère » the Seedream lead says `a small, soft pooch of fat just below the navel`. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-body-sheet-third-render-the-lower-belly-pooch-not-drawn-the-line-above-the-tanga)

## 2026-11-19 · Seedream 5.0 · Person, body sheet: the second render measured, and the self-review's fixes

**DOES NOT WORK / REJECTED / RULE.** Short legs still at about 44% for 48% asked: no more words for leg length, a proportion guide next; the taller slit navel rejected; belly fat « Légère » with « Plat, lisse » says a firm, smooth upper stomach. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-body-sheet-the-second-render-measured-and-the-self-reviews-fixes)

## 2026-11-19 · All · One final version, its number and date at the top

**RULE.** PR #64 and the untitled « Agent 3D » prompts merged into one release; the header shows `vX.Y.Z · YYYY-MM-DD` on every build. No prompt changes. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--all--one-final-version-its-number-and-date-at-the-top)

## 2026-11-19 · Seedream 5.0 and GPT Image 2.5 · Person, body sheet: second render, back dimples, serratus, belly fat, arms

**DOES NOT WORK / RULE.** « Aucune » back dimples and serratus drew them anyway: both now say a smooth surface; belly fat « Légère » asks a small bulge below the navel; « Triceps » set apart from « Biceps »; arms from « Développés » said in the first sentence. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50-and-gpt-image-25--person-body-sheet-second-render-back-dimples-serratus-belly-fat-arms)

## 2026-11-19 · Seedream 5.0 · Person, headless body sheet: first render with the side settings, short legs

**LEAD / DOES NOT WORK.** Side lines, central groove and V show but soft; the crotch at about 44% for 48% asked; « Coureur » with short legs no longer says long legs. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--seedream-50--person-headless-body-sheet-first-render-with-the-side-settings-short-legs)

## 2026-11-19 · GPT Image 2.5 and Seedream 5.0 · Person, body sheet: side lines of the abs, obliques, lower-belly V, serratus

**TO TEST.** Four Auto-by-default settings after the abs (side lines, obliques, lower-belly V, serratus), one positive line in both engines, hidden on a soft or fat belly and under the outfit parts that cover them. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-11-19--gpt-image-25-and-seedream-50--person-body-sheet-side-lines-of-the-abs-obliques-lower-belly-v-serratus)

## 2026-10-29 · Blender agent and Seedream 5.0 · Person, both "Agent 3D" prompts without a title or a CONTEXT heading

**RULE.** The two "Agent 3D" prompts open with their context line, no title or CONTEXT heading. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-29--blender-agent-and-seedream-50--person-both-agent-3d-prompts-without-a-title-or-a-context-heading)

## 2026-10-29 · GPT Image 2.5 and Seedream 5.0 · Every sheet: a neutral 18% grey backdrop

**RULE.** Every backdrop says `neutral 18% grey` (about sRGB 118, 118, 118, no tint), both engines: the renders had a blue, dark backdrop. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-29--gpt-image-25-and-seedream-50--every-sheet-a-neutral-18-grey-backdrop)

## 2026-10-29 · Blender agent and Seedream 5.0 · Person, "Agent 3D : fesses": the bottom removed, the natural drop of the glutes

**RULE.** A second Agent 3D panel in "Hanches" writes the owner's Blender prompt from the sheet: the bottom removed, the glutes lowered only to a ptosis grade read from the glute settings (Gonzalez 2006, À VALIDER), never lifted. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-29--blender-agent-and-seedream-50--person-agent-3d--fesses-the-bottom-removed-the-natural-drop-of-the-glutes)

## 2026-10-29 · Seedream 5.0 · Person, step 4 "Final photo pass" on a bare body sheet

**DOES NOT WORK / WORKS for one view.** An edit asking only for a photographic finish changed almost nothing (luma correlation 0.987), and the whole sheet asked as a new photograph no better; the back view alone, centred in a 16:9 frame, worked in three renders of three; the front view and a profile were refused by the platform. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-29--seedream-50--person-step-4-final-photo-pass-on-a-bare-body-sheet)

## 2026-10-28 · Seedream 5.0 · Person, body sheet: fat zones at « Légère », and soft thighs never "lean"

**DOES NOT WORK / RULE.** Fat zones at « Légère » showed no difference on a slim build said `slim` seven times; the thighs no longer say `lean` once the legs are soft. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-28--seedream-50--person-body-sheet-fat-zones-at--légère--and-soft-thighs-never-lean)

## 2026-10-28 · Seedream 5.0 and Blender agent · Person, "Agent 3D": the bottom kept

**DOES NOT WORK / RULE.** The edit changed the bottom; the context line now says only the top is removed and the Blender agent hides the top only. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-28--seedream-50-and-blender-agent--person-agent-3d-the-bottom-kept)

## 2026-10-28 · Seedream 5.0 · Person, the "Agent 3D" text as an edit prompt: the domed areola, a guide image, then the puffy-areola wording

**LEAD.** A clay guide image gave the areola dome but its color and look; each realism pass flattened it again. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-28--seedream-50--person-the-agent-3d-text-as-an-edit-prompt-the-domed-areola-a-guide-image-then-the-puffy-areola-wording)

## 2026-10-28 · Seedream 5.0 · Person, the "Agent 3D" text as an edit prompt: the domed areola, third try

**DOES NOT WORK.** The third wording gave no distinct areola dome; at this sheet's scale the relief spans 2 or 3 px, so the text has reached its ceiling. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-28--seedream-50--person-the-agent-3d-text-as-an-edit-prompt-the-domed-areola-third-try)

## 2026-10-28 · Blender agent and Seedream 5.0 · Person, "Agent 3D": the prompt within 10,000 characters

**RULE / TO TEST.** The « Agent 3D » prompt cut under the 10,000-character limit; every step, check and stop rule kept. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-28--blender-agent-and-seedream-50--person-agent-3d-the-prompt-within-10000-characters)

## 2026-10-28 · Seedream 5.0 · Person, the "Agent 3D" text as an edit prompt: the domed areola, second try

**DOES NOT WORK / RULE.** Still no areola dome; « Bombée » is now said by what each view shows, the side views first. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-28--seedream-50--person-the-agent-3d-text-as-an-edit-prompt-the-domed-areola-second-try)

## 2026-10-28 · Seedream 5.0 · Person, the "Agent 3D" text as an edit prompt: nipples and areolas

**DOES NOT WORK / RULE.** The « Agent 3D » text used as an edit prompt drew no areola dome; its context line now says each nipple and areola choice in plain words. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-28--seedream-50--person-the-agent-3d-text-as-an-edit-prompt-nipples-and-areolas)

## 2026-10-28 · Blender agent · Person, "Agent 3D": areola relief and tubercles

**RULE.** Two « Agent 3D » choices, Auto by default: « Relief de l'aréole » (Plate, En plateau, Bombée) and « Tubercules de Montgomery », geometry only, checked in V11. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-28--blender-agent--person-agent-3d-areola-relief-and-tubercles)

## 2026-10-28 · Blender agent · Person, "Agent 3D": nipples and areolas

**RULE.** "Mamelons" and "Aréoles" in the "Agent 3D" panel: Auto leaves the agent prompt unchanged; a type set adds published targets in millimetres (Lee 2008, Sanuki 2009, Demiröz 2021, Park 1999), À VALIDER. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-28--blender-agent--person-agent-3d-nipples-and-areolas)

## 2026-10-28 · GPT Image 2.5 / Seedream 5.0 · Person, body sheet: tuberous bust, low placement, bust veins

**RULE / TO TEST.** Bust options « Tubéreuse », « Basse » and « Veines du buste » for adults; an Auto that set every large bust low was rejected. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-28--gpt-image-25--seedream-50--person-body-sheet-tuberous-bust-low-placement-bust-veins)

## 2026-10-28 · GPT Image 2.5 / Seedream 5.0 · v115 to v158 integration

**RULE / TO TEST / DOES NOT WORK.** The owner's v158 merged three ways, this repository's places, faces, light and flows kept; the v128 "Discrets" abs on his very slim body to test; his edited render: crotch at 40% for 48%. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-28--gpt-image-25--seedream-50--v115-to-v158-integration)

## 2026-10-19 · Seedream 5.0 · Person, body reference · README example

**LEAD.** An owner-selected four-view Seedream body sheet kept for the README; no prompt change. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-19--seedream-50--person-body-reference--readme-example)

## 2026-10-17 · GPT Image 2.5 / Seedream 5.0 · v114b integration

**RULE / DOES NOT WORK / TO TEST.** The owner's v114b merged: free outfit text, vehicle staging, Face Character on Auto traits; a free-outfit change no longer breaks the copied-face signature. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-17--gpt-image-25--seedream-50--v114b-integration)

## 2026-10-17 · GPT Image 2.5 / Seedream 5.0 · Photo head tracking

**RULE.** PR #56: the clothing-only line stays in the head prompt, out of the face signatures. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-17--gpt-image-25--seedream-50--photo-head-tracking)

## 2026-10-17 · GPT Image 2.5 and Seedream 5.0 · v111/v112 integration

**RULE / TO TEST.** The owner's v112 merged: a photo can supply the clothes, Seedream people from photos and in 3D/2D, photo-only keeps the photos unchanged. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-17--gpt-image-25-and-seedream-50--v111v112-integration)

## 2026-10-16 · Seedream 5.0 · Person, male Canon head · explicit brows and jaw

**RULE.** Canon's jaw and brow cues only with those controls on Auto. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-16--seedream-50--person-male-canon-head--explicit-brows-and-jaw)

## 2026-10-16 · GPT Image 2.5 and Seedream 5.0 · Child head · nose width and hidden adult Beauty

**RULE.** The child nose takes the full width scale; the adult Beauty never widens a child's nose. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-16--gpt-image-25-and-seedream-50--child-head--nose-width-and-hidden-adult-beauty)

## 2026-10-16 · GPT Image 2.5 and Seedream 5.0 · v110b integration from the owner's second line

**RULE / DOES NOT WORK / TO TEST.** The owner's v110b merged: this repository's calibrated faces, light and flows kept; reported v96 to v99 belly-projection wordings and the v102 head-size framing did not work; do not tune the belly text again without a new experiment. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-16--gpt-image-25-and-seedream-50--v110b-integration-from-the-owners-second-line)

## 2026-10-12 · GPT Image 2.5 and Seedream 5.0 · Person · the owner's second v95 line in the app (v1.2.0)

**RULE.** (v1.2.0). The owner's second v95 line merged into the app: this repository's recalibrated faces, the v1.1.2 Seedream body light, its "Retouche libre" (empty copies nothing), the four-close-up GPT head sheet, an engine nobody picked follows the subject. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-12--gpt-image-25-and-seedream-50--person--the-owners-second-v95-line-in-the-app-v120)

## 2026-10-11 · Seedream 5.0 · Person, headless body sheet · the test's three changes in the app (v1.1.2)

**WORKS.** (v1.1.2, the user's test). On a lean Seedream body, zones at "Discrets" share one phrase (`barely visible muscles, no muscle bulk`), the pear bust loses `as often on lean athletic women`, marked veins get a light that brings them out with the muscles smooth; other settings **TO TEST**. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-11--seedream-50--person-headless-body-sheet--the-tests-three-changes-in-the-app-v112)

## 2026-10-11 · Seedream 5.0 · Person, headless body sheet · too muscular, not slim

**TO TEST**, then works as the entry above. About ten athletic cues outweighed five slim ones; a negated word is still a word; giving marked veins the soft light was **REJECTED**. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-11--seedream-50--person-headless-body-sheet--too-muscular-not-slim)

## 2026-10-10 · Seedream 5.0 · Person, retouch card · help of "Autres retouches" (v1.1.1)

**WORKS.** (v1.1.1). Interface text only: the help above "Autres retouches" says what its text is for. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-10--seedream-50--person-retouch-card--help-of-autres-retouches-v111)

## 2026-10-10 · GPT Image 2.5 and Seedream 5.0 · Object, clothing kept as in the photo · "On an invisible mannequin" (v1.1.0)

**WORKS.** (v1.1.0). Optional "On an invisible mannequin" for clothing kept as in the photo: views 1 and 2 on a ghost mannequin, view 3 laid flat. [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#2026-10-10--gpt-image-25-and-seedream-50--object-clothing-kept-as-in-the-photo--on-an-invisible-mannequin-v110)

## Owner's second line · lessons from tool versions v76 to v95

**RULE / WORKS / DOES NOT WORK / TO TEST.** [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#owners-second-line--lessons-from-tool-versions-v76-to-v95): content filters (the Tombante wording blocked, not the size; never rework a prompt to get past Seedream's filter), reference outfits at Very generous, bust size and drop (the text reached its ceiling for the drop: use a shape guide image), builds, face fixes, and the working method (fixed-randomness grids, hashed files, no `\b` next to an accented letter). Read it before changing those prompts.

## Before v1.0.0 · lessons from tool versions v1 to v75

**RULE / WORKS / DOES NOT WORK / TO TEST.** [Full entry, unchanged](PROMPT-LOG-ARCHIVE.md#before-v100--lessons-from-tool-versions-v1-to-v75): model-specific references, framing, adult/child limits, calibrated bodies and faces, photo identity, short concrete wording, and known limits of image models. Read its rules before changing those prompts.
