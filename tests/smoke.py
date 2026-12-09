"""Smoke test for the built page. See docs/BUILD.md for how to build and run it.

Optional argument: path to another built page (used to check the test fails on a bad build).
"""

import os
import pathlib
import re
import subprocess
import sys

from playwright.sync_api import expect, sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
page_path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "new" / "merged.html"

# Visible strings that are the same in French and English.
SAME_IN_BOTH = {
    "Afro", "Aluminium", "Auburn", "Bandana", "Beige", "Blazer", "Blond", "Cargo", "Cellulite", "Dad bod",
    "Dark", "Denim", "Description", "Dreadlocks", "Format", "Imperfections", "Long", "Moustache",
    "Musculature", "Musculature (volume)", "Nude", "Parka", "Smoky", "Style", "T-shirt", "Texture",
    "Twists", "Type", "Undercut", "Visible",
    # v140 silhouette types, v158 ptosis grades (Regnault, Roman numerals)
    "III", "Pseudo", "Rectangle", "Triangle",
    # v137 and v156 place helpers and moods ("Place" is the French chip for a town square and the English for "Lieu")
    "Cyberpunk", "Docks", "Festive", "Jungle", "Place", "Renaissance", "Tunnel", "Village",
    # sides of the torso (2026-11-19)
    "Obliques",
    "Biceps",
    "Triceps",
}
# the header stamp (semver, "-pre" on a local build, and an ISO date) reads the same in both languages
NEUTRAL = re.compile(r"^(GPT Image 2\.6|Seedream 5\.0 Pro|Nano Banana 3|Seedance 2\.5|Auto|Photo|3D|2D|Animal|Français|English|Sources|\?|v\d+\.\d+\.\d+(-pre)? · \d{4}-\d{2}-\d{2}|[\d\s.,:/%×+\-–—()·]+)$")
TEXTS = """() => {
  const out = new Set(), skip = new Set(["PRE", "CODE", "TEXTAREA", "SCRIPT", "STYLE"]);
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode()); ) {
    let p = n.parentElement;
    while (p && !skip.has(p.tagName)) p = p.parentElement;
    if (!p && n.nodeValue.trim()) out.add(n.nodeValue.trim());
  }
  document.querySelectorAll("[placeholder],[aria-label],[title]").forEach((e) =>
    ["placeholder", "aria-label", "title"].forEach((a) => e.getAttribute(a) && out.add(e.getAttribute(a).trim())));
  return [...out];
}"""


def set_lang(page, label, code):
    page.get_by_role("radio", name=label, exact=True).click()
    page.wait_for_function(f"document.documentElement.lang === '{code}'")


def untranslated(page, where, found):
    """Record visible strings left identical after switching the interface to French."""
    en = set(page.evaluate(TEXTS))
    set_lang(page, "Français", "fr")
    fr = set(page.evaluate(TEXTS))
    set_lang(page, "English", "en")
    for text in en & fr:
        if re.search(r"[A-Za-zÀ-ÿ]{3,}", text) and text not in SAME_IN_BOTH and not NEUTRAL.match(text):
            found.setdefault(text, where)


def clipboard_page(browser, errors):
    """Open a fresh page whose clipboard writes wait until the test finishes them, in the order it chooses."""
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    page.route(re.compile(r"^https://fonts\.(googleapis|gstatic)\.com/"), lambda route: route.fulfill(body=""))
    page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    page.on("console", lambda m: m.type == "error" and errors.append(f"console: {m.text}"))
    page.goto(page_path.resolve().as_uri())
    page.evaluate(HOLD_CLIPBOARD)
    return page


# card titles: the h3 headings outside the named sections of the Body tab (v144)
CARD_H3 = "h3:not([id^='sd-sec-'] h3)"


HOLD_CLIPBOARD = "() => { window.writes = []; navigator.clipboard.writeText = () => new Promise((done) => window.writes.push(done)); }"
SAVED = "JSON.parse(localStorage.getItem('fiche-perso-seedance-v1') || '{}')"


def open_folds(page):
    page.evaluate("document.querySelectorAll('details').forEach((d) => (d.open = true))")


def prompts(page):
    """Open every fold and every prompt, then return the text of each prompt box."""
    open_folds(page)
    for _ in range(8):
        show = page.get_by_text("Show the prompt", exact=True)
        if not show.count():
            break
        show.first.click()
    return page.locator("pre").all_text_contents()


def set_slider(page, name, value):
    slider = page.get_by_role("slider", name=name, exact=True)
    slider.press("Home")
    for _ in range(value):
        slider.press("ArrowRight")


with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    # Serve fonts empty so the test does not depend on Google Fonts being reachable.
    page.route(re.compile(r"^https://fonts\.(googleapis|gstatic)\.com/"), lambda route: route.fulfill(body=""))
    errors = []
    page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    page.on("console", lambda m: m.type == "error" and errors.append(f"console: {m.text}"))
    page.goto(page_path.resolve().as_uri())
    page.wait_for_timeout(1000)  # window for asynchronous page errors

    assert not errors, errors
    assert page.evaluate("document.documentElement.lang") == "en", "page must open in English"
    assert page.title() == "Seedance Reference Sheets", page.title()
    # The header shows the version and the date (owner, 2026-11-19): CI's release version (version.py) when it runs this test with it,
    # and a local build's own, with the last commit's date.
    stamp = page.locator("header [data-sd-version]")
    expect(stamp).to_be_visible()
    expect(stamp).to_have_text(re.compile(r"^v\d+\.\d+\.\d+(-pre)? · \d{4}-\d{2}-\d{2}$"))
    # with SD_VERSION (CI), its exact release number; without it, the page under test may be a local build ("-pre") or a release page
    # given as argument (PR #76 review): the format above only
    if os.environ.get("SD_VERSION"):
        expect(stamp).to_have_text(re.compile("^v" + re.escape(os.environ["SD_VERSION"]) + " · "))

    page.get_by_text("Details and prompt", exact=True).first.click()
    prompt = page.locator("pre").first.inner_text()
    assert len(prompt) > 200 and "16:9" in prompt, f"no prompt shown: {prompt[:120]!r}"

    # Dress applies to a headless body. Deselecting it clears its text; Free retouch then disables the card.
    page.get_by_role("switch", name="Headless body sheet", exact=True).click()
    open_folds(page)
    page.get_by_role("button", name="Free retouch", exact=True).click()
    preset = page.get_by_role("button", name="Dress for assembly", exact=True)
    change = page.locator("#sd-iter")
    hint = page.get_by_text("Pick or write a retouch below.", exact=True)

    def open_retouches():
        if not page.locator("#sd-iter").is_visible():
            page.get_by_text("Choose the retouch", exact=True).click()

    open_retouches()
    expect(hint).to_be_visible()
    # The help above the change says what its text is for: the user's own retouch, or a preset's text, already in the prompt.
    expect(page.get_by_text(re.compile(r"^Write what to change on your sheet \(image 1\), in English or French\. "))).to_be_visible()
    expect(change).to_have_attribute("placeholder", "e.g. sharper biceps and triceps")
    preset.click()
    expect(change).not_to_have_value("")
    expect(hint).to_be_hidden()
    open_retouches()
    expect(preset).to_have_attribute("aria-pressed", "true")
    expect(page.get_by_text(re.compile(r"^Same body, in a fitted cobalt-blue sleeveless cropped top and leggings, to combine the head and the body next\. The Outfit tab is not used\. The text below is ready and already in the prompt: "))).to_be_visible()
    assert change.input_value().rstrip(". ") in page.locator('pre[data-out="iter"]').text_content()
    preset.click()
    expect(change).to_have_value("")
    expect(page.get_by_role("button", name="Combine head and body", exact=True)).to_have_attribute("aria-pressed", "true")
    page.get_by_role("button", name="Free retouch", exact=True).click()
    expect(hint).to_be_visible()
    open_retouches()
    expect(preset).to_have_attribute("aria-pressed", "false")

    # The retouch prompt no longer asks to keep a part the change touches, in English or French.
    retouch = page.locator('pre[data-out="iter"]')
    for text, kept, dropped in [
        ("sharper biceps and triceps", "the hips and legs", "the muscles"),
        ("élargir les hanches", "the muscles", "the hips and legs"),
        ("make her heavier", "the hips and legs", "the body's size, weight and proportions"),
        ("épaules plus larges", "the hips and legs", "the muscles"),
        ("musculature plus marquée", "the skin", "the muscles"),
        ("abdos plus marqués", "the skin", "the muscles"),
        ("effacer les marques", "the muscles", "the skin"),
        ("a bigger belly", "the hips and legs", "the muscles"),
        ("a flatter tummy", "the skin", "the muscles"),
        ("bigger breasts", "the glutes", "the body's size, weight and proportions"),
        ("make her curvier", "the muscles", "the body's size, weight and proportions"),
        ("a broader torso", "the glutes", "the bust's size, shape and hang"),
        # clothing words that share a stem with a body word must keep the body
        ("put her in skinny jeans", "the body's size, weight and proportions", "the outfit"),
        ("a bulky winter jacket", "the body's size, weight and proportions", "the outfit"),
        ("a curved neckline on the top", "the body's size, weight and proportions", "the outfit"),
        ("the skinniest jeans", "the body's size, weight and proportions", "the outfit"),
    ]:
        change.fill(text)
        expect(retouch).to_contain_text(kept)
        # the list of what is kept; anywhere in the prompt too, except for a clothing change, whose fit paragraph (v124) may
        # name the outfit
        keep_line = next(x for x in retouch.text_content().splitlines() if x.startswith("Keep everything this change does not touch"))
        assert kept in keep_line and dropped not in keep_line, (text, keep_line)
        if dropped != "the outfit":
            expect(retouch).not_to_contain_text(dropped)
    change.fill("")
    page.get_by_role("switch", name="Headless body sheet", exact=True).click()

    found = {}
    for model in ["GPT Image 2.6", "Seedream 5.0 Pro"]:
        page.get_by_role("radio", name=model, exact=True).click()
        for subject in ["Person", "Animal", "Object", "Place"]:  # "Place" since v137
            page.get_by_role("radio", name=subject, exact=True).first.click()  # the type row, above the "Object" category chip
            tabs = page.get_by_role("tab")
            for i in range(tabs.count()):
                tabs.nth(i).click()
                expect(tabs.nth(i)).to_have_attribute("aria-selected", "true")
                untranslated(page, f"{model} / {subject} / {tabs.nth(i).inner_text()}", found)
            if subject == "Person":
                tabs.first.click()
                # the presentation chip of the tab (the header also shows the sex, as a radio button)
                page.locator("label").filter(has_text=re.compile(r"^Man$")).click()
                untranslated(page, f"{model} / Person / Man", found)
                page.locator("label").filter(has_text=re.compile(r"^Woman$")).click()
            if model == "GPT Image 2.6" and subject in ("Person", "Animal"):
                tabs.first.click()
                several = page.get_by_text(re.compile(r"^Several (characters|animals) in the same GPT conversation"))
                several.click()
                untranslated(page, f"{model} / {subject} / several, no name", found)
                name = page.get_by_label("Animal's name" if subject == "Animal" else "Character name")
                name.fill("Q7")  # one letter: never reported as untranslated
                untranslated(page, f"{model} / {subject} / several, named", found)
                name.fill("")
                several.click()
            page.get_by_role("button", name=re.compile(r"^New (character|animal|object|place)$")).click()
            untranslated(page, f"{model} / {subject} / reset confirmation", found)
    assert not found, "untranslated: " + "; ".join(f"{t!r} ({w})" for t, w in sorted(found.items()))
    assert not errors, errors

    # Engines (owner, 2026-12-09): why Seedream 5.0 Pro stays the reference, under the model switch; Nano Banana 3 is a third choice with
    # Seedream's prompts word for word, a notice on body blocks, kept across a reload and a new character.
    eng = browser.new_page(viewport={"width": 1440, "height": 1000})
    eng.route(re.compile(r"^https://fonts\.(googleapis|gstatic)\.com/"), lambda route: route.fulfill(body=""))
    eng.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    eng.on("console", lambda m: m.type == "error" and errors.append(f"console: {m.text}"))
    eng.goto(page_path.resolve().as_uri())
    why = eng.locator("#sd-engine-why")
    expect(why).to_have_text(re.compile(r"^Why Seedream 5\.0 Pro: .*Seedream 5\.5.*It stays our reference\. Nano Banana 3 comes close, without matching it\.$"))
    outs = 'pre[data-out]'
    eng.get_by_role("radio", name="Seedream 5.0 Pro", exact=True).click()
    expect(eng.locator("#sd-nano-note")).to_have_count(0)
    sd_prompts = eng.locator(outs).all_text_contents()
    assert len([x for x in sd_prompts if x]) >= 2, sd_prompts
    eng.get_by_role("radio", name="Nano Banana 3", exact=True).click()
    expect(eng.locator("#sd-nano-note")).to_have_text(re.compile(r"^Nano Banana 3 uses Seedream 5\.0 Pro's prompts for now.*It may block body sheets more often: if so, switch to Seedream 5\.0 Pro\. It also pulls extreme bodies toward the average .*for those bodies, use Seedream 5\.0 Pro\. On very large glutes, it adds cellulite even when none is asked: for those bodies too, use Seedream 5\.0 Pro\.$"))
    expect(eng.get_by_text(re.compile(r"to generate in Nano Banana 3\. "))).to_be_visible()
    assert eng.locator(outs).all_text_contents() == sd_prompts
    saved = eng.evaluate(SAVED)
    assert saved["model"] == "seedream" and saved["sdNano"] == 1 and saved["modelPick"] == 1, saved
    eng.reload()
    expect(eng.get_by_role("radio", name="Nano Banana 3", exact=True)).to_be_checked()
    eng.get_by_role("button", name="New character", exact=True).click()
    eng.get_by_role("button", name="Confirm: delete this character", exact=True).click()
    expect(eng.get_by_role("status")).to_have_text("New character: settings reset and a new face.")
    expect(eng.get_by_role("radio", name="Nano Banana 3", exact=True)).to_be_checked()
    set_lang(eng, "Français", "fr")
    expect(eng.locator("#sd-engine-why")).to_have_text(re.compile(r"^Pourquoi Seedream 5\.0 Pro : .*Il reste notre référence\."))
    expect(eng.locator("#sd-nano-note")).to_have_text(re.compile(r"^Nano Banana 3 reprend pour l'instant les prompts de Seedream 5\.0 Pro.*Sur des fessiers très volumineux, il ajoute de la cellulite même quand elle n'est pas demandée\s:\spour ces corps aussi, utilise Seedream 5\.0 Pro\.$"))
    set_lang(eng, "English", "en")
    eng.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
    expect(eng.locator("#sd-nano-note")).to_have_count(0)
    assert eng.evaluate(SAVED)["sdNano"] == 0
    eng.close()
    # Nano Banana 3 drew cellulite on a slim body that asks none (owner, 2026-12-09): there, and only there, the gravity sentence says
    # the skin over the soft parts is smooth and even; Seedream 5.0 Pro, or a sheet that asks cellulite, keeps it as it was.
    for nano, cell, smooth in ((1, "none", True), (0, "none", False), (1, "light", False)):
        sk = browser.new_page(viewport={"width": 1440, "height": 1000})
        sk.route(re.compile(r"^https://fonts\.(googleapis|gstatic)\.com/"), lambda route: route.fulfill(body=""))
        sk.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        sk.add_init_script(f"localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: 'seedream', modelPick: 1, sdNano: {nano}, mode: 'person', fatLower: 1, cellulite: '{cell}'}}))")
        sk.goto(page_path.resolve().as_uri())
        body = sk.locator('pre[data-out="body"]')
        expect(body).to_contain_text("The hips and thighs stay soft, shaped by gravity" + (", the skin over them smooth and even." if smooth else "."))
        sk.close()
    # Card 3 written for Seedream (« Assembler », the default destination) names Seedream even with Nano Banana 3 picked at the top.
    sk = browser.new_page(viewport={"width": 1440, "height": 1000})
    sk.route(re.compile(r"^https://fonts\.(googleapis|gstatic)\.com/"), lambda route: route.fulfill(body=""))
    sk.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    sk.add_init_script("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({model: 'seedream', modelPick: 1, sdNano: 1, mode: 'person', headless: true}))")
    sk.goto(page_path.resolve().as_uri())
    expect(sk.get_by_role("button", name="Copy for Seedream 5.0 Pro")).to_have_count(1)
    expect(sk.get_by_role("button", name="Copy for Nano Banana 3").first).to_be_visible()
    sk.evaluate(HOLD_CLIPBOARD)
    sk.get_by_role("button", name="Copy for Seedream 5.0 Pro").click()
    sk.wait_for_function("window.writes.length === 1")
    sk.evaluate("() => window.writes[0]()")
    expect(sk.get_by_text(re.compile(r"^Copied\. In Seedream"))).to_be_visible()
    expect(sk.get_by_text(re.compile(r"^Copied\. In Nano Banana 3"))).to_have_count(0)
    sk.close()
    # A body-reference sheet with cellulite set keeps no smooth-skin clause on Nano Banana 3 (review of PR #101).
    sk = browser.new_page(viewport={"width": 1440, "height": 1000})
    sk.route(re.compile(r"^https://fonts\.(googleapis|gstatic)\.com/"), lambda route: route.fulfill(body=""))
    sk.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    sk.add_init_script("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({model: 'seedream', modelPick: 1, sdNano: 1, mode: 'person', fatLower: 1, cellulite: 'light', bodyRef: true}))")
    sk.goto(page_path.resolve().as_uri())
    outs_text = " ".join(sk.locator("pre[data-out]").all_text_contents())
    assert "shaped by gravity, the skin over" not in outs_text, outs_text[:400]
    sk.close()
    assert not errors, errors

    # Under 21, the retouch prompt calls a neutral subject an adult, as it does a woman or a man.
    young = browser.new_page(viewport={"width": 1440, "height": 1000})
    young.route(re.compile(r"^https://fonts\.(googleapis|gstatic)\.com/"), lambda route: route.fulfill(body=""))
    young.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    young.on("console", lambda m: m.type == "error" and errors.append(f"console: {m.text}"))
    young.add_init_script("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({age: 18, pres: 'x'}))")
    young.goto(page_path.resolve().as_uri())
    young.locator("#sd-iter").fill("sharper biceps and triceps")
    expect(young.locator('pre[data-out="iter"]')).to_contain_text("sheet of this adult person")
    young.close()
    assert not errors, errors

    head_ok = re.compile(r"^Copied\. In Seedream, add the head sheet")

    # Two overlapping head copies: the one that finishes last must not store an older head signature.
    race = clipboard_page(browser, errors)
    copy = race.get_by_role("button", name="Copy for Seedream 5.0 Pro")
    head, body = copy.nth(0).element_handle(), copy.nth(1).element_handle()  # labels change to "Copied"
    head.click()
    race.locator("label").filter(has_text=re.compile(r"^Man$")).click()
    head.click()
    race.wait_for_function("window.writes.length === 2")
    race.evaluate("() => window.writes[1]()")  # the newer copy finishes first
    race.evaluate("() => window.writes[0]()")
    body.click()
    race.wait_for_function("window.writes.length === 3")
    race.evaluate("() => window.writes[2]()")
    expect(race.get_by_text(head_ok)).to_be_visible()
    # With Nano Banana 3 selected, the same copy message names it as the place to attach the images.
    nb = clipboard_page(browser, errors)
    nb.get_by_role("radio", name="Nano Banana 3", exact=True).click()
    copy = nb.get_by_role("button", name="Copy for Nano Banana 3")
    head, body = copy.nth(0).element_handle(), copy.nth(1).element_handle()
    head.click()
    nb.wait_for_function("window.writes.length === 1")
    nb.evaluate("() => window.writes[0]()")
    body.click()
    nb.wait_for_function("window.writes.length === 2")
    nb.evaluate("() => window.writes[1]()")
    expect(nb.get_by_text(re.compile(r"^Copied\. In Nano Banana 3, add the head sheet"))).to_be_visible()
    nb.close()

    # A GPT head copy started meanwhile must not cancel a pending Seedream one: each model has its own head sheet.
    cross = clipboard_page(browser, errors)
    seedream = cross.get_by_role("button", name="Copy for Seedream 5.0 Pro")
    seedream.first.click()
    cross.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
    cross.get_by_role("button", name="Copy for GPT Image 2.6").first.click()
    cross.wait_for_function("window.writes.length === 2")
    cross.evaluate("() => window.writes[0]()")
    cross.evaluate("() => window.writes[1]()")
    cross.get_by_role("radio", name="Seedream 5.0 Pro", exact=True).click()
    expect(seedream).to_have_count(4)  # the "Copied" labels are back (head, body, retouch, final photo pass)
    seedream.nth(1).click()
    cross.wait_for_function("window.writes.length === 3")
    cross.evaluate("() => window.writes[2]()")
    expect(cross.get_by_text(head_ok)).to_be_visible()

    # For a headless body, "Combine head and body" is the default while the change is empty: a click fills it in.
    headless = clipboard_page(browser, errors)
    headless.get_by_role("tab", name=re.compile(r"^Body")).click()
    headless.get_by_text(re.compile(r"^Headless body sheet")).first.click()
    join = headless.get_by_role("button", name="Combine head and body", exact=True)
    if not headless.locator("#sd-iter").is_visible():  # the default preset starts folded
        headless.get_by_text("Choose the retouch", exact=True).click()
    expect(join).to_have_attribute("aria-pressed", "true")
    # its prompt is built while the change is empty, and the help says so
    expect(headless.get_by_text("The body is kept and the head is added. Switching the model (Seedream, Nano Banana 3 or GPT Image) puts that model's text back. The prompt is already complete: the box can stay empty.", exact=True)).to_be_visible()
    join.click()
    expect(headless.locator("#sd-iter")).not_to_have_value("")
    expect(headless.get_by_text(re.compile(r"^The body is kept and the head is added\. Switching the model \(Seedream, Nano Banana 3 or GPT Image\) puts that model's text back\. The text below is ready "))).to_be_visible()
    # in French too; "Free retouch" asks for the user's own text, with a French example
    set_lang(headless, "Français", "fr")
    expect(headless.get_by_text(re.compile(r"^Le corps est gardé, la tête est ajoutée\. Changer de modèle \(Seedream, Nano Banana 3 ou GPT Image\) remet le texte de ce modèle\. Le texte ci-dessous est prêt "))).to_be_visible()
    headless.get_by_role("button", name="Retouche libre", exact=True).click()
    expect(headless.get_by_text(re.compile(r"^Écris ce qu'il faut changer sur ta planche \(image 1\), en français ou en anglais\. "))).to_be_visible()
    expect(headless.locator("#sd-iter")).to_have_attribute("placeholder", "ex. biceps et triceps plus dessinés")

    # A head copy for another subject must not cancel a pending one: each subject keeps its own head sheet.
    subject = clipboard_page(browser, errors)
    subject.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
    gpt = subject.get_by_role("button", name="Copy for GPT Image 2.6")
    gpt.first.click()
    subject.get_by_role("radio", name="Animal", exact=True).click()
    gpt.first.click()  # the animal sheet: the copy an animal's prompts build on
    subject.get_by_role("radio", name="Person", exact=True).click()
    subject.wait_for_function("window.writes.length === 2")
    subject.evaluate("() => window.writes[0]()")  # the Person copy finishes once back on Person
    subject.evaluate("() => window.writes[1]()")
    subject.locator("label").filter(has_text=re.compile(r"^Man$")).click()  # after a head change, the prompts build on the copied head sheet
    expect(subject.get_by_text(re.compile(r"^Variant: the prompts reuse"))).to_be_visible()
    assert not errors, errors

    # The beauty level of the last copied GPT head survives a reload: changing it afterwards makes a new face.
    looks = clipboard_page(browser, errors)
    looks.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
    looks.get_by_role("button", name="Copy for GPT Image 2.6").first.click()
    looks.wait_for_function("window.writes.length === 1")
    looks.evaluate("() => window.writes[0]()")
    looks.wait_for_function("JSON.parse(localStorage.getItem('fiche-perso-seedance-v1') || '{}').headSig")
    looks.reload()
    expect(looks.get_by_role("radio", name="GPT Image 2.6", exact=True)).to_be_checked()
    variant = looks.get_by_text(re.compile(r"^Variant: the prompts reuse"))
    looks.locator("label").filter(has_text=re.compile(r"^Man$")).click()
    expect(variant).to_be_visible()  # a head change alone still builds on the copied head sheet
    looks.get_by_role("tab", name="Face").click()
    looks.get_by_role("slider", name="Beauty").press("ArrowRight")
    expect(variant).to_be_hidden()
    assert not errors, errors

    # Its corpulence survives a switch to another subject and back: changing it afterwards makes a new face.
    fat = clipboard_page(browser, errors)
    fat.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
    fat.get_by_role("button", name="Copy for GPT Image 2.6").first.click()
    fat.wait_for_function("window.writes.length === 1")
    fat.evaluate("() => window.writes[0]()")
    fat.wait_for_function("JSON.parse(localStorage.getItem('fiche-perso-seedance-v1') || '{}').headSig")
    fat.get_by_role("radio", name="Animal", exact=True).click()
    fat.get_by_role("radio", name="Person", exact=True).click()
    variant = fat.get_by_text(re.compile(r"^Variant: the prompts reuse"))
    fat.locator("label").filter(has_text=re.compile(r"^Man$")).click()
    expect(variant).to_be_visible()
    fat.get_by_role("tab", name=re.compile(r"^Body")).click()
    fat.get_by_role("slider", name="Build", exact=True).press("ArrowRight")
    expect(variant).to_be_hidden()
    assert not errors, errors

    # A head copy saved before its beauty level and corpulence were recorded takes the current ones on load,
    # whether it belongs to the current subject or is kept for another one.
    for away in (False, True):
        old = clipboard_page(browser, errors)
        old.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
        old.get_by_role("button", name="Copy for GPT Image 2.6").first.click()
        old.wait_for_function("window.writes.length === 1")
        old.evaluate("() => window.writes[0]()")
        old.wait_for_function("JSON.parse(localStorage.getItem('fiche-perso-seedance-v1') || '{}').headSig")
        if away:
            old.get_by_role("radio", name="Animal", exact=True).click()
            old.wait_for_function("(JSON.parse(localStorage.getItem('fiche-perso-seedance-v1')).modeCfg || {}).person")
        old.evaluate("""() => { const s = JSON.parse(localStorage.getItem('fiche-perso-seedance-v1'));
          [s, (s.modeCfg || {}).person].forEach((o) => o && (delete o.headLooks, delete o.headFat));
          localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify(s)); }""")
        old.reload()
        if away:
            old.get_by_role("radio", name="Person", exact=True).click()
        variant = old.get_by_text(re.compile(r"^Variant: the prompts reuse"))
        old.locator("label").filter(has_text=re.compile(r"^Man$")).click()
        expect(variant).to_be_visible()
        old.get_by_role("tab", name="Face").click()
        old.get_by_role("slider", name="Beauty").press("ArrowRight")
        expect(variant).to_be_hidden()
        old.close()
    assert not errors, errors

    # A head copied before the port (v115 to v158) is still the same face: the long-hair back view of v118 and the
    # contradictory random pairs v131 resolves ("a high, broad forehead" with "a low hairline") change no setting.
    # A change of "Fat: face" (v156), the face's own fat, makes a new GPT face, as the build does.
    old = clipboard_page(browser, errors)
    old.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({model: 'gpt', modelPick: 1, mode: 'person',"
                 " pres: 'f', age: 30, faceSeed: 7, hairLen: 'long'}))")
    old.reload()
    old.evaluate(HOLD_CLIPBOARD)
    old.get_by_role("button", name="Copy for GPT Image 2.6").first.click()
    old.wait_for_function("window.writes.length === 1")
    old.evaluate("() => window.writes[0]()")
    old.wait_for_function(f"{SAVED}.headSig")
    sig = old.evaluate(f"{SAVED}.headSig")
    assert "showing how the hair falls at the back, its length and parting, worn down with no tie or clip" in sig, sig
    assert "runs on past its bottom edge" not in sig and "a high, broad forehead" in sig and "a rounded hairline" in sig, sig
    old.evaluate(f"""() => {{ const s = {SAVED}; s.headSig = s.headSig.replace('a rounded hairline', 'a low hairline');
      localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify(s)); }}""")
    old.reload()
    open_folds(old)
    expect(old.get_by_text(re.compile(r"^The face has changed"))).to_be_hidden()
    variant = old.get_by_text(re.compile(r"^Variant: the prompts reuse"))
    old.locator("label").filter(has_text=re.compile(r"^Man$")).click()
    expect(variant).to_be_visible()
    old.get_by_role("tab", name="Face").click()
    old.get_by_role("slider", name="Fat: face", exact=True).press("ArrowRight")
    expect(variant).to_be_hidden()
    old.close()
    assert not errors, errors

    # A person's beauty level does not make a new animal of an animal's copied GPT sheet.
    pet = clipboard_page(browser, errors)
    pet.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
    pet.get_by_role("radio", name="Animal", exact=True).click()
    pet.get_by_role("button", name="Copy for GPT Image 2.6").first.click()  # the animal sheet
    pet.wait_for_function("window.writes.length === 1")
    pet.evaluate("() => window.writes[0]()")
    pet.wait_for_function(f"{SAVED}.headSig")
    pet.get_by_role("tab", name="Coat").click()
    pet.get_by_text("Long coat", exact=True).click()  # the same animal, changed after its head copy
    before = prompts(pet)
    pet.get_by_role("radio", name="Person", exact=True).click()
    pet.get_by_role("tab", name="Face").click()
    pet.get_by_role("slider", name="Beauty").press("ArrowRight")
    pet.get_by_role("radio", name="Animal", exact=True).click()
    assert prompts(pet) == before
    assert not errors, errors

    # Copying only the head close-ups tracks nothing: the animal sheet never builds on them.
    close = clipboard_page(browser, errors)
    close.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
    close.get_by_role("radio", name="Animal", exact=True).click()
    close.get_by_role("button", name="Copy for GPT Image 2.6").nth(1).click()  # the head close-ups
    close.wait_for_function("window.writes.length === 1")
    close.evaluate("() => window.writes[0]()")
    expect(close.get_by_role("button", name="Copy for GPT Image 2.6")).to_have_count(1)  # "Copied": the copy is done
    close.get_by_role("tab", name="Coat").click()
    close.get_by_text("Long coat", exact=True).click()
    assert "most recent" not in prompts(close)[0]
    close.close()
    assert not errors, errors

    # Objects and places: one image per view, views 2 and up made from view 1, nothing left of the six-view sheet.
    # Objects, not places, open with a triptych card: their three views side by side in one 16:9 image; without a source
    # photo it says it is the triptych or the views, since each makes up its own object.
    leftover = re.compile(r"\bsix\b|six-view|panels?\b|3 by 2|top row|bottom row|aerial view|high-angle view from a top corner")
    obj = clipboard_page(browser, errors)
    obj.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
    # places are their own type since v137 ("Place": a house, an interior or an outdoor location), with their own tab
    for cat in ("Vehicle", "Weapon (film prop)", "Clothing", "Accessory", "Object", "House", "Interior", "Outdoor"):
        kind = "Place" if cat in ("House", "Interior", "Outdoor") else "Object"
        obj.get_by_role("radio", name=kind, exact=True).first.click()  # the type row, above the "Object" category chip
        obj.get_by_role("tab", name=kind, exact=True).click()
        obj.get_by_role("tabpanel").get_by_text(cat, exact=True).click()
        for light in ("Day", "Night", "Day and night") if kind == "Place" else ("",):
            if light:
                obj.get_by_role("tab", name="Light and mood", exact=True).click()
                obj.get_by_role("tabpanel").get_by_text(light, exact=True).click()
            texts = prompts(obj)
            cards = [h for h in obj.locator(CARD_H3).all_inner_texts() if h != "Rules for your sheets"]
            if light:
                assert not [c for c in cards if c.startswith("Triptych")], (cat, light, cards)
            else:
                assert cards[0] == "Triptych: the 3 views in one image", (cat, cards)
                tri, texts, cards = texts[0], texts[1:], cards[1:]
                assert "three-view studio turnaround" in tri and "three equal panels side by side" in tri, (cat, tri[:400])
                assert tri.count(" panel: ") == 3 and not re.search(r"\bsix\b|3 by 2|top row|bottom row", tri), (cat, tri)
                assert "The triptych or the separate views, not both" in obj.locator("body").inner_text(), cat
                if cat == "Clothing":
                    assert "invisible mannequin (ghost mannequin) in the left and middle panels" in tri and "laid flat" in tri, tri
            same = [bool(re.search(r"The same (single object|place)", t)) for t in texts]
            assert len(texts) == len(cards) >= 2 and not same[0] and all(same[1:]), (cat, light, cards, same)
            assert not [t for t in texts if leftover.search(t)], (cat, light)
            if cat == "Clothing":  # views 1 and 2 on the invisible mannequin, view 3 laid flat without it
                assert all("invisible mannequin" in t for t in texts[:2]), cat
                assert "laid flat" in texts[2] and "invisible mannequin" not in texts[2], texts[2]
    # With a source photo, "Day and night" still adds the night card; like views 2 and 3, it asks for the photo too.
    # "Sheet layout only" keeps the photo's own light and hides the light controls: no night card there.
    for place in ("house", "interior"):
        for only in (False, True):
            lit = clipboard_page(browser, errors)
            lit.evaluate(f"""localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: 'gpt', modelPick: 1,
                mode: 'object', objCat: '{place}', objTime: 'both', photo: true, photoOnly: {str(only).lower()}}}))""")
            lit.reload()
            texts = prompts(lit)
            cards = [h for h in lit.locator(CARD_H3).all_inner_texts() if h != "Rules for your sheets"]
            if only:
                assert len(texts) == len(cards) == 3, (place, cards)
            else:
                assert len(texts) == len(cards) == 4 and cards[3].startswith("At night"), (place, cards)
                assert "\nNight: " in texts[3] and "Daytime" not in texts[3], place
                assert "Your photo, then the day view to redo at night" in lit.locator("body").inner_text(), place
            lit.close()
    # With a source photo, views 2 and up (and the night card) are made from an earlier image of the same subject:
    # the photo's "never ... from earlier images" lets that image through instead of forbidding it, and both the
    # "Attach" row and the prompt say which attached image is which: the photo first, then the earlier image.
    for cat, only in (("object", False), ("object", True), ("house", False), ("house", True)):
        src = clipboard_page(browser, errors)
        src.evaluate(f"""localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: 'gpt', modelPick: 1,
            mode: 'object', objCat: '{cat}', objTime: 'both', photo: true, photoOnly: {str(only).lower()}}}))""")
        src.reload()
        texts = prompts(src)
        if cat == "object":  # the triptych is made from the photo alone, like view 1, and both follow the photo
            assert re.search(r"never an object from earlier images", texts[0]) and "three equal panels" in texts[0], (only, texts[0][:300])
            assert "The triptych or the separate views" not in src.locator("body").inner_text(), only
            texts = texts[1:]
        assert re.search(r"never an? (object|place) from earlier images", texts[0]), (cat, only)
        for t in texts[1:]:
            assert not re.search(r"never an? (object|place) from earlier images", t), (cat, only, t[:300])
            assert re.search(r"and (view 1|the day view) \(attached after the photo(\(s\))?, or the image just above", t), (cat, only)
        assert "Your photo, then view 1: nothing if it is just above" in src.locator("body").inner_text(), (cat, only)
        src.close()
    # On an object or a place, "Sheet layout only" is named for what it keeps, and its help speaks of no face or outfit.
    for cat, name in (("object", "Keep the object in the photo as is"), ("house", "Keep the place in the photo as is")):
        keep = clipboard_page(browser, errors)
        keep.evaluate(f"""localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: 'gpt', modelPick: 1,
            mode: 'object', objCat: '{cat}', photo: true, photoOnly: true}}))""")
        keep.reload()
        expect(keep.get_by_text(name, exact=True)).to_be_visible()
        help_text = keep.get_by_text(re.compile("^" + name + r"\. The prompts take the")).inner_text()
        assert not re.search(r"face|hair|makeup|outfit|sheet", help_text), help_text
        assert "Sheet layout only" not in keep.locator("body").inner_text(), cat
        keep.close()
    # A garment kept as in the photo keeps the photo's presentation unless "On an invisible mannequin", shown only there
    # and explained by its "?", is ticked: then views 1 and 2 and the triptych's left and middle panels put it on the
    # mannequin, view 3 and the right panel lay it flat. "New object" unticks "On an invisible mannequin". Elsewhere the
    # saved choice shows nothing and changes nothing.
    for model in ("gpt", "seedream"):
        gm = clipboard_page(browser, errors)
        gm.evaluate(f"""localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: '{model}', modelPick: 1,
            mode: 'object', objCat: 'clothing', photo: true, photoOnly: true}}))""")
        gm.reload()
        box = gm.get_by_role("switch", name="On an invisible mannequin", exact=True)
        expect(box).to_have_attribute("aria-checked", "false")
        assert not [t for t in prompts(gm) if "invisible mannequin" in t], model
        tip = gm.locator("#sd-tip-mannequin")
        expect(tip).to_be_hidden()
        gm.locator(".sd-tip", has=tip).locator(".sd-tip-btn").hover()
        expect(tip).to_be_visible()
        expect(tip).to_contain_text("on an invisible mannequin")
        expect(tip).to_contain_text("View 3 stays laid flat")
        box.click()
        texts = prompts(gm)
        assert len(texts) == 4 and all("the presentation described below" in t for t in texts), model
        assert "invisible mannequin (ghost mannequin) in the left and middle panels" in texts[0], (model, texts[0])
        assert all("invisible mannequin" in t for t in texts[1:3]), model
        assert "laid flat on the seamless grey backdrop" in texts[3] and "invisible mannequin" not in texts[3], (model, texts[3])
        assert "On an invisible mannequin" in gm.get_by_text(re.compile(r"^Keep the object in the photo as is\. ")).inner_text(), model
        assert gm.evaluate(f"{SAVED}.objMannequin") is True, model
        set_lang(gm, "Français", "fr")
        expect(gm.get_by_role("switch", name="Sur mannequin invisible", exact=True)).to_have_attribute("aria-checked", "true")
        expect(gm.locator("#sd-tip-mannequin")).to_contain_text("sur un mannequin invisible")
        gm.get_by_role("button", name="Nouvel objet", exact=True).click()
        gm.get_by_role("button", name="Confirmer : effacer cet objet", exact=True).click()
        gm.wait_for_function(f"{SAVED}.objMannequin === false")
        gm.close()
    for state in ("objCat: 'object', photo: true, photoOnly: true", "objCat: 'clothing', photo: true, photoOnly: false"):
        off = clipboard_page(browser, errors)
        off.evaluate(f"""localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: 'gpt', modelPick: 1,
            mode: 'object', {state}, objMannequin: true}}))""")
        off.reload()
        expect(off.get_by_text("On an invisible mannequin", exact=True)).to_have_count(0)
        texts = prompts(off)
        assert not [t for t in texts if "presentation described below" in t or t.count("PRESENTATION:") > 1], state
        if "'object'" in state:
            assert not [t for t in texts if "mannequin" in t], state
        off.close()
    # GPT audit of v1.14.1 (F03): a vehicle's stated state wins over the closed doors of its presentation; without one they stay closed
    for model in ("gpt", "seedream"):
        for st, opened in (("left front door open", True), ("", False)):
            car = clipboard_page(browser, errors)
            car.evaluate(f"""localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: '{model}', modelPick: 1,
                mode: 'object', objCat: 'vehicle', objDesc: 'a red sports car', eState: '{st}'}}))""")
            car.reload()
            sheet = next(t for t in prompts(car) if "a red sports car" in t)
            assert ("left front door open" in sheet) == opened, (model, st)
            q = "all doors, hood and trunk closed, except an opening the current state above names as open; every other one stays closed"
            # PR #96 review (Sourcery): one closing clause only, qualified when a state is written
            assert sheet.count("all doors, hood and trunk closed") == 1 and (q in sheet) == opened, (model, st, sheet)
            car.close()

    # GPT audit of v1.14.1 (F04): lettering an original object's markings ask for is allowed, captions and watermarks still are not;
    # without lettering the object keeps "No text"
    for model in ("gpt", "seedream"):
        # PR #95 review (Sourcery): a negated mention is not a request
        for marks, lettering in (("HELLO printed in large black letters on the front", True), ("a small chip on the rim", False),
                                 ("a small chip on the rim, no text or lettering anywhere", False)):
            mug = clipboard_page(browser, errors)
            mug.evaluate(f"""localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: '{model}', modelPick: 1,
                mode: 'object', objCat: 'object', objDesc: 'a white ceramic mug', objMarks: '{marks}'}}))""")
            mug.reload()
            sheet = next(t for t in prompts(mug) if "a white ceramic mug" in t)
            assert ("watermarks or logos added to the image; the only lettering is the one described above" in sheet) == lettering, (model, marks, sheet[-300:])
            assert ("No text, labels, numbers, watermarks or logos anywhere in the image" in sheet) != lettering, (model, marks, sheet[-300:])
            mug.close()
    assert not errors, errors
    # GPT audit of v1.14.1 (F05): the animal sheet asks for the eyes only in the views that show them, never in every view (rear view)
    for model in ("gpt", "seedream"):
        an = clipboard_page(browser, errors)
        an.evaluate(f"localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: '{model}', modelPick: 1, mode: 'animal'}}))")
        an.reload()
        sheet = next(t for t in prompts(an) if "identity reference" in t and "rear view" in t)
        assert "and its eyes in the views that show them" in sheet and "with its eyes, ears and markings readable" not in sheet, model
        an.close()
    # An animal's head close-ups with a source photo are made from the photo alone: they do not ask for the animal sheet.
    for only in (False, True):
        ani = clipboard_page(browser, errors)
        ani.evaluate(f"""localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: 'gpt', modelPick: 1,
            mode: 'animal', photo: true, photoOnly: {str(only).lower()}}}))""")
        ani.reload()
        body = ani.locator("body").inner_text()
        card = body[body.index("Head close-ups (optional)"):]
        card = card[: card.index("Copy for GPT Image 2.6")]
        assert re.search(r"\nAttach\nYour photo\n", card) and "animal sheet" not in card, (only, card)
        ani.close()
    assert not errors, errors

    # Animals: the whole-animal sheet comes first and carries the identity; head close-ups are optional and made
    # from it; no head-tracking notice; each subject's mobile bar copies its own cards.
    ani = clipboard_page(browser, errors)
    ani.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
    ani.get_by_role("radio", name="Animal", exact=True).click()
    for step in ("default", "after a head copy and another animal"):
        if step != "default":
            ani.get_by_role("button", name="Copy for GPT Image 2.6").first.click()  # the animal sheet
            ani.wait_for_function("window.writes.length === 1")
            ani.evaluate("() => window.writes[0]()")
            ani.wait_for_function(f"{SAVED}.headSig")
            ani.get_by_role("tab", name="Coat").click()
            ani.get_by_text("Long coat", exact=True).click()  # a person would now get the "Variant" notice
            text = ani.locator("body").inner_text()
            assert "The face has changed" not in text and "Variant: the prompts reuse" not in text
            changed = prompts(ani)[0]  # the same animal, changed: its sheet builds on the copied animal sheet
            assert "the most recent animal sheet" in changed and "head sheet" not in changed
            ani.get_by_role("button", name="Random animal").click()
        body, head = prompts(ani)[:2]
        cards = ani.locator(CARD_H3).all_inner_texts()[:2]
        assert cards == ["Animal sheet", "Head close-ups (optional)"], (step, cards)
        assert "head sheet" not in body and "identity reference" in body and "SUBJECT:" in body, step
        assert "The same animal as on its four-view sheet" in head and "of your own choice" not in head, step
    assert "The animal sheet: nothing if it is just above" in " ".join(ani.locator("aside").all_inner_texts())
    bar = browser.new_page(viewport={"width": 390, "height": 844})
    bar.route(re.compile(r"^https://fonts\.(googleapis|gstatic)\.com/"), lambda route: route.fulfill(body=""))
    bar.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    bar.on("console", lambda m: m.type == "error" and errors.append(f"console: {m.text}"))
    bar.goto(page_path.resolve().as_uri())
    bar.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
    for mode, want in (("Person", ["Copy head", "Copy body"]), ("Animal", ["Copy the animal"]), ("Object", ["Copy view 1", "Copy view 2"])):
        bar.get_by_role("radio", name=mode, exact=True).click()
        expect(bar.locator("div.fixed button")).to_have_text(want)
    assert not errors, errors

    # Seedream: the head signature covers the build, so a build change after the head copy is reported.
    sig = clipboard_page(browser, errors)
    copy = sig.get_by_role("button", name="Copy for Seedream 5.0 Pro")
    head, body = copy.nth(0).element_handle(), copy.nth(1).element_handle()  # labels change to "Copied"
    sig.get_by_role("tab", name="Face").click()
    set_slider(sig, "Beauty", 2)
    sig.get_by_role("tab", name=re.compile(r"^Body")).click()
    set_slider(sig, "Build", 0)
    head.click()
    sig.wait_for_function("window.writes.length === 1")
    sig.evaluate("() => window.writes[0]()")
    sig.wait_for_function(f"{SAVED}.sdHeadSig")
    set_slider(sig, "Build", 4)
    body.click()
    sig.wait_for_function("window.writes.length === 2")
    sig.evaluate("() => window.writes[1]()")
    expect(sig.get_by_text(re.compile(r"^Copied\. The face has changed since the last copied head prompt"))).to_be_visible()
    assert not errors, errors

    # A head copy saved before the signature covered the build is not reported as changed, only as older; a real
    # change after loading still is.
    for model in ("GPT Image 2.6", "Seedream 5.0 Pro"):
        old = clipboard_page(browser, errors)
        old.get_by_role("radio", name=model, exact=True).click()
        copy = old.get_by_role("button", name=f"Copy for {model}")
        old.get_by_role("tab", name="Face").click()
        set_slider(old, "Beauty", 2)
        copy.first.click()
        old.wait_for_function("window.writes.length === 1")
        old.evaluate("() => window.writes[0]()")
        key = "headSig" if model.startswith("GPT") else "sdHeadSig"
        old.wait_for_function(f"{SAVED}.{key}.includes('#face-fat:')")
        old.evaluate(f"""() => {{ const s = {SAVED}; s.{key} = s.{key}.split('\\n#face-fat:')[0];
          localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify(s)); }}""")
        old.reload()
        old.evaluate(HOLD_CLIPBOARD)
        if model.startswith("GPT"):
            changed = old.get_by_text(re.compile(r"^The face has changed"))
            expect(old.get_by_text(re.compile(r"copied with an earlier version of the tool"))).to_be_visible()
            expect(changed).to_be_hidden()
            old.get_by_role("tab", name="Face").click()
            set_slider(old, "Beauty", 3)
            expect(changed).to_be_visible()
        else:
            copy.nth(1).click()
            old.wait_for_function("window.writes.length === 1")
            old.evaluate("() => window.writes[0]()")
            expect(old.get_by_text(re.compile(r"^Copied\. Your head sheet comes from an earlier version"))).to_be_visible()
        old.close()
    assert not errors, errors

    # GPT, start from a photo: the hidden Beauty slider no longer changes the head prompt.
    heads = []
    for level in (0, 4):
        photo = clipboard_page(browser, errors)
        photo.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
        photo.get_by_role("tab", name="Face").click()
        set_slider(photo, "Beauty", level)
        photo.get_by_text("Start from a photo", exact=True).click()
        layout = photo.get_by_text("Sheet layout only", exact=True)
        if layout.count():
            layout.first.click()
        heads.append(prompts(photo)[0])
        photo.close()
    assert heads[0] == heads[1]
    assert not errors, errors

    # Seedream can start from a photo; returning to the dedicated builder restores its retouch card.
    msg = clipboard_page(browser, errors)
    msg.get_by_role("radio", name="Seedream 5.0 Pro", exact=True).click()
    msg.get_by_text("Start from a photo", exact=True).click()
    assert msg.locator(CARD_H3).all_inner_texts() == ["Head sheet", "Body sheet"]
    assert len(prompts(msg)) == 2
    for button in msg.get_by_role("button", name="Copy for Seedream 5.0 Pro", exact=True).all():
        expect(button).to_be_enabled()
    msg.get_by_text("Start from a photo", exact=True).click()
    cards = [h for h in msg.locator(CARD_H3).all_inner_texts() if h != "Rules for your sheets"]
    assert cards[2].startswith("Retouch"), cards
    msg.close()
    assert not errors, errors

    # Seedream retouch: the operation is explicit. A join rewritten without image 2 is flagged and "Free retouch"
    # leaves it; a precision added to "Add the heads" keeps its two images.
    op = clipboard_page(browser, errors)
    op.get_by_role("switch", name="Headless body sheet", exact=True).click()
    open_folds(op)
    op.get_by_role("button", name="Combine head and body", exact=True).click()
    open_folds(op)
    change = op.locator("#sd-iter")
    change.fill("make the backdrop darker")
    expect(op.get_by_text(re.compile(r"^Your text no longer mentions image 2"))).to_be_visible()
    op.get_by_role("button", name="Free retouch", exact=True).click()
    retouch = [t for t in prompts(op) if "make the backdrop darker" in t]
    assert retouch and retouch[0].startswith("Edit image 1"), retouch
    assert "1. the sheet to retouch" in op.locator("body").inner_text()
    op.get_by_role("button", name="Add the heads", exact=True).click()
    open_folds(op)
    change.fill(change.input_value().replace("copied from the head reference sheet", "copied from the approved head reference sheet") + ", the hair a little longer")
    prompts(op)
    text = op.locator("body").inner_text()
    assert "2. the head sheet" in text and "no longer mentions image 2" not in text
    assert not errors, errors

    # "Ordinaire" face: very angular features are not denied, nor a marked jaw on a heavy build.
    for model in ("GPT Image 2.6", "Seedream 5.0 Pro"):
        face = clipboard_page(browser, errors)
        face.get_by_role("radio", name=model, exact=True).click()
        face.get_by_role("tab", name="Face").click()
        set_slider(face, "Beauty", 2)
        set_slider(face, "Angularity", 4)
        head = prompts(face)[0]
        assert not ("sculpted" in head and re.search(r"nothing chiselled|no sculpted cheekbones", head)), model
        face.close()
        jaw = clipboard_page(browser, errors)
        jaw.get_by_role("radio", name=model, exact=True).click()
        jaw.get_by_role("tab", name=re.compile(r"^Body")).click()
        set_slider(jaw, "Build", 4)
        jaw.get_by_role("tab", name="Face").click()
        set_slider(jaw, "Beauty", 2)
        jaw.get_by_text("Marked", exact=True).first.click()
        head = prompts(jaw)[0]
        assert "strong, defined jawline" in head and not re.search(r"no sculpted cheekbones or jawline|nothing chiselled", head), model
        jaw.close()
        # Beauty 3 with both opening traits dropped (angular face on a slim build, delicate features, nose on Auto):
        # no empty item before "rather small eyes".
        bare = clipboard_page(browser, errors)
        bare.evaluate("""localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({mode: 'person', style: 'photo',
            photo: false, looks: 3, fat: 0, faceAngle: 4, featFine: 4, noseW: 'auto', noseP: 'auto', eyeSize: 'auto'}))""")
        bare.reload()
        bare.get_by_role("radio", name=model, exact=True).click()
        plain = [t for t in prompts(bare) if re.search(r"(?i)plain, everyday face", t)]
        assert plain and not any(re.search(r":\s*,", t) for t in plain), (model, [t[:200] for t in plain])
        bare.close()
    assert not errors, errors

    # Sides of the torso (owner, 2026-11-19): "Side lines of the abs", "Obliques", "Lower-belly V" and "Serratus" add one line after
    # the abdomen on both engines; on Auto the body prompt is unchanged; the side grooves GPT's own "4 carreaux" text names are said
    # once; the body light is unchanged; hidden and ignored with a soft belly, belly fat from "Visible" or the "Strong" build; with
    # every zone at "Non" and abs on Auto, no "No visible muscle definition." next to them.
    SIDE_NAMES = ("Side lines of the abs", "Obliques", "Lower-belly V", "Serratus (sides of the ribs)")
    SIDES_SET = "absSides: 'marked', obliques: 'marked', vLine: 'marked', serratus: 'visible'"
    GPT_SIDE_GROOVE = " and a curved groove runs down each side from the lower ribs, at the outer edges of the abdominal muscles"

    def side_body(model, state):
        """The body prompt and the number of side controls shown, for a saved state on a model (fixed seed: the same drawn details)."""
        pg = clipboard_page(browser, errors)
        pg.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({mode: 'person', style: 'photo', photo: false, faceSeed: 7, faceGen: 2, " + state + "}))")
        pg.reload()
        pg.get_by_role("radio", name=model, exact=True).click()
        pg.get_by_role("tab", name=re.compile(r"^Body")).click()
        shown = sum(pg.locator(f'fieldset:has(legend:text-is("{n}")), [role=radiogroup][aria-label="{n}"]').count() for n in SIDE_NAMES)
        body = [t for t in prompts(pg) if "navel" in t]
        pg.close()
        assert body, (model, state)
        return body[0], shown

    def assert_lead(t):
        assert re.search(r"kg[^.]*(, with|,? and) thick forearms", t), t

    def light_of(t):
        return re.findall(r"Seamless[^\n]*", t)

    for model in ("GPT Image 2.6", "Seedream 5.0 Pro"):
        base, shown = side_body(model, "fat: 1, absStyle: 'four'")
        assert shown == 4 and "Sides of the torso" not in base, (model, shown)
        sides, _ = side_body(model, "fat: 1, absStyle: 'four', " + SIDES_SET)
        line = re.search(r"Sides of the torso: [^.\n]*", sides)
        assert line and all(w in line.group(0) for w in ("outer edge of the abs", "defined obliques", "clear V-line", "serratus")), (model, sides)
        assert GPT_SIDE_GROOVE not in sides and "faint lines at the sides" not in sides, model
        assert light_of(sides) == light_of(base), model
        assert re.sub(r" ?Sides of the torso: [^.\n]*\.?", "", sides) == base.replace(GPT_SIDE_GROOVE, ""), model
        for hide in ("absStyle: 'soft'", "absStyle: 'groove'", "fat: 4", "fatBelly: 2", "fatFlanks: 2"):
            hidden, shown = side_body(model, hide + ", " + SIDES_SET)
            assert shown == 0 and "Sides of the torso" not in hidden, (model, hide)
        none, _ = side_body(model, "def: 'none', absStyle: 'auto'")
        none_sides, _ = side_body(model, "def: 'none', absStyle: 'auto', " + SIDES_SET)
        assert "Sides of the torso" in none_sides and "No visible muscle definition." not in none_sides, model
        if model == "Seedream 5.0 Pro":
            assert "No visible muscle definition." in none, "the sentence the sides replace is still written without them"
        # PR #75 review: the line comes after the abdomen's; "Ligne centrale" loses its own "faint lines at the sides" to the side
        # lines; a part the reference outfit covers is not asked for (the one-piece covers the torso but the serratus, the top with
        # bike shorts the lower belly; the GPT shorts leave it bare)
        assert sides.index("segments") < sides.index("Sides of the torso"), (model, sides)
        mid, _ = side_body(model, "fat: 1, absStyle: 'line', " + SIDES_SET)
        assert "vertical groove down the middle" in mid and "faint lines at the sides" not in mid and "outer edge of the abs" in mid, (model, mid)
        piece, _ = side_body(model, "fat: 1, absStyle: 'four', bodyRef: true, refCover: 'onepiece', " + SIDES_SET)
        line = re.search(r"Sides of the torso: [^.\n]*", piece)
        assert line and "serratus" in line.group(0) and not any(w in line.group(0) for w in ("V-line", "outer edge", "obliques")), (model, piece)
        shorts, _ = side_body(model, "fat: 1, absStyle: 'four', bodyRef: true, refCover: 'sport', " + SIDES_SET)
        line = re.search(r"Sides of the torso: [^.\n]*", shorts)
        assert line and "outer edge of the abs" in line.group(0) and ("V-line" in line.group(0)) == (model == "GPT Image 2.6"), (model, shorts)
        own, _ = side_body(model, "fat: 1, absStyle: 'four', bodyRef: false, refCover: 'onepiece', " + SIDES_SET)
        assert "clear V-line" in own, (model, "the user's own outfit may bare it")
        # owner's render, 2026-11-19: short legs never get the runner's "long" and "elongated" legs; average legs keep them
        for legs, fat in ((1, 1), (0, 3)):
            short, _ = side_body(model, f"legs: {legs}, fat: {fat}, legShape: 'runner'")
            assert "tapered runner's legs" in short and not re.search(r"long, tapered|elongated", short), (model, legs, fat, short)
        avg, _ = side_body(model, "legs: 2, fat: 1, legShape: 'runner'")
        assert "long, tapered runner's legs: lean, elongated thigh muscles" in avg, (model, avg)
        # owner, 2026-11-19: the arm of the side views hangs a little forward so the back line shows, with the marked and the light arms
        for arms in ("", "armsOut: 'light', "):
            pose, _ = side_body(model, arms + "fat: 1")
            assert pose.count("; in the side views the arms hang slightly forward, the back line clear") == 1, (model, arms, pose)
        cone, _ = side_body(model, "pres: 'f', bustShape: 'conical', chest: 3")
        assert "hang straight down behind the bust" not in cone, (model, cone)
        # PR #78 review (Sourcery): the conical bust keeps its own arm clause (Seedream only, as before)
        assert ("the arms hang slightly forward, the back line clear; the arms stay behind the bust there, fully separate from it" in cone) == (model == "Seedream 5.0 Pro"), (model, cone)
    assert not errors, errors

    # Owner's render audit, 2026-11-19: "Aucune" back dimples and "Aucun" serratus said in positive words (Auto says nothing); belly fat
    # at "Légère" a small smooth bulge below the navel, the upper abs kept; "Très marqués" obliques; "Triceps" apart from "Biceps" (Auto
    # follows it, prompts unchanged); "heavy" only from "Marquée"; a light cellulite visible in a full-body view
    # owner, 2026-11-19: the "Ventre et torse" retouche card (Seedream) with belly fat "Légère" or a torso depth set, never on Auto
    for state, on in (("fatBelly: 1", True), ("fatBelly: 2", True), ("torsoDepth: 'deep'", True), ("fatBelly: 1, torsoDepth: 'deep'", True), ("fat: 1", False)):
        tc = clipboard_page(browser, errors)
        tc.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({mode: 'person', style: 'photo', photo: false, pres: 'f', headless: true, model: 'seedream', faceSeed: 7, faceGen: 2, " + state + "}))")
        tc.reload()
        assert (tc.get_by_text("Retouch: belly and torso", exact=True).count() == 1) == on, state
        if on:
            torso = [x for x in prompts(tc) if x.startswith("Edit image 1") and "retouch the torso only" in x]
            assert torso and ("the lower belly slightly rounder" in torso[0]) == ("fatBelly" in state) and ("a quarter deeper" in torso[0]) == ("deep" in state), (state, torso)
            assert ("two fingers'" in torso[0]) == ("fatBelly: 2" in state), (state, torso)
            assert ("upper abs stay sharp" in torso[0]) == ("fatBelly: 1" in state), (state, torso)
            assert "Every muscle keeps exactly its size and definition" in torso[0] and "belly line both further out" not in torso[0], (state, torso)
            assert ("fullest point about a third of the way from the navel" in torso[0]) == ("fatBelly" in state), (state, torso)
            # owner's renders, 2026-11-23 (« une langue qui pendouille »): with a pooch, nothing hangs over the waistband and no sag; depth
            # alone keeps the flesh that settles with gravity
            pooch = "fatBelly" in state
            assert ("nothing hanging over the waistband" in torso[0]) == pooch and ("no sag" in torso[0]) == pooch, (state, torso)
            # PR #87 review (Sourcery): the firmness is the belly's only; the bust and glutes keep their own drop
            assert ("every other part keeps its own shape and drop from image 1" in torso[0]) == pooch, (state, torso)
            assert ("settles with gravity" in torso[0]) != pooch and "halfway between the navel" not in torso[0], (state, torso)
            assert ("all of the extra depth at the back" in torso[0]) == ("deep" in state) and "nearly as deep as the chest" not in torso[0], (state, torso)
            assert (", apart from the rounder lower belly" in torso[0]) == ("deep" in state and "fatBelly" in state), (state, torso)
        tc.close()

    # owner, 2026-11-19 (« plusieurs curseurs »): the card's own settings, the pooch and the depth, over the body settings
    def torso_of(state):
        tc = clipboard_page(browser, errors)
        tc.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({mode: 'person', style: 'photo', photo: false, pres: 'f', headless: true, model: 'seedream', faceSeed: 7, faceGen: 2, " + state + "}))")
        tc.reload()
        return tc, [x for x in prompts(tc) if "retouch the torso only" in x or "Pick a pooch or a depth" in x]
    for state, want, absent in (
        ("fatBelly: 1, sdTorsoPooch: '1'", "about half a finger's width", "about a finger's width"),
        ("fatBelly: 2, sdTorsoPooch: '2'", "about a finger's width", "two fingers'"),
        ("sdTorsoPooch: '3'", "about two fingers' width past the line of the upper abs in the side views, as on a fit woman whose upper abs stay sharp", "deeper from back to front"),
        ("torsoDepth: 'deep', sdTorsoDeep: '10'", "the torso about a tenth deeper", "a quarter"),
        ("sdTorsoDeep: '33', sdTorsoPooch: '1'", "the torso about a third deeper", "Pick a pooch or a depth"),
        ("fatBelly: 1, torsoDepth: 'deep', sdTorsoPooch: '0', sdTorsoDeep: '0'", "Pick a pooch or a depth in the card to get this prompt.", "retouch the torso only"),
        # PR #80 review (Sourcery): an explicit none keeps the card with no body setting behind it
        ("sdTorsoPooch: '0'", "Pick a pooch or a depth in the card to get this prompt.", "retouch the torso only"),
        # PR #80 review (Sourcery): belly fat above « Visible » keeps the abs soft, never "stay sharp"
        ("fatBelly: 3, sdTorsoPooch: '1'", "the upper abs kept exactly as soft as they are", "stay sharp"),
    ):
        tc, torso = torso_of(state)
        assert tc.get_by_text("Retouch: belly and torso", exact=True).count() == 1 and len(torso) == 1, (state, torso)
        assert want in torso[0] and absent not in torso[0], (state, torso)
        assert (", apart from the rounder lower belly" in torso[0]) == ("deeper" in torso[0] and "the lower belly slightly rounder" in torso[0]), (state, torso)
        # PR #80 review (Copilot): nothing to retouch, nothing to copy; the bar button leads to the card instead
        off = "Pick a pooch" in torso[0]
        assert tc.locator("#sd-card-growTorso button:has-text('Copy')").first.is_disabled() == off, state
        if off:
            assert tc.locator("#sd-card-growTorso", has_text="Nothing to retouch yet").count() == 1, state
            tc.set_viewport_size({"width": 900, "height": 900})
            tc.evaluate(HOLD_CLIPBOARD)
            tc.locator("#sd-mobile-copy-bar button", has_text="Retouch belly").click()
            tc.wait_for_timeout(300)
            assert tc.evaluate("window.writes.length") == 0, state
        tc.close()
    # owner, 2026-11-23 (« c vraiment pas clair le bouton ventre et haut du corps »): the retouch buttons are named as retouches and their
    # tooltips say what they change on the sheet and how to use them
    tc, _ = torso_of("delts: 'big', sdTorsoPooch: '1'")
    tb = tc.locator("button", has_text="Retouch belly").first.get_attribute("title") or ""
    tu = tc.locator("button", has_text="Retouch upper body").first.get_attribute("title") or ""
    assert "a small pooch below the navel" in tb and "image 1" in tb and "deeper torso" not in tb, tb
    assert "broader shoulders, larger deltoids" in tu and "image 1" in tu, tu
    tc.close()
    # the chips of the card set it, Auto follows the body settings again
    tc, torso = torso_of("fatBelly: 1")
    chips = tc.locator("[data-sd-torso-chips]")
    assert "a finger's width" in torso[0] and chips.count() == 1
    chips.get_by_role("radio", name="Very light", exact=True).click()
    chips.get_by_role("radio", name="+20 %", exact=True).click()
    torso = [x for x in prompts(tc) if "retouch the torso only" in x]
    assert "half a finger's width" in torso[0] and "the torso about a fifth deeper" in torso[0], torso
    # owner, 2026-11-23 (« mettre en rouge 33% pour dire que ça peut faire des trucs négatifs »): every added depth in red, and with a
    # pooch, why: the depth goes to the belly
    for name in ("+10 %", "+20 %", "+33 %"):
        assert "destructive" in chips.get_by_role("radio", name=name, exact=True).get_attribute("class"), name
    assert "destructive" not in chips.get_by_role("radio", name="None", exact=True).last.get_attribute("class")
    warn = tc.locator("[data-sd-depth-warn]")
    assert warn.count() == 1 and "adds to the pooch" in warn.inner_text(), warn.all_inner_texts()
    chips.get_by_role("radio", name="None", exact=True).last.click()
    assert tc.locator("[data-sd-depth-warn]").count() == 0
    # owner's renders, 2026-11-23: belly fat alone, the card's pooch on « Aucun », drew 0 to 3 px; said in red, gone with a pooch
    assert tc.locator("[data-sd-pooch-warn]").count() == 0
    chips.get_by_role("radio", name="None", exact=True).first.click()
    pw = tc.locator("[data-sd-pooch-warn]")
    assert pw.count() == 1 and "0 to 3 px" in pw.inner_text() and "Very light" in pw.inner_text(), pw.all_inner_texts()
    chips.get_by_role("radio", name="Very light", exact=True).click()
    assert tc.locator("[data-sd-pooch-warn]").count() == 0
    chips.get_by_role("radio", name="+20 %", exact=True).click()
    chips.get_by_role("radio", name="Auto", exact=True).first.click()
    torso = [x for x in prompts(tc) if "retouch the torso only" in x]
    assert "about a finger's width" in torso[0], torso
    tc.close()

    # owner, 2026-11-22 (« concernant le petit bidon il est où le curseur ? », « je ne le vois pas sur la planche html »): the card's two
    # settings are also in the Body tab, under « Taille et ventre », on Seedream only; setting one there shows the card
    # PR #83 review: not where the card cannot use them (GPT, the 3D style, a source photo); visible in the Body tab where shown
    for model, style, shown in (("seedream", "photo", True), ("gpt", "photo", False), ("seedream", "3d", False)):
        bt = clipboard_page(browser, errors)
        bt.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({mode: 'person', style: '" + style + "', photo: false, pres: 'f', headless: true, model: '" + model + "', faceSeed: 7, faceGen: 2}))")
        bt.reload()
        bt.get_by_role("tab", name=re.compile(r"^Body")).first.click()
        fs = bt.locator("fieldset", has=bt.get_by_text("Pooch below the navel (retouch)", exact=True))
        dp = bt.get_by_text("Depth in profile (retouch)", exact=True)
        assert fs.count() == (1 if shown else 0) and dp.count() == (1 if shown else 0), (model, style)
        assert not shown or (fs.is_visible() and dp.is_visible()), (model, style)
        if shown:
            assert bt.locator("#sd-card-growTorso").count() == 0
            fs.get_by_text("Very light", exact=True).click()
            bt.wait_for_function("JSON.parse(localStorage.getItem('fiche-perso-seedance-v1') || '{}').sdTorsoPooch === '1'", timeout=5000)
            assert bt.locator("#sd-card-growTorso").count() == 1
            torso = [x for x in prompts(bt) if "retouch the torso only" in x]
            assert len(torso) == 1 and "about half a finger's width" in torso[0], torso
        bt.close()

    # owner, 2026-11-19 (« Uncaught Error: ResizeObserver loop completed with undelivered notifications » in the preview): the copy bar
    # with five buttons, 121 px tall, shown and hidden across the lg breakpoint, never resizes the page inside an observer callback
    ro = clipboard_page(browser, errors)
    ro.add_init_script("window.sdRoErrors = []; window.addEventListener('error', (e) => /ResizeObserver/.test(e.message) && window.sdRoErrors.push(e.message));")
    ro.set_viewport_size({"width": 1000, "height": 900})
    ro.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({mode: 'person', style: 'photo', photo: false, pres: 'f', headless: true, model: 'seedream', faceSeed: 7, faceGen: 2, age: 27, fatBelly: 1, torsoDepth: 'deep', shoulders: 3}))")
    ro.reload()
    assert ro.locator("#sd-mobile-copy-bar button").count() == 5 and ro.locator("#sd-mobile-copy-bar").bounding_box()["height"] > 112
    for w in (1040, 1000, 1040, 1000, 600, 1000):
        ro.set_viewport_size({"width": w, "height": 900})
        ro.wait_for_timeout(250)
    assert ro.evaluate("window.sdRoErrors") == [], ro.evaluate("window.sdRoErrors")
    # PR #79 review (Sourcery): the measure still runs, so the page keeps room for the tall bar
    room = ro.evaluate("""() => { const bar = document.getElementById('sd-mobile-copy-bar'), p = bar.parentElement;
      return [bar.getBoundingClientRect().height, parseFloat(p.style.getPropertyValue('--sd-copy-bar-height')), parseFloat(getComputedStyle(p).paddingBottom)]; }""")
    assert abs(room[0] - room[1]) < 1 and room[2] >= room[0] + 16 - 1, room
    ro.close()

    # owner, 2026-11-22 (« oui un bouton ... si je veux qu'elle ait une cicatrice sur la jambe gauche mais pas droite je dois le pouvoir »):
    # the mirror button replaces one profile with the other one flipped, only when used, on the side chosen
    import base64, struct, tempfile, zlib
    def png(w, h, px):
        raw = b"".join(b"\x00" + bytes(c for x in range(w) for c in px(x, y)) for y in range(h))
        ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
        return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b"")
    SKIN, MARK, BG, GAP = (200, 150, 120), (40, 60, 220), (118, 118, 118), (160, 160, 160)
    def sheet(x, y):
        if x in range(98, 102) or x in range(198, 202) or x in range(298, 302):
            return GAP
        if 135 <= x < 165 and 20 <= y < 180:  # left profile, a mark on its right edge
            return MARK if x >= 160 and 50 <= y < 60 else SKIN
        if 30 <= x < 70 or 230 <= x < 270 or (340 <= x < 360 and 20 <= y < 180):
            return SKIN if 20 <= y < 180 else BG
        return BG
    tmp = pathlib.Path(tempfile.mkdtemp()) / "sheet.png"
    tmp.write_bytes(png(400, 200, sheet))
    mi = clipboard_page(browser, errors)
    mi.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({mode: 'person', style: 'photo', photo: false, pres: 'f', headless: true, model: 'seedream', faceSeed: 7, faceGen: 2, fatBelly: 1}))")
    mi.reload()
    box = mi.locator("[data-sd-mirror]")
    assert box.count() == 1 and "scar, tattoo, birthmark" in box.inner_text()
    def mirrored(keep):
        box.get_by_role("radio", name=keep, exact=True).click()
        with mi.expect_download() as dl:
            mi.locator("#sd-mirror-file").set_input_files(str(tmp))
        data = base64.b64encode(pathlib.Path(dl.value.path()).read_bytes()).decode()
        return dl.value.suggested_filename, mi.evaluate("""(b64) => new Promise((ok) => { const im = new Image(); im.onload = () => {
          const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0);
          const px = (a, b) => Array.from(x.getImageData(a, b, 1, 1).data.slice(0, 3)); ok({mark: px(337, 55), body: px(362, 100), old: px(345, 100), left: px(162, 55), src: px(150, 100), was: px(137, 100)}); };
          im.src = 'data:image/png;base64,' + b64; })""", data)
    name, got = mirrored("Keep the left profile")
    # the left profile (center 150) flipped onto the right one (center 350): its mark comes to the left edge, the body spans 335 to 365
    assert name == "sheet_profils-gauche.png" and got["mark"] == list(MARK) and got["body"] == list(SKIN) and got["old"] == list(SKIN), (name, got)
    assert got["left"] == list(MARK) and got["src"] == list(SKIN), got
    name, got = mirrored("Keep the right profile")
    # the right profile (20 px wide, no mark) flipped onto the left one: the mark is gone, the right profile kept
    assert name == "sheet_profils-droite.png" and got["left"] == list(BG) and got["src"] == list(SKIN) and got["old"] == list(SKIN), (name, got)
    # PR #82 review (Sourcery): the old, wider left figure is gone where the new one does not reach
    assert got["was"] == list(BG), got
    assert "Sheet downloaded" in box.inner_text()
    # PR #82 review (Copilot): an off-centre left profile (125 to 154, next to the gap at 98 to 101): the gaps stay where they are both ways
    def sheet2(x, y):
        if 125 <= x < 155 and 20 <= y < 180 and not (x in range(98, 102)):
            return MARK if x >= 150 and 50 <= y < 60 else SKIN
        return BG if 135 <= x < 165 else sheet(x, y)
    tmp2 = pathlib.Path(tempfile.mkdtemp()) / "sheet2.png"
    tmp2.write_bytes(png(400, 200, sheet2))
    for keep in ("Keep the left profile", "Keep the right profile"):
        box.get_by_role("radio", name=keep, exact=True).click()
        with mi.expect_download() as dl:
            mi.locator("#sd-mirror-file").set_input_files(str(tmp2))
        data = base64.b64encode(pathlib.Path(dl.value.path()).read_bytes()).decode()
        gaps = mi.evaluate("""(b64) => new Promise((ok) => { const im = new Image(); im.onload = () => {
          const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0);
          ok([99, 199, 299].map((a) => [10, 100, 190].map((b) => Array.from(x.getImageData(a, b, 1, 1).data.slice(0, 3))))); };
          im.src = 'data:image/png;base64,' + b64; })""", data)
        assert all(p == list(GAP) for col in gaps for p in col), (keep, gaps)
    # PR #82 review (Copilot): the columns a mirror changes, read on the whole image
    def changed(fn, keep, name):
        src = pathlib.Path(tempfile.mkdtemp()) / name
        src.write_bytes(png(400, 200, fn))
        box.get_by_role("radio", name=keep, exact=True).click()
        with mi.expect_download() as dl:
            mi.locator("#sd-mirror-file").set_input_files(str(src))
        out = base64.b64encode(pathlib.Path(dl.value.path()).read_bytes()).decode()
        return mi.evaluate("""(pair) => Promise.all(pair.map((b64) => new Promise((ok) => { const im = new Image(); im.onload = () => {
          const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0);
          ok(x.getImageData(0, 0, im.width, im.height).data); }; im.src = 'data:image/png;base64,' + b64; }))).then(([a, b]) => {
          const cols = new Set(); for (let i = 0; i < a.length; i += 4) if (a[i] !== b[i] || a[i + 1] !== b[i + 1] || a[i + 2] !== b[i + 2]) cols.add((i / 4) % 400);
          return [...cols].sort((m, n) => m - n); })""", [base64.b64encode(src.read_bytes()).decode(), out])
    # a one-pixel gap at 100 next to the off-centre left profile, four-pixel gaps elsewhere: only the target profile's panel changes, both ways
    def sheet3(x, y):
        if x in (98, 99, 101):
            return BG
        return GAP if x == 100 else sheet2(x, y)
    # a front view in two runs of skin (30 to 45 and 56 to 70, a neutral garment between them): the gaps place it, the back view stays
    def sheet4(x, y):
        return BG if 46 <= x < 56 else sheet(x, y)
    # the same front view without the gaps: five runs for four views, refused rather than guessed
    def sheet5(x, y):
        return BG if sheet4(x, y) == GAP else sheet4(x, y)
    for fn, name, panels in ((sheet3, "sheet3.png", {"Keep the left profile": (302, 400), "Keep the right profile": (102, 198)}),
                             (sheet4, "sheet4.png", {"Keep the left profile": (302, 400), "Keep the right profile": (102, 198)})):
        for keep, (lo, hi) in panels.items():
            cols = changed(fn, keep, name)
            assert cols is not None and cols and all(lo <= c < hi for c in cols), (name, keep, cols)
    # PR #82 review (Sourcery): an image without the two profiles is refused, nothing downloaded
    plain = pathlib.Path(tempfile.mkdtemp()) / "plain.png"
    plain.write_bytes(png(400, 200, lambda x, y: BG))
    mi.evaluate("window.sdDl = 0; document.addEventListener('click', (e) => e.target.download && window.sdDl++, true)")
    mi.locator("#sd-mirror-file").set_input_files(str(plain))
    box.get_by_text("This is not a four-view sheet").wait_for(timeout=5000)
    assert mi.evaluate("window.sdDl") == 0
    # PR #82 review (Copilot): the front view in two runs without the gaps is refused, nothing downloaded
    five = pathlib.Path(tempfile.mkdtemp()) / "sheet5.png"
    five.write_bytes(png(400, 200, sheet5))
    box.get_by_role("radio", name="Keep the left profile", exact=True).click()
    mi.locator("#sd-mirror-file").set_input_files(str(five))
    mi.wait_for_timeout(1500)
    assert mi.evaluate("window.sdDl") == 0 and "This is not a four-view sheet" in box.inner_text()
    mi.close()

    # PR #76 review (Codex): an export with the bust set "Basse" (lowset) imports with it
    io = clipboard_page(browser, errors)
    io.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({mode: 'person', pres: 'f', chest: 3, bustHigh: 'lowset', sdTorsoPooch: '1', sdTorsoDeep: '33'}))")
    io.reload()
    with io.expect_download() as dl:
        io.get_by_role("button", name=re.compile(r"Export")).first.click()
    saved = dl.value.path()
    io.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({mode: 'person', pres: 'f', chest: 3, bustHigh: 'auto'}))")
    io.reload()
    io.locator("#sd-io-file").set_input_files(str(saved))
    # the import always asks before replacing the current settings: wait for that question, then for the saved state
    io.get_by_role("button", name="Replace", exact=True).click()
    io.wait_for_function("JSON.parse(localStorage.getItem('fiche-perso-seedance-v1') || '{}').bustHigh === 'lowset'", timeout=5000)
    # and the two settings of the « Ventre et torse » card
    assert io.evaluate("[JSON.parse(localStorage.getItem('fiche-perso-seedance-v1')).sdTorsoPooch, JSON.parse(localStorage.getItem('fiche-perso-seedance-v1')).sdTorsoDeep]") == ["1", "33"]
    io.close()
    # GPT audit of v1.14.1 (F07): a local save the browser refuses shows a banner pointing to Export; the next save that works removes it
    sv = clipboard_page(browser, errors)
    sv.evaluate("() => { window.sdBlock = true; const set = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) {"
                " if (window.sdBlock && k === 'fiche-perso-seedance-v1') throw new DOMException('blocked', 'SecurityError');"
                " return set.call(this, k, v); }; }")
    sv.get_by_role("radio", name="Man", exact=True).first.click()
    banner = sv.locator("#sd-save-fail[role=alert]")
    banner.wait_for(timeout=5000)
    assert "Settings not saved" in banner.inner_text() and "Export" in banner.inner_text(), banner.inner_text()
    # PR #97 review (Codex): on a phone the banner sits above the fixed copy bar, never over its buttons
    sv.set_viewport_size({"width": 390, "height": 844})
    sv.get_by_role("radio", name="Woman", exact=True).first.click()
    sv.wait_for_timeout(300)
    bar = sv.locator("#sd-mobile-copy-bar").bounding_box()
    box = banner.bounding_box()
    assert bar and box and box["y"] + box["height"] <= bar["y"], (box, bar)
    # PR #97 review (Sourcery): a taller copy bar, without a resize, moves the banner up too
    sv.evaluate("document.getElementById('sd-mobile-copy-bar').style.paddingTop = '80px'")
    sv.wait_for_timeout(300)
    bar, box = sv.locator("#sd-mobile-copy-bar").bounding_box(), banner.bounding_box()
    assert box["y"] + box["height"] <= bar["y"], (box, bar)
    sv.evaluate("document.getElementById('sd-mobile-copy-bar').style.paddingTop = ''")
    sv.evaluate("window.sdBlock = false")
    sv.get_by_role("radio", name="Man", exact=True).first.click()
    banner.wait_for(state="detached", timeout=5000)
    sv.close()

    # GPT audit of v1.14.1 (F01): what a GPT head copy records (numbers, or "2/3" with the face fat) and the eye and nose sliders'
    # own values come back from an export unchanged, with no value announced as outside the choices; a head copy saved before these
    # fields existed gets each missing one from the current settings, never overwriting one that is there
    STORE = "JSON.parse(localStorage.getItem('fiche-perso-seedance-v1'))"
    for head in ("headLooks: 2, headFat: 2", "headLooks: 2, headFat: '2/3'"):
        io = clipboard_page(browser, errors)
        io.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({model: 'gpt', modelPick: 1, mode: 'person', pres: 'f',"
                    f" looks: 3, fat: 2, faceFat: 3, headSig: 'abc', {head}, eyeSize: 'xsmall', noseW: 'xwide'}}))")
        io.reload()
        sent = io.evaluate(f"(({{headLooks, headFat, eyeSize, noseW}}) => [headLooks, headFat, eyeSize, noseW])({STORE})")
        with io.expect_download() as dl:
            io.get_by_role("button", name=re.compile(r"Export")).first.click()
        saved = dl.value.path()
        io.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({mode: 'person', pres: 'f', looks: 1}))")
        io.reload()
        io.locator("#sd-io-file").set_input_files(str(saved))
        io.get_by_role("button", name="Replace", exact=True).wait_for(timeout=5000)
        assert "outside the possible choices" not in io.locator("body").inner_text(), head
        io.get_by_role("button", name="Replace", exact=True).click()
        io.wait_for_function(f"{STORE}.looks === 3", timeout=5000)
        back = io.evaluate(f"(({{headLooks, headFat, eyeSize, noseW}}) => [headLooks, headFat, eyeSize, noseW])({STORE})")
        assert back == sent and sent[2:] == ["xsmall", "xwide"], (head, sent, back)
        io.close()
    io = clipboard_page(browser, errors)
    io.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({model: 'gpt', modelPick: 1, mode: 'person', pres: 'f',"
                " looks: 3, fat: 2, headSig: 'abc', headLooks: '', headFat: '2/3'}))")
    io.reload()
    assert io.evaluate(f"[{STORE}.headLooks, {STORE}.headFat]") == [3, "2/3"]
    io.close()
    # PR #94 review (Sourcery): a missing headFat is filled with the face fat too; a malformed head field is dropped at import
    io = clipboard_page(browser, errors)
    io.evaluate("localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({model: 'gpt', modelPick: 1, mode: 'person', pres: 'f',"
                " looks: 3, fat: 2, faceFat: 3, headSig: 'abc', headLooks: '', headFat: ''}))")
    io.reload()
    assert io.evaluate(f"[{STORE}.headLooks, {STORE}.headFat]") == [3, "2/3"]
    import json, tempfile
    bad = pathlib.Path(tempfile.mkdtemp()) / "bad.json"
    bad.write_text(json.dumps({"app": "planches-seedance", "format": 1,
                               "state": {"mode": "person", "looks": 2, "headLooks": "abc", "headFat": "9/9"}}))
    io.locator("#sd-io-file").set_input_files(str(bad))
    io.get_by_text(re.compile(r"2 values outside the possible choices")).wait_for(timeout=5000)
    # PR #100 review: an "Agent 3D" chip value outside its list is dropped at import, a listed one kept
    bad.write_text(json.dumps({"app": "planches-seedance", "format": 1,
                               "state": {"mode": "person", "a3dEdge": "BOGUS", "a3dTint": "PALE", "a3gGrade": "nope"}}))
    io.reload()
    io.locator("#sd-io-file").set_input_files(str(bad))
    io.get_by_text(re.compile(r"2 values outside the possible choices")).wait_for(timeout=5000)
    io.get_by_role("button", name="Replace", exact=True).click()
    io.wait_for_function(f"{STORE}.a3dTint === 'PALE'", timeout=5000)
    back = io.evaluate(f"(({{a3dEdge, a3dTint, a3gGrade}}) => [a3dEdge, a3dTint, a3gGrade])({STORE})")
    assert back[1] == "PALE" and back[0] != "BOGUS" and back[2] != "nope", back
    io.close()
    SMOOTH_BACK = "the lower back smooth and evenly filled just above the glutes"
    for model in ("GPT Image 2.6", "Seedream 5.0 Pro"):
        smooth, _ = side_body(model, "fat: 1, backDimples: 'smooth'")
        auto_back, _ = side_body(model, "fat: 1, backDimples: 'none'")
        assert SMOOTH_BACK in smooth and SMOOTH_BACK not in auto_back and "dimples in the lower back" not in smooth, model
        ribs, _ = side_body(model, "fat: 1, absStyle: 'four', serratus: 'none', obliques: 'strong'")
        line = re.search(r"Sides of the torso: [^.\n]*", ribs)
        assert line and "sides of the ribcage below the armpits smooth" in line.group(0) and "serratus" not in line.group(0), (model, ribs)
        assert "thick, very muscular obliques" in line.group(0), (model, ribs)
        belly, _ = side_body(model, "fat: 1, absStyle: 'four', fatBelly: 1")
        assert "small, smooth bulge of soft fat" in belly and "smooth and flat" not in belly and "softly rounded" in belly, (model, belly)
        flat, _ = side_body(model, "fat: 1, absStyle: 'flat', defAbs: 'clear', fatBelly: 1")
        assert "a firm, smooth upper stomach" in flat and "a flat, smooth stomach" not in flat, (model, flat)
        assert "thin layer of soft fat below the navel" not in belly, model
        split, _ = side_body(model, "fat: 1, biceps: 'medium', triceps: 'huge'")
        assert "moderate biceps" in split and "very large triceps" in split and "biceps and triceps" not in split, (model, split)
        for same in ("biceps: 'big'", "biceps: 'big', triceps: 'big'"):
            both, _ = side_body(model, "fat: 1, " + same)
            assert "biceps and triceps" in both and "very large triceps" not in both, (model, same, both)
        # owner, 2026-11-23 (« juste avant le poignet, celui qui sert à serrer la main »): « Avant-bras », nothing said on Auto; from
        # « Développés » up, never "not bulky", "slender arms", "average-sized", "no muscle bulk", leanness or every forearm tendon next to them
        fore, _ = side_body(model, "fat: 1, defArms: 'strong', forearms: 'big'")
        assert "strong, full, smooth forearms" in fore and "the wrists slim" in fore, (model, fore)
        # owner's render, 2026-11-23 (« avant bras vide »): on Seedream, big forearms are said in the first sentence too
        if model == "Seedream 5.0 Pro":
            assert_lead(fore)
        assert not re.search(r"slender arms|Arm and shoulder muscles stay average-sized|dry and wiry|no muscle bulk|tendon visible|clearly separated forearm muscles|Definition from leanness|upper arms[^.;]*not bulky", fore), (model, fore)
        no_fore, _ = side_body(model, "fat: 1, defArms: 'strong'")
        assert "smooth forearms" not in no_fore and "Forearms:" not in no_fore, (model, no_fore)
        # PR #85 review (Sourcery): the marked arms keep their forearm detail without the setting
        assert re.search(r"tendon visible|clearly separated forearm muscles", no_fore), (model, no_fore)
        # "Aspect des muscles" at "Pleins et lisses": the sizes stay, no sharp definition, no hard light; very large deltoids never next to
        # "no muscle bulk"
        smooth_mus, _ = side_body(model, "fat: 2, defShoulders: 'strong', defBack: 'strong', delts: 'huge', biceps: 'big', musLook: 'smooth'")
        assert "full, rounded muscles under a thin, even layer of soft fat" in smooth_mus and "very large, round deltoids" in smooth_mus, (model, smooth_mus)
        assert not re.search(r"sharply|crisp shadows|deep groove", smooth_mus), (model, smooth_mus)
        sharp, _ = side_body(model, "fat: 2, defShoulders: 'strong', defBack: 'strong', delts: 'huge', biceps: 'big'")
        # owner's render, 2026-11-23 (« Pleins et lisses » at 52 kg, slim build: « le muscle gros et lisse est pas présent »): on a slim
        # build the smooth muscles never come with a "lean" frame, the hip bones or the ribs; without them the slim frame keeps its words
        if model == "Seedream 5.0 Pro":
            slim_smooth, _ = side_body(model, "fat: 1, chest: 3, delts: 'big', musLook: 'smooth'")
            slim_dry, _ = side_body(model, "fat: 1, chest: 3, delts: 'big'")
            assert "Apart from the bust, a slim frame" in slim_smooth and "hip bones" not in slim_smooth, slim_smooth
            assert "Apart from the bust, a lean frame" in slim_dry and "hip bones" in slim_dry, slim_dry
            # PR #84 review (Copilot): « Très mince » keeps its ribs without « Pleins et lisses », drops them with it
            thin_smooth, _ = side_body(model, "fat: 0, chest: 3, delts: 'big', musLook: 'smooth'")
            thin_dry, _ = side_body(model, "fat: 0, chest: 3, delts: 'big'")
            assert "the ribs showing clearly" not in thin_smooth and "the ribs showing clearly" in thin_dry, (thin_smooth, thin_dry)
        assert "full, rounded muscles under a thin" not in sharp and re.search(r"sharply|crisp shadows", sharp), (model, sharp)
        delts_only, _ = side_body(model, "fat: 1, def: 'subtle', delts: 'huge'")
        assert "no muscle bulk" not in delts_only, (model, delts_only)
        if model == "Seedream 5.0 Pro":
            # PR #76 review (Codex): marked veins bring the hard light; with smooth muscles it stays on the veins alone
            veins, _ = side_body(model, "fat: 1, def: 'subtle', veins: 'strong', biceps: 'big', musLook: 'smooth'")
            assert "crisp shadows that bring out the veins" in veins and "crisp shadows on the muscles" not in veins, (model, veins)
        # "4 carreaux + ligne centrale" (owner, 2026-11-19): the four upper segments and the centre line below the navel; with light belly
        # fat, no flat lower belly
        fl, _ = side_body(model, "fat: 1, absStyle: 'fourline', defAbs: 'clear'")
        assert re.search(r"four (visible abdominal )?segments", fl) and "below the navel" in fl and "groove" in fl, (model, fl)
        flp, _ = side_body(model, "fat: 1, absStyle: 'fourline', defAbs: 'clear', fatBelly: 1")
        assert "smooth and flat" not in flp and "softly rounded" in flp, (model, flp)
        # "Épaisseur du torse" (owner, 2026-11-19): the depth in profile among the body details; Auto says nothing
        deep, _ = side_body(model, "fat: 1, torsoDepth: 'deep'")
        assert "a deep torso in profile" in deep and "torso in profile" not in side_body(model, "fat: 1")[0], (model, deep)
        cell, _ = side_body(model, "fat: 1, cellulite: 'light'")
        assert "a few small, shallow dimples, clearly visible in a full-body view" in cell, (model, cell)
        if model == "Seedream 5.0 Pro":
            assert "with strong, muscular arms" in side_body(model, "fat: 1, triceps: 'big'")[0], model
            assert "with a small, soft pooch of fat just below the navel." in belly, (model, belly)
            pooch = side_body(model, "fat: 1, triceps: 'big', fatBelly: 1")[0]
            assert "with strong, muscular arms, and a small, soft pooch of fat just below the navel." in pooch, (model, pooch)
            light, _ = side_body(model, "fat: 1, fatLower: 1, defShoulders: 'clear', defBack: 'clear'")
            heavy, _ = side_body(model, "fat: 1, fatLower: 3, defShoulders: 'clear', defBack: 'clear'")
            lead = next(ln for ln in light.split("\n") if "deliberately imperfect" in ln)
            assert ": soft hips and thighs" in lead and "heavy" not in lead, (model, lead)
            assert ": soft, heavy hips and thighs" in heavy, (model, heavy)
    assert not errors, errors

    # Seedream, the very slim body the owner tested (docs/PROMPT-LOG-ARCHIVE.md, 2026-10-11), with the settings that shape the
    # lines checked here: muscles at "Discrets" except the arms, very marked veins, abs with a centre line at "Discrets";
    # height and proportions stay at their defaults, as they change none of these lines. The zones at "Discrets" share
    # one phrase, the pear bust says nothing athletic, and the hard light brings out the veins, not the muscles. Three
    # separate conditions keep the light on the muscles:
    # - a body that is not lean (musculature over "Athlétique", biceps or trapezius at "Développés" or "Massifs"): the
    #   shared phrase also drops "no muscle bulk";
    # - a zone at "Marqués": on a lean body, the shared phrase keeps "no muscle bulk";
    # - fewer zones at "Discrets" than at "Présents" or "Marqués" in the Muscles line: no shared phrase, each zone keeps
    #   its own.
    on_muscles = "weak fill: crisp shadows on the muscles and veins."
    tested = ("Muscles: barely visible muscles, no muscle bulk, a visible groove between biceps and triceps, slim upper arms,"
              " a flat trapezius line, a smooth upper chest.")
    for extra, wanted in (
        ("", (tested,
              # v128 (owner: "Discrets" and "Présents" abs looked the same): "Discrets" no longer reads "softly visible"
              "Abdomen: a flat stomach with a single vertical groove down the middle and no horizontal lines, only faintly hinted, no deep shadows.",
              "weak fill: crisp shadows that bring out the veins; the muscles stay smooth.",
              "the upper part slightly deflated; the lowest point")),
        ("absStyle: 'auto'", (tested,)),  # abs at "Discrets" with no style: in the shared phrase, not one of their own
        ("absStyle: 'six', defAbs: 'auto'", ("Abdomen: six segments in three rows, with clear shadow lines.",)),
        ("pres: 'm'", ("Muscles: barely visible muscles, no muscle bulk, a visible groove between biceps and triceps, slim"
                       " upper arms, a flat trapezius line.",)),  # a man's chest at "Discrets" in the shared phrase
        # a tie that the man's chest makes: two zones at "Discrets" (legs, chest) against two at "Présents" share the phrase
        ("pres: 'm', def: 'clear', defLegs: 'subtle', defChest: 'subtle', defBack: 'none'", (
            "Muscles: barely visible muscles, no muscle bulk, defined shoulders, a visible groove between biceps and triceps,"
            " slim upper arms, a flat trapezius line.",)),
        ("biceps: 'big'", ("Muscles: barely visible muscles, a visible groove", on_muscles)),
        ("traps: 'huge'", ("Muscles: barely visible muscles, a visible groove", on_muscles)),
        ("muscle: 3", ("Muscles: barely visible muscles, a visible groove", on_muscles)),  # "Forte", the first level over "Athlétique"
        ("defArms: 'strong'", ("Muscles: barely visible muscles, no muscle bulk, very marked arms", on_muscles)),
        ("def: 'clear'", ("Muscles: defined shoulders", on_muscles)),
        # one zone at "Discrets" against two at "Présents": each keeps its own phrase; the abs at "Discrets" have their
        # own line and do not count
        ("def: 'clear', defLegs: 'subtle', defBack: 'none'", (
            "Muscles: defined shoulders, a visible groove between biceps and triceps, lean, softly toned legs, slim upper"
            " arms, a flat trapezius line, a smooth upper chest.", on_muscles)),
    ):
        slim = clipboard_page(browser, errors)
        slim.evaluate(f"""localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: 'seedream', modelPick: 1,
            mode: 'person', style: 'photo', pres: 'f', age: 27, fat: 0, muscle: 1, chest: 3, bustShape: 'pear',
            headless: true, thighs: 1, absStyle: 'line', defAbs: 'subtle', biceps: 'slim', traps: 'flat', def: 'subtle', defArms: 'clear',
            veins: 'strong', {extra}}}))""")
        slim.reload()
        body = next(t for t in prompts(slim) if "Muscles:" in t)
        assert all(w in body for w in wanted), (extra, [w for w in wanted if w not in body], body)
        assert "lean athletic" not in body, (extra, body)
        slim.close()
    assert not errors, errors

    # Thighs the leg definition says soft (hip and thigh fat from "Light", saddlebags, cellulite, front thigh fat from "Visible")
    # are never "slim, lean thighs" in the size line, in either engine (owner's render, 2026-10-28); without them "lean" stays.
    for model in ("seedream", "gpt"):
        for extra, lean in (
            ("", True),
            ("fatLower: 1", False),
            ("fatLower: 4", False),
            ("saddle: 'light'", False),
            ("cellulite: 'light'", False),
            ("fatThighs: 1", True),
            ("fatThighs: 2", False),
        ):
            soft = clipboard_page(browser, errors)
            soft.evaluate(f"""localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: '{model}', modelPick: 1,
                mode: 'person', style: 'photo', pres: 'f', age: 26, faceSeed: 5, fat: 1, thighs: 1, headless: true, bodyRef: true,
                refCover: 'tanga', {extra}}}))""")
            soft.reload()
            text = "\n".join(prompts(soft))
            if model == "seedream":
                # owner's render, 2026-11-23 (« Cuisses : Fines ça fait mincir tout le corps »): on Seedream, thin thighs are "narrow", never
                # "slim" or "lean", and only the thighs
                assert "narrow thighs, clearly narrower than the hips; only the thighs are narrow: the shoulders, arms, bust and waist keep the size set above" in text, (extra, re.findall(r"[^.;]*thighs[^.;]*", text))
                assert not re.search(r"(slim|lean),? (lean )?thighs", text), (extra, re.findall(r"[^.;]*thighs[^.;]*", text))
            else:
                assert ("slim, lean thighs, clearly narrower than the hips" in text) == lean, (model, extra, re.findall(r"[^.;]*thighs[^.;]*", text))
                assert lean or "slim thighs, clearly narrower than the hips" in text, (model, extra, re.findall(r"[^.;]*thighs[^.;]*", text))
            soft.close()
    assert not errors, errors

    # A saved GPT session from before the model choice was recorded keeps GPT, and so does one saved by an earlier build
    # without a hand pick for a subject Seedream can do; a first visit opens on Seedream.
    kept = clipboard_page(browser, errors)
    for pick in ("", ", modelPick: 0"):
        kept.evaluate(f"localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{mode: 'person', style: 'photo', photo: false, model: 'gpt'{pick}}}))")
        kept.reload()
        kept.wait_for_timeout(300)  # the live engine rule (P53) would switch it right after the first render
        expect(kept.get_by_role("radio", name="GPT Image 2.6", exact=True)).to_be_checked()
    kept.evaluate("localStorage.clear()")
    kept.reload()
    expect(kept.get_by_role("radio", name="Seedream 5.0 Pro", exact=True)).to_be_checked()
    assert not errors, errors

    # Seedream makes objects, places and animals from their GPT prompts, minus what only ChatGPT acts on: an earlier
    # image of the conversation, the regenerate loop, "several in the same GPT conversation" left on. Each card names
    # the file to attach, and no help text speaks of GPT or of a conversation. In every style: Photo, 3D and 2D.
    chat_only = re.compile(r"conversation|just above|earlier image|GENERATION LIMIT|regenerate|attempt")
    for state, tab in (
        ("mode: 'object', objCat: 'object'", "Look"),
        ("mode: 'object', objCat: 'object', style: '2d'", None),
        ("mode: 'object', objCat: 'house', objTime: 'both', style: '3d'", None),
        ("mode: 'animal', style: '2d'", None),
        ("mode: 'object', objCat: 'clothing', photo: true", None),
        ("mode: 'object', objCat: 'vehicle', photo: true, photoOnly: true", None),
        ("mode: 'object', objCat: 'house', objTime: 'both'", None),
        ("mode: 'object', objCat: 'interior', objTime: 'both', photo: true", None),
        ("mode: 'animal', style: '3d'", "Marks"),
        ("mode: 'animal', photo: true", None),
        ("mode: 'animal', multiChar: true, name: 'Rex'", None),
        ("mode: 'person', style: 'photo', photo: false", "Marks"),
    ):
        sd = clipboard_page(browser, errors)
        sd.evaluate(f"localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: 'seedream', modelPick: 1, {state}}}))")
        sd.reload()
        texts = prompts(sd)
        if "person" not in state:
            assert len(texts) >= 2 and not any(chat_only.search(t) for t in texts), (state, [chat_only.search(t) for t in texts])
            body = sd.locator("body").inner_text()
            assert not re.search(r"(?i)conversation|GPT picks", body), (state, re.search(r"(?i).{60}(conversation|GPT picks).{20}", body))
            assert not sd.locator("[placeholder*='GPT']").count(), state
            if "photo: true" not in state and "objCat: 'object'" in state:
                assert "View 1: obj_" in body, state
            if "mode: 'object'" in state and not re.search(r"objCat: '(house|interior)'", state):
                assert "Triptych: the 3 views in one image" in body, state
        if tab:
            sd.get_by_role("tab", name=tab, exact=True).click()
            assert "conversation" not in sd.locator("body").inner_text().lower(), (state, tab)
        sd.close()
    # A GPT copy of the same animal, changed since, makes GPT build on it; Seedream names no earlier sheet.
    seen = clipboard_page(browser, errors)
    seen.get_by_role("radio", name="GPT Image 2.6", exact=True).click()
    seen.get_by_role("radio", name="Animal", exact=True).click()
    seen.get_by_role("button", name="Copy for GPT Image 2.6").first.click()  # the animal sheet
    seen.wait_for_function("window.writes.length === 1")
    seen.evaluate("() => window.writes[0]()")
    seen.wait_for_function(f"{SAVED}.headSig")
    seen.get_by_role("tab", name="Coat").click()
    seen.get_by_text("Long coat", exact=True).click()
    assert "the most recent animal sheet" in prompts(seen)[0]
    seen.get_by_role("radio", name="Seedream 5.0 Pro", exact=True).click()
    texts = prompts(seen)
    assert len(texts) == 2 and not any(chat_only.search(t) or "most recent" in t for t in texts), [t[:300] for t in texts]
    # A person's parts stay a person's, even after a person with a headless body and a shape guide: no retouch card, no
    # shape option, no three-step layout; copying the animal sheet names no head sheet, and its close-ups mark none as copied.
    pet = clipboard_page(browser, errors)
    pet.evaluate("""localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({model: 'seedream', modelPick: 1,
        mode: 'person', headless: true, sdShapeRef: true}))""")
    pet.reload()
    pet.evaluate(HOLD_CLIPBOARD)  # the reload dropped it
    expect(pet.get_by_text("Choose the retouch", exact=True)).to_be_attached()  # the person's cards were drawn
    pet.get_by_role("radio", name="Animal", exact=True).click()
    open_folds(pet)
    text = pet.locator("body").inner_text()
    assert pet.locator(CARD_H3).all_inner_texts()[:2] == ["Animal sheet", "Head close-ups (optional)"], pet.locator(CARD_H3).all_inner_texts()
    for word in ("Choose the retouch", "shape guide", "bust shape", "Your three steps", "Combine head and body"):
        assert word not in text, word
    assert "The animal sheet: char_" in text
    copy = pet.get_by_role("button", name="Copy for Seedream 5.0 Pro")
    sheet, close = copy.nth(0).element_handle(), copy.nth(1).element_handle()  # labels change to "Copied"
    sheet.click()
    pet.wait_for_function("window.writes.length === 1")
    pet.evaluate("() => window.writes[0]()")
    expect(pet.get_by_text("Copied. Paste it into Seedream 5.0 Pro.")).to_be_visible()
    close.click()
    pet.wait_for_function("window.writes.length === 2")
    pet.evaluate("() => window.writes[1]()")
    pet.wait_for_function("(b) => b.innerText.startsWith('Copied')", arg=close)  # the copy has been handled
    assert not pet.evaluate(f"{SAVED}.sdHeadSig"), pet.evaluate(f"{SAVED}.sdHeadSig")
    # People in 3D and 2D now have usable Seedream sheets.
    flat = clipboard_page(browser, errors)
    for style in ("3d", "2d"):
        flat.evaluate("style => localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({model: 'seedream', modelPick: 1, mode: 'person', style}))", style)
        flat.reload()
        assert flat.locator(CARD_H3).all_inner_texts() == ["Head sheet", "Body sheet"]
        texts = prompts(flat)
        assert len(texts) == 2 and all(texts)
        assert not re.search(r"conversation|GENERATION LIMIT|this message", "\n".join(texts))
    assert not errors, errors

    # Checks from the owner's second v95 line (the tests/ui_*.py scripts of its build chain), in English.
    def saved_page(state, viewport=None, scheme=None):
        """A Seedream person page opened on a saved state, its clipboard held as in clipboard_page."""
        if scheme:
            pg = browser.new_context(viewport={"width": 1440, "height": 1000}, color_scheme=scheme).new_page()
            pg.route(re.compile(r"^https://fonts\.(googleapis|gstatic)\.com/"), lambda route: route.fulfill(body=""))
            pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
            pg.goto(page_path.resolve().as_uri())
        else:
            pg = clipboard_page(browser, errors)
        if viewport:
            pg.set_viewport_size(viewport)
        pg.evaluate(f"localStorage.setItem('fiche-perso-seedance-v1', JSON.stringify({{model: 'seedream', modelPick: 1, mode: 'person', {state}}}))")
        pg.reload()
        pg.evaluate(HOLD_CLIPBOARD)
        return pg

    # Bust: six steps, "Fairly generous" (stored as 2.5) between "Medium" and "Generous"; a man's chest reads 2.5 as one
    # step below "Developed".
    bust = saved_page("pres: 'f', chest: 2")
    bust.get_by_role("tab", name=re.compile(r"^Body")).click()
    slider = bust.get_by_role("slider", name="Bust", exact=True)
    stored = []
    for key in ["ArrowRight"] * 3 + ["ArrowLeft"] * 5:
        slider.press(key)
        stored.append(bust.evaluate(f"{SAVED}.chest"))
        if stored == [2.5]:
            row = bust.locator("span#l-chest").locator("xpath=ancestor::div[contains(@class,'py-4')][1]").inner_text()
            assert "Fairly generous" in row and "≈ cup C to D" in row and "then H for Very generous" in row, row
    assert stored == [2.5, 3, 4, 3, 2.5, 2, 1, 0], stored
    pecs = saved_page("pres: 'm', chest: 2.5")
    pecs.get_by_role("tab", name=re.compile(r"^Body")).click()
    pecs.get_by_role("slider", name="Chest", exact=True).press("ArrowRight")
    assert pecs.evaluate(f"{SAVED}.chest") == 3
    bust.close()
    pecs.close()

    # "Very generous" bust on Seedream: the loose top replaces the triangle and comes with bike shorts; the fitted top stays
    # an option, drawn in red, with a warning once picked; at "Generous" it is the plain option again; GPT gets its shorts.
    outfit = "age: 27, bodyRef: true, headless: true"
    warn = "Fitted top with a Very generous bust: Seedream often removes the image"
    loose = saved_page(f"pres: 'f', chest: 4, refCover: 'sport', {outfit}")
    loose.get_by_role("tab", name="Outfit").click()
    text = loose.locator("body").inner_text()
    assert "Loose sleeveless top and bike shorts, barefoot" in text and warn not in text
    assert "Seedream: loose sleeveless top and Brazilian-cut tanga, barefoot (replaces the triangle at Very generous)" in text
    fitted = loose.locator("label", has_text="Fitted top and bike shorts, barefoot")
    assert "border-destructive" in fitted.get_attribute("class")
    assert "a loose cobalt-blue" in next(t for t in prompts(loose) if "Outfit, the same" in t)
    fitted.click()
    assert loose.evaluate(f"{SAVED}.refCover") == "fitted" and warn in loose.locator("body").inner_text()
    body = next(t for t in prompts(loose) if "Outfit, the same" in t)
    assert "a fitted cobalt-blue sleeveless cropped top" in body and "a loose cobalt-blue" not in body, body
    loose.close()
    for state, want in ((f"pres: 'f', chest: 3, refCover: 'fitted', {outfit}", "a fitted cobalt-blue sleeveless cropped top"),
                        (f"pres: 'f', chest: 4, refCover: 'fitted', {outfit}, model: 'gpt'", "compression shorts")):
        other = saved_page(state)
        other.get_by_role("tab", name="Outfit").click()
        assert warn not in other.locator("body").inner_text(), state
        if "gpt" not in state:
            assert "destructive" not in other.locator("label", has_text="Fitted top and bike shorts, barefoot").get_attribute("class")
        assert want in next(t for t in prompts(other) if "utfit" in t), state
        other.close()
    # the red warning and the red option keep a 4.5:1 contrast on their background, in both themes
    for scheme in ("dark", "light"):
        red = saved_page(f"pres: 'f', chest: 4, refCover: 'fitted', {outfit}", scheme=scheme)
        red.get_by_role("tab", name="Outfit").click()
        ratios = red.evaluate("""() => {
          const rgb = (s) => s.match(/[\\d.]+/g).map(Number).slice(0, 3);
          const lum = (c) => { c = c.map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
            return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; };
          const bg = (el) => { for (; el; el = el.parentElement) { const b = getComputedStyle(el).backgroundColor;
            if (b && !/rgba\\(0, 0, 0, 0\\)|transparent/.test(b)) return b; } return "rgb(255, 255, 255)"; };
          const cr = (el) => { const x = lum(rgb(getComputedStyle(el).color)), y = lum(rgb(bg(el)));
            return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
          const out = [...document.querySelectorAll("p.text-destructive")].map(cr);
          document.querySelectorAll("label").forEach((l) => /Fitted top and bike shorts/.test(l.textContent) && out.push(cr(l)));
          return out;
        }""")
        assert len(ratios) == 2 and min(ratios) >= 4.5, (scheme, ratios)
        red.context.close()

    # "Dress for assembly" writes the outfit of the with-head body sheet word for word (the dressed sheet becomes its image 2): a man's top
    # lies over his chest, a very slim woman's has the lower neckline; at "Very generous" both cards carry the red warning.
    head_outfit = re.compile(r"Outfit, the same in every view: (.*?)\. Opaque, plain, no logos\.")
    dress_outfit = re.compile(r"Change only this: the outfit is replaced by (.*?); opaque, plain, no logos; ")
    dress_warn = "make the headless body sheet in the loose top"
    for state, warned in (("pres: 'f', chest: 4, fat: 0, bustShape: 'low'", True), ("pres: 'f', chest: 3, fat: 2", False),
                          ("pres: 'm', chest: 2, fat: 2", False)):
        dressed = saved_page(f"age: 27, bodyRef: true, headless: true, refCover: 'sport', {state}")
        open_folds(dressed)
        dressed.get_by_role("button", name="Dress for assembly", exact=True).click()
        prompts(dressed)
        edit = dressed.locator('pre[data-out="iter"]').text_content()  # card 3 (since v147 a bust retouch card can come before it)
        assert (dress_warn in dressed.locator("body").inner_text()) == warned, state
        whole = saved_page(f"age: 27, bodyRef: true, headless: false, refCover: 'sport', {state}")
        outfit_text = next(t for t in prompts(whole) if "Outfit, the same in every view" in t)
        assert (dress_warn in whole.locator("body").inner_text()) == warned, state
        dress_match, head_match = dress_outfit.search(edit), head_outfit.search(outfit_text)
        assert dress_match and head_match and dress_match.group(1) == head_match.group(1), (state, edit, outfit_text)
        assert "second skin" not in edit and "thin, stretchy" not in edit, state
        assert "pres: 'm'" not in state or ("bust" not in edit and "over the chest" in edit), edit
        assert "fat: 0" not in state or "a lower, wider scoop neckline" in edit, edit
        dressed.close()
        whole.close()

    # "Free retouch" is an operation of its own: it clears a preset's text left as it is (a text the user wrote stays, as
    # checked above) and, empty, copies nothing: the card is disabled and the mobile button opens help.
    free = saved_page("headless: true, bodyRef: true", viewport={"width": 390, "height": 844})
    open_folds(free)
    free.get_by_role("button", name="Combine head and body", exact=True).click()
    open_folds(free)
    free.get_by_role("button", name="Free retouch", exact=True).click()
    saved = free.evaluate(SAVED)
    assert saved.get("sdIterOp") == "free" and not saved.get("sdIter"), saved
    assert not any("Combine these two reference sheets" in t for t in prompts(free))
    expect(free.get_by_role("button", name="Copy for Seedream 5.0 Pro").nth(2)).to_be_disabled()
    mobile_retouch = free.locator("div.fixed button", has_text=re.compile(r"^Retouch$"))
    expect(mobile_retouch).to_be_enabled()
    mobile_retouch.click()
    expect(free.get_by_role("status")).to_contain_text("Choose or write a retouch in card 3.")
    assert free.evaluate("window.writes.length") == 0
    assert free.locator("#sd-card-iter details").filter(has=free.locator("summary", has_text="Choose the retouch")).evaluate("d => d.open")
    free.locator("#sd-iter").fill("make the backdrop darker")
    free.locator("#sd-iter").fill("")
    assert free.evaluate(f"{SAVED}.sdIterOp") == "free"
    free.close()
    # the text a preset put in the box is cleared even after a setting has changed that preset's wording
    stale = saved_page("headless: true, bodyRef: true, pres: 'f', chest: 2.5")
    open_folds(stale)
    stale.get_by_role("button", name="Dress for assembly", exact=True).click()
    picked = stale.evaluate(f"{SAVED}.sdIter")
    stale.get_by_role("tab", name=re.compile(r"^Body")).click()
    stale.get_by_role("slider", name="Bust", exact=True).press("ArrowRight")
    open_folds(stale)
    stale.get_by_role("button", name="Free retouch", exact=True).click()
    saved = stale.evaluate(SAVED)
    assert saved.get("sdIterOp") == "free" and not saved.get("sdIter"), saved
    open_folds(stale)
    stale.get_by_role("button", name="Dress for assembly", exact=True).click()
    assert stale.evaluate(f"{SAVED}.sdIter") != picked, "the bust change must change the Dress text"
    stale.close()

    # A body copy before any head copy says that the head prompt was not copied yet.
    first = saved_page("headless: false, bodyRef: true")
    first.get_by_role("button", name="Copy for Seedream 5.0 Pro").nth(1).click()
    first.wait_for_function("window.writes.length === 1")
    first.evaluate("() => window.writes[0]()")
    expect(first.get_by_text(re.compile(r"^Copied\. You have not copied the head prompt yet"))).to_be_visible()
    first.close()

    # Arms at "Marqués" are "not bulky" only up to "Athlétique"; lettering asked in the marks field (English, or French
    # "écrit") is allowed on both models while captions stay forbidden; marks without lettering keep "No text".
    for muscle, lean in ((4, False), (2, True)):
        arms = saved_page(f"pres: 'm', fat: 0, muscle: {muscle}, defArms: 'strong', biceps: 'auto'")
        body = next(t for t in prompts(arms) if "tendon visible" in t)
        assert ("tendon visible, not bulky" in body) == lean, (muscle, body)
        arms.close()
    for model in ("seedream", "gpt"):
        for marks, lettering in (("a tattoo reading HELLO on the left forearm", True), ("tatouage écrit HELLO sur l'avant-bras", True),
                                 ("freckles on the nose", False)):
            mark = saved_page(f"model: '{model}', pres: 'f', age: 30, marks: \"{marks}\"")
            head, body = prompts(mark)[:2]
            for text in (head, body):
                assert ("the only lettering is the one the marks above describe" in text) == lettering, (model, marks, text[-300:])
                assert ("No text" in text) != lettering, (model, marks, text[-300:])
                assert not lettering or "HELLO" in text, (model, marks, text[-300:])
            mark.close()
    # on GPT with a source photo whose clothing is kept, the clothing's own logos and prints stay allowed too
    photo = saved_page("model: 'gpt', pres: 'f', age: 30, photo: true, marks: 'a tattoo reading HELLO on the left forearm'")
    for text in prompts(photo)[:2]:
        assert "HELLO" in text and "No text" not in text, text[-300:]
        assert ("the only lettering is the one the marks above describe, besides any logo or print on the clothing taken from"
                " the photo.") in text, text[-300:]
    photo.close()
    # GPT audit of v1.14.1 (F02): on a headless body sheet a mark is left out only when it sits on the face or is worn on it; a face
    # word used as a motif, or a body mark joined by "and" to a face mark, stays; the head sheet keeps every mark as typed
    for model in ("seedream", "gpt"):
        for marks, kept, gone in (("small eye tattoo on the left forearm", ["small eye tattoo on the left forearm"], []),
                                  ("a scar on the left cheek and a dragon tattoo on the right forearm",
                                   ["a dragon tattoo on the right forearm"], ["left cheek"]),
                                  ("wears prescription glasses; a mole under the left eye, a scar on the right knee",
                                   ["a scar on the right knee"], ["glasses", "left eye"]),
                                  # PR #93 review (Codex): a face trait of its own in an "and" goes, the body mark stays
                                  ("blue eyes and a scar on the right knee", ["a scar on the right knee"], ["blue eyes"]),
                                  ("a tattoo of an eye and a rose on the left forearm",
                                   ["a tattoo of an eye and a rose on the left forearm"], []),
                                  # PR #93 review (Sourcery): a worn item as a tattoo's motif stays; "my" before the face; a shared mark
                                  ("a tattoo of sunglasses on the right forearm", ["a tattoo of sunglasses on the right forearm"], []),
                                  ("a scar near my left eye with a tattoo on my forearm", ["a tattoo on my forearm"], ["left eye"]),
                                  ("a scar on the left cheek and right forearm", ["a scar on the right forearm"], ["cheek"])):
            mark = saved_page(f"model: '{model}', pres: 'f', age: 30, headless: true, marks: \"{marks}\"")
            head, body = prompts(mark)[:2]
            for k in kept:
                assert k in body, (model, marks, k)
            for g in gone:
                assert g not in body, (model, marks, g)
            assert all(w in head for w in marks.replace(";", ",").split(", ")), (model, marks)
            mark.close()

    # "Large" and "Very large" glutes keep their size but lose their profile words with a "Flat" or "Low" glute shape, which the
    # shape's hint says is independent of the volume (both engines).
    profile = re.compile(r"round glutes|projecting far behind|a hand's width behind the line of the shoulder blades|a deep shelf")
    for model in ("gpt", "seedream"):
        for size, shape, shown in ((3, "flat", False), (4, "low", False), (3, "round", True), (4, "auto", True)):
            gl = saved_page(f"model: '{model}', pres: 'f', age: 30, glutes: {size}, glutesShape: '{shape}'")
            body = next(t for t in prompts(gl) if "standing" in t)
            assert bool(profile.search(body)) == shown, (model, size, shape, profile.findall(body))
            assert ("very large" if 3 == size else "extremely large") in body, (model, size, shape)
            gl.close()
    assert not errors, errors

    # Bust morphology: "Tuberous" (no wide-base words), "Low" placement (with every shape but "Drooping", which its click
    # unticks), "Bust veins", both engines.
    wide = re.compile(r"wide base|covering most of the|fills the whole width of the chest")
    for model in ("gpt", "seedream"):
        for chest in (2, 3, 4):
            bm = saved_page(f"model: '{model}', pres: 'f', age: 30, headless: true, chest: {chest}, bustShape: 'tuberous'")
            body = next(t for t in prompts(bm) if "standing" in t)
            assert "tuberous" in body and "a narrow, constricted base" in body and not wide.search(body), (model, chest, wide.findall(body))
            bm.close()
        for shape, said in (("round", True), ("pear", True), ("low", False)):
            bm = saved_page(f"model: '{model}', pres: 'f', age: 30, headless: true, chest: 3, bustShape: '{shape}', bustHigh: 'lowset'")
            body = next(t for t in prompts(bm) if "standing" in t)
            assert ("set low on the chest: the fullest point near the bottom of the ribcage" in body) == said, (model, shape)
            bm.close()
        bm = saved_page(f"model: '{model}', pres: 'f', age: 30, headless: true, chest: 1, bustVeins: 'visible'")
        body = next(t for t in prompts(bm) if "standing" in t)
        assert "bluish veins clearly visible under the skin of the upper chest and the upper bust" in body, model
        bm.close()
    bm = saved_page("pres: 'f', age: 30, chest: 3")
    bm.get_by_role("tab", name=re.compile(r"^Body")).click()
    open_folds(bm)
    bust = bm.locator("#sd-bust")
    for name in ("Tuberous", "Low"):
        expect(bust.get_by_role("checkbox", name=name, exact=True)).to_have_count(1)
    bust.get_by_role("checkbox", name="Low", exact=True).click()
    bust.get_by_role("checkbox", name="Drooping", exact=True).click()
    assert bm.evaluate(f"[{SAVED}.bustShape, {SAVED}.bustHigh]") == ["low", "auto"]
    bust.get_by_role("checkbox", name="Low", exact=True).click()
    assert bm.evaluate(f"[{SAVED}.bustShape, {SAVED}.bustHigh]") == ["auto", "lowset"]
    bust.get_by_role("checkbox", name="Tuberous", exact=True).click()
    assert bm.evaluate(f"[{SAVED}.bustShape, {SAVED}.bustHigh]") == ["tuberous", "lowset"]
    expect(bust.get_by_role("checkbox", name="Auto (age)", exact=True)).not_to_be_checked()
    expect(bm.get_by_text("Bust veins", exact=True)).to_have_count(1)
    bm.close()
    assert not errors, errors

    # "3D agent" (v158): its prompt follows the interface language, the French one as v158 wrote it.
    agent = saved_page("pres: 'f', age: 26, chest: 2.5, bustShape: 'round', bodyRef: true, refCover: 'tanga', headless: true")
    agent.get_by_role("tab", name=re.compile(r"^Body")).click()
    a3d = "() => (document.querySelector('#sd-a3d textarea') || {}).value || ''"
    text = agent.evaluate(a3d)
    assert text.startswith("Adult female 3D character (26 years old) for a video game. It currently wears "), text[:120]
    # owner: "titre et contexte ça sert à rien": no title, no CONTEXT heading, in either agent prompt
    assert not re.search(r"^# |^## CONTEXT", text, re.M) and "\n## INPUTS\n" in text, text[:200]
    for want in ("## INPUTS", "- TOP_TYPE = SOFT_TRIANGLE (", "- PTOSIS_GRADE = NONE (", "Shape key \"bare_rest\" on the body; at 1.0, V1 to V10 OK"):
        assert want in text, (want, text[:400])
    assert not re.search(r"[àâçéèêëîïôùûüœ«»]|\b(TYPE_DE_HAUT|COQUES_|AUCUNE|nu_relache|À VALIDER)\b", text), re.findall(r"[àâçéèêëîïôùûüœ«»]", text)[:5]
    set_lang(agent, "Français", "fr")
    text = agent.evaluate(a3d)
    assert text.startswith("Personnage 3D féminin adulte (26 ans) pour un jeu vidéo. Il porte ") and "- TYPE_DE_HAUT = TRIANGLE_SOUPLE (" in text, text[:200]
    assert not re.search(r"^# |^## CONTEXTE", text, re.M), text[:200]
    set_lang(agent, "English", "en")
    agent.close()
    assert not errors, errors

    # "3D agent" (v158) for an adult woman with a bust, never a man or a woman under 21. Its "Nipples" and "Areolas" choices: on
    # Auto the prompt keeps both out of scope; a type set by hand gives its sourced target, its own shape key and check V11.
    A3D = "() => (document.querySelector('#sd-a3d textarea') || {}).value || ''"
    agent_state = "pres: 'f', age: 26, chest: 2.5, bustShape: 'round', bodyRef: true, refCover: 'tanga', headless: true, height: 160"
    for state, shown in ((agent_state, True), ("pres: 'm', age: 26, chest: 2", False), ("pres: 'f', age: 20, chest: 2.5", False)):
        pg = saved_page(state)
        pg.get_by_role("tab", name=re.compile(r"^Body")).click()
        assert (pg.locator("#sd-a3d").count() == 1) == shown, state
        pg.close()
    agent = saved_page(agent_state)
    agent.get_by_role("tab", name=re.compile(r"^Body")).click()
    agent.locator("#sd-a3d summary").click()
    text = agent.evaluate(A3D)
    assert "6. Out of scope: textures and UVs, areolas and nipples, jiggle, rig" in text and "- NIPPLE =" not in text, text[-600:]
    assert "V1 to V10 OK" in text and "V11" not in text
    # every choice of the panel has its tooltip; the grades say where the nipple sits against the fold under the breast
    assert agent.evaluate("() => [...document.querySelectorAll('#sd-a3d [data-a3d]')].every((b) => b.title)")
    assert agent.get_by_role("button", name="II", exact=True).get_attribute("title") == (
        "Moderate sag: the nipple below the fold, but not the lowest point of the breast.")
    assert "Zhong 2023" in agent.get_by_role("button", name="Thick cups", exact=True).get_attribute("title")
    assert agent.get_by_text("Ptosis grade (how far the bust sags)", exact=True).count() == 1
    projecting = agent.get_by_role("button", name="Projecting", exact=True)
    assert projecting.get_attribute("title") == "About 9 mm high above the areola."
    assert agent.get_by_role("button", name="Big", exact=True).get_attribute("title") == (
        "About 41 mm across: the area is marked for the texture, the mesh does not move for it.")
    projecting.click()
    agent.get_by_role("button", name="Big", exact=True).click()
    assert agent.evaluate(f"[{SAVED}.a3dNip, {SAVED}.a3dAre]") == ["SAILLANT", "GRANDE"]
    text = agent.evaluate(A3D)
    for want in ("\n- NIPPLE = PROJECTING\n", "\n- AREOLA = LARGE\n", "\n- CHARACTER_HEIGHT = 160 cm\n", "areola LARGE: D_ar = 41 mm",
                 "nipple PROJECTING: p = 9 mm", "d = 10 mm", "multiply them by H / 1600.", "Shape keys \"bare_rest\" and \"nipples\"",
                 "   - V11: ", "V1 to V11 OK or FAILED", "(Lee et al. 2008: 30.93 ± 10.07 mm, mean plus one SD; Sanuki et al. 2009: 40 mm)",
                 "p = 9 mm (the mean of Sanuki et al. 2009)",
                 "(the areola's color and grain included)",
                 "Names \"nipples\", \"areola_L\" or \"areola_R\" already taken (shape key or vertex group): stop and ask, rename nothing.",
                 "; the top hidden (hide_viewport, hide_render), not deleted; the bottom unchanged."):
        assert want in text, (want, text[-800:])
    assert "swimsuit hidden" not in text, text  # step 1 once hid the whole swimsuit, the bottom with it
    assert not re.search(r"[àâçéèêëîïôùûüœ«»]|\b(MAMELON|AREOLE|SAILLANT|GRANDE|mamelons|À VALIDER)\b", text), text[-800:]
    # an image model given this text redrew the bottom (owner: "il ne faut pas que le prompt change le tanga"): only the top goes
    keep = " Only the top is removed: the bottom keeps exactly its cut, color and fabric, and everything else stays as it is."
    assert keep in text.split("\n")[0], text.split("\n")[0]

    # the context line says the choices in plain words, early enough for an image model that reads the start (600 words for Seedream)
    def context(text, want):
        line = text.split("\n")[0]
        assert line.endswith(want) and len(text[:text.index(want)].split()) < 600, (want, line)
        assert not re.search(r"\b(AUTO|PLAT|MOYENN?E?|SAILLANT|OMBILIQUE|PETITE|GRANDE|PLATE|PLATEAU|HERNIEE|VISIBLES|FLAT|AVERAGE|PROJECTING"
                             r"|UMBILICATED|SMALL|LARGE|FLUSH|DOMED|VISIBLE)\b", line), line

    context(text, " Nipples and areolas: projecting nipples, about 9 mm high above the areola; big areolas, about 41 mm across.")
    set_lang(agent, "Français", "fr")
    text = agent.evaluate(A3D)
    context(text, " Mamelons et aréoles : mamelons saillants, environ 9 mm de haut au-dessus de l'aréole ;"
            " grandes aréoles, environ 41 mm de diamètre.")
    for want in ("\n- MAMELON = SAILLANT\n", "\n- AREOLE = GRANDE\n", "\n- TAILLE_PERSONNAGE = 160 cm\n", "aréole GRANDE : D_ar = 41 mm",
                 "mamelon SAILLANT : p = 9 mm", "d = 10 mm", "multiplie-les par H / 1600.", "Shape keys \"nu_relache\" et \"mamelons\"",
                 "   - V11 : ", "V1 à V11 OK ou KO", "(Lee et al. 2008 : 30,93 ± 10,07 mm, moyenne plus un écart-type ; Sanuki et al. 2009 : 40 mm)",
                 "p = 9 mm (moyenne de Sanuki et al. 2009)",
                 "(couleur et grain de l'aréole compris)",
                 "Noms \"mamelons\", \"areole_G\" ou \"areole_D\" déjà pris (shape key ou vertex group) : arrête-toi et demande, ne renomme rien."):
        assert want in text, (want, text[-800:])
    set_lang(agent, "English", "en")
    agent.locator("[data-a3d='a3dNip:PLAT']").click()
    assert "nipple FLAT: p = 2 mm (Demiröz et al. 2021: 4.0 ± 1.8 mm, minus one SD)" in agent.evaluate(A3D)
    agent.get_by_role("button", name="Umbilicated", exact=True).click()
    areola_auto = agent.locator("[data-a3d='a3dAre:auto']")
    assert areola_auto.inner_text() == "Auto (mesh)"
    areola_auto.click()
    text = agent.evaluate(A3D)
    assert "nipple UMBILICATED: p < 0" in text and "- AREOLA = AUTO (" in text and "d = 10 mm" not in text and "D_ar = 41 mm" not in text and "D_ar = its diameter" in text, text[-800:]
    # "Areola relief" and "Montgomery tubercles": geometry in the "nipples" shape key, their inputs and check
    agent.locator("[data-a3d='a3dRel:HERNIEE']").click()
    agent.locator("[data-a3d='a3dTub:VISIBLES']").click()
    assert agent.evaluate(f"[{SAVED}.a3dRel, {SAVED}.a3dTub]") == ["HERNIEE", "VISIBLES"]
    text = agent.evaluate(A3D)
    context(text, " Nipples and areolas: umbilicated nipples, drawn into a dip at the centre of the areola;"
            " areola size unchanged; puffy areolas: each whole areola forms a small, soft, rounded cone that extends the tip of the breast;"
            " in profile the tip has two steps, the curve of the breast then the cone of the areola, the nipple on top; at its base a slight"
            " constriction that blends into the skin, with no sharp edge or ring; the same skin and grain as the breast;"
            " small round bumps (Montgomery tubercles) visible on the areolas.")
    for want in ("\n- AREOLA_RELIEF = DOMED\n", "\n- TUBERCLES = VISIBLE\n", "areola DOMED: h_ar > 0, the areola domed, a constricting groove at its base",
                 "tubercles VISIBLE: small round bumps on the areola",
                 "h_ar = the distance from the areola plane to that of the skin between 1.0 and 1.3 × D_ar / 2 from C, positive forward",
                 "p = the signed distance from the plane to the bottom of a central dip", "96.23% of inverted nipples, Park et al. 1999",
                 "h_ar > 0, a groove at the edge of the areola", "Shape keys \"bare_rest\" and \"nipples\""):
        assert want in text, (want, text[-800:])
    # the step that builds the geometry names both operations (the nipple is the umbilicated one set above)
    step_m = next(x for x in text.split("\n") if x.startswith("   - M (nipples and areolas)"))
    assert "the areola domed, a groove at its base" in step_m and "small round bumps on the areola" in step_m, step_m
    # with the nipple on Auto, its vertices are kept and checked
    agent.locator("[data-a3d='a3dNip:auto']").click()
    text = agent.evaluate(A3D)
    step_m = next(x for x in text.split("\n") if x.startswith("   - M (nipples and areolas)"))
    assert "the mesh's nipple kept: its vertices (the local bump around C) do not move" in step_m, step_m
    assert "NIPPLE = AUTO: in \"nipples\", nipple vertices moved by 1e-6 scene unit at most" in text, text[-800:]
    agent.locator("[data-a3d='a3dRel:PLATE']").click()
    text = agent.evaluate(A3D)
    assert "on 8 radial sections through C, between 0.8 and 1.2 × D_ar / 2 from C" in text and "(no step or ridge)" in text, text[-800:]
    agent.locator("[data-a3d='a3dRel:HERNIEE']").click()
    # owner (2026-11-24, a photo: a pale areola, its edge blending in, not a perfect circle): tint, edge and outline, Auto by default;
    # the image model reads them in the context line, the agent draws edge and outline in the areola mask; back on Auto, nothing changes
    before = agent.evaluate(A3D)
    for k in ("a3dTint:PALE", "a3dEdge:FONDU", "a3dOut:IRREG"):
        agent.locator(f"[data-a3d='{k}']").click()
    assert agent.evaluate(f"[{SAVED}.a3dTint, {SAVED}.a3dEdge, {SAVED}.a3dOut]") == ["PALE", "FONDU", "IRREG"]
    text = agent.evaluate(A3D)
    assert ("visible on the areolas; pale areolas, almost skin-coloured; blended edge, no ring; not round: slightly oval,"
            " nipple off-centre, the two different.\n") in text, text[:1200]
    for want in ("mask areola_L, areola_R: ellipse 0.85, wavy edge, off-centre, L ≠ R, weight 1→0 from 0.85 to 1.15 r", "mask true, L ≠ R"):
        assert want in text, (want, text[-900:])
    for k in ("a3dTint:auto", "a3dEdge:auto", "a3dOut:auto"):
        agent.locator(f"[data-a3d='{k}']").click()
    assert agent.evaluate(A3D) == before
    # a setting left on Auto keeps the mesh's own outline or edge (areola size on Auto); a size set asks a disc, weight 1 inside
    for k, want in (("a3dEdge:FONDU", "mask areola_L, areola_R: the mesh's outline, weight 1→0 from 0.85 to 1.15 r"),
                    ("a3dEdge:auto", None),
                    ("a3dOut:IRREG", "mask areola_L, areola_R: ellipse 0.85, wavy edge, off-centre, L ≠ R, the mesh's edge"),
                    ("a3dOut:auto", None),
                    ("a3dAre:GRANDE", None),
                    ("a3dEdge:NET", "mask areola_L, areola_R: a D_ar disc centred on C, weight 1 inside, 0 outside"),
                    ("a3dEdge:auto", None),
                    ("a3dAre:auto", None),
                    ("a3dRel:auto", None),
                    ("a3dTub:auto", None),
                    ("a3dTint:PALE", "   - V11: per side: the areolas' mesh unchanged."),
                    ("a3dTint:auto", None),
                    ("a3dRel:HERNIEE", None),
                    ("a3dTub:VISIBLES", None)):
        agent.locator(f"[data-a3d='{k}']").click()
        if want:
            text = agent.evaluate(A3D)
            assert want in text and "Names  already" not in text, (k, text[-900:])
    assert agent.evaluate(A3D) == before
    set_lang(agent, "Français", "fr")
    text = agent.evaluate(A3D)
    for want in ("\n- RELIEF_AREOLE = HERNIEE\n", "\n- TUBERCULES = VISIBLES\n", "aréole HERNIEE : h_ar > 0", "tubercules VISIBLES : petites bosses arrondies"):
        assert want in text, (want, text[-800:])
    context(text, " Mamelons et aréoles : mamelons inchangés ; taille des aréoles inchangée ;"
            " aréoles bombées (puffy areolas) : chaque aréole entière forme un petit cône arrondi et souple qui prolonge la pointe du sein ;"
            " de profil, la pointe a deux étages, la courbe du sein puis le cône de l'aréole, le mamelon au sommet ; à sa base, un léger"
            " étranglement qui se fond dans la peau, sans arête ni anneau ; même peau et même grain que le sein ;"
            " petites bosses arrondies (tubercules de Montgomery) visibles sur les aréoles.")
    set_lang(agent, "English", "en")
    # every label and tooltip of the panel in both languages (the rest of the page is swept elsewhere)
    panel = "() => [...document.querySelectorAll('#sd-a3d summary, #sd-a3d p, #sd-a3d button')].map((n) => [n.textContent.trim(), n.title])"
    en = agent.evaluate(panel)
    set_lang(agent, "Français", "fr")
    fr = agent.evaluate(panel)
    set_lang(agent, "English", "en")
    same = [a for pair in zip(en, fr) for a, b in zip(*pair) if a == b and re.search(r"[A-Za-zÀ-ÿ]{3,}", a)
            and a not in SAME_IN_BOTH and not NEUTRAL.match(a)]
    assert len(en) == len(fr) and not same, same
    agent.close()
    assert not errors, errors

    # The agent prompt fits the 10,000 characters of an image tool's prompt box (owner: "Cannot exceed 10000 characters"), counting
    # each line break twice in case the box counts it as CRLF, on the longest settings, in both languages.
    longest = ("pres: 'x', age: 26, fat: 1, chest: 3, bodyRef: true, refCover: 'tanga', headless: true, height: 160, bustShape: 'slender',"
               " bustHigh: 'vhigh', bustWide: 'out', bustAsym: 'yes', bustSkin: 'loose', a3dNip: 'OMBILIQUE', a3dAre: 'GRANDE',"
               " a3dRel: 'HERNIEE', a3dTub: 'VISIBLES', a3dTint: 'PALE', a3dEdge: 'FONDU', a3dOut: 'IRREG'")
    for extra in ("a3dTop: 'HAUT_AJUSTE'", "a3dTop: 'UNE_PIECE_AJUSTEE', a3dGrade: 'III'", "a3dTop: 'COQUES_FINES', chest: 2",
                  "a3dNip: 'MOYEN', a3dAre: 'PETITE', a3dRel: 'PLATEAU'", "a3dNip: 'SAILLANT', a3dRel: 'PLATE', bustShape: 'conical'"):
        pg = saved_page(longest + ", " + extra)
        pg.get_by_role("tab", name=re.compile(r"^Body")).click()
        for label, code in (("Français", "fr"), ("English", "en")):
            set_lang(pg, label, code)
            text = pg.evaluate(A3D)
            assert text.startswith(("Personnage 3D ", "Adult ")) and len(text) + text.count("\n") <= 10000, (extra, code, len(text))
            # a one-piece has no separate bottom to keep; the sentence is in the language picked, never in the other one
            here, other = ("Only the top is removed:", "Seul le haut est retiré :")[:: 1 if code == "en" else -1]
            assert (here in text) != ("UNE_PIECE" in extra) and other not in text, (extra, code)
        pg.close()
    assert not errors, errors

    # "3D agent: glutes" (owner, 2026-10-28: "pour éviter que les fesses restent en l'air", "si elles doivent descendre parce qu'elles sont
    # grosses elles descendent, si elles ne bougent pas parce qu'elles sont musclées elles ne bougent pas"): gated as the bust's panel, the
    # bottom read from the outfit, the natural ptosis grade from the glute settings, only ever lowered to, the context line in plain words.
    A3G = "() => (document.querySelector('#sd-a3g textarea') || {}).value || ''"
    glute_state = ("pres: 'f', age: 26, fat: 1, chest: 2.5, bodyRef: true, refCover: 'tanga', headless: true, height: 160, glutesShape: 'auto',"
                   " gluteMus: 0, glutes: 2")
    for state, shown in ((glute_state, True), ("pres: 'x', age: 30", True), ("pres: 'm', age: 26", False), ("pres: 'f', age: 20", False)):
        pg = saved_page(state)
        pg.get_by_role("tab", name=re.compile(r"^Body")).click()
        assert (pg.locator("#sd-a3g").count() == 1) == shown, state
        pg.close()
    for extra, grade in (("", "0"), ("glutes: 3", "1"), ("glutes: 3, gluteMus: 2", "0"), ("fatGlutes: 3", "2"), ("fatGlutes: 4, gluteMus: 3", "2"),
                         ("glutesShape: 'low'", "2"), ("glutesDef: ['sag']", "4"), ("glutesShape: 'high', fatGlutes: 4", "0"), ("fat: 4", "3")):
        pg = saved_page(glute_state + (", " + extra if extra else ""))
        pg.get_by_role("tab", name=re.compile(r"^Body")).click()
        text = pg.evaluate(A3G)
        assert f"\n- GLUTEAL_PTOSIS_GRADE = {grade} (taken from the sheet's glutes)\n" in text, (extra, re.findall(r"GLUTEAL_PTOSIS_GRADE = .*", text))
        pg.close()
    for extra, model, bottom in (("", "seedream", "TANGA_THONG"), ("refCover: 'sport'", "seedream", "FITTED_SHORTS"),
                                 ("refCover: 'onepiece'", "seedream", "ONE_PIECE"), ("", "gpt", "FITTED_SHORTS"),
                                 ("refCover: 'sport'", "gpt", "COMPRESSION_SHORTS")):
        pg = saved_page(glute_state + ", model: '" + model + "'" + (", " + extra if extra else ""))
        pg.get_by_role("tab", name=re.compile(r"^Body")).click()
        text = pg.evaluate(A3G)
        assert f"\n- BOTTOM_TYPE = {bottom} (read from the sheet)\n" in text, (extra, model, re.findall(r"BOTTOM_TYPE = .*", text))
        # an image model given this text as an edit prompt keeps the top; a one-piece starts from the bust prompt's result; the context is
        # its first paragraph, two lines since the owner's edit (2026-11-23)
        keep = "Only the bottom is removed: the top keeps exactly its cut, color and fabric, and everything else stays as it is."
        assert (keep in text.split("\n\n")[0]) == (bottom != "ONE_PIECE"), (extra, model, text.split("\n\n")[0])
        assert (bottom == "ONE_PIECE") == ("Start from the result of the bust prompt" in text), (extra, model)
        pg.close()
    agent = saved_page(glute_state)
    agent.get_by_role("tab", name=re.compile(r"^Body")).click()
    agent.locator("#sd-a3g summary").click()
    text = agent.evaluate(A3G)
    assert text.startswith("Adult female 3D character (26 years old) for a video game. It currently wears a tanga bikini bottom or a thong."), text[:120]
    assert not re.search(r"^# |^## CONTEXT", text, re.M), text[:200]
    for want in ("Character sheet: build: slim; glutes: average.", "   - b. drop: none (grade 0); outside \"edge_band\", nothing moves.",
                 "Gluteal ptosis grades (Gonzalez, Aesthet Plast Surg 2006, 30(3):320-326; definitions from a secondary source, Blaya 2020:"
                 " TO VALIDATE), decided in this order: 4 = ptotic tissue on M; otherwise 3 = the crease past M by more than tol;", "7. Out of scope: the genital area (neither modelled nor changed)", "V1 to V8 OK or FAILED",
                 "Tanga or thong: it neither covers nor carries the mass of the glutes (a mechanical deduction, no published measure)",
                 # review: every landmark measurable, one decision order, no lift, the groups V5 names, H as the owner defined it
                 "H = the height of the body's bounding box in the measuring state (constraint 8); 1 real mm = H / (CHARACTER_HEIGHT × 10)",
                 "no vertex of the area risen by more than tol", "Requested grade: 0. A base at this grade or past it: no drop, do not lift it, report it.",
                 "V5: vertices outside \"glute_region\" and \"edge_band\" (weight 0 in both)", "STOP and report, no global correction",
                 "A required field empty or off the list: stop and ask"):
        assert want in text, (want, text[:1200])
    assert not re.search(r"[àâçéèêëîïôùûüœ«»]|\b(TYPE_DE_BAS|GRADE_PTOSE_FESSIERE|FICHIER_SOURCE|nu_fesses|bande_bord|region_fessiere|À VALIDER"
                         r"|TANGA_STRING|CULOTTE_\w+|SHORT_\w+)\b", text), re.findall(r".{20}[àâçéèêëîïôùûüœ«»]", text)[:5]
    line = text.split("\n\n")[0]
    assert line.endswith(" Glutes: at their current height and in their current shape, with no sag added; the same size, the same skin and"
                         " grain; the marks left by the bottom's edges erased."), line
    assert ("a thong.\nGoal: the version with the bottom removed, at rest, standing, true to THIS character: volume unchanged, the natural"
            " sag its size and muscle tone give it, never lifted." in line), line
    assert len(line.split()) < 600 and not re.search(r"\b[A-Z]{3,}_[A-Z_]+\b", line), line
    # every choice has its tooltip; a grade set by hand is saved, said "by hand", and its drop asked in the steps
    assert agent.evaluate("() => [...document.querySelectorAll('#sd-a3g [data-a3d]')].every((b) => b.title)")
    agent.locator("[data-a3d='a3gGrade:3']").click()
    assert agent.evaluate(f"{SAVED}.a3gGrade") == "3"
    text = agent.evaluate(A3G)
    assert "\n- GLUTEAL_PTOSIS_GRADE = 3 (by hand)\n" in text and "   - b. drop, only if the base is below grade 3: " in text, text[-1500:]
    assert "running past the middle of the back of the thigh" in text.split("\n\n")[0], text.split("\n\n")[0]
    set_lang(agent, "Français", "fr")
    text = agent.evaluate(A3G)
    for want in ("Personnage 3D féminin adulte (26 ans) pour un jeu vidéo. Il porte un bas de maillot tanga ou un string.\nObjectif : version enlever le bas, au repos", "\n- TYPE_DE_BAS = TANGA_STRING (lu sur la planche)\n",
                 "\n- GRADE_PTOSE_FESSIERE = 3 (à la main)\n", "Seul le bas est retiré : le haut garde exactement sa coupe",
                 "shape key \"nu_relache\" reste alors strictement inchangée"):
        assert want in text, (want, text[:1200])
    panel = "() => [...document.querySelectorAll('#sd-a3g summary, #sd-a3g p, #sd-a3g button')].map((n) => [n.textContent.trim(), n.title])"
    fr = agent.evaluate(panel)
    set_lang(agent, "English", "en")
    en = agent.evaluate(panel)
    same = [a for pair in zip(en, fr) for a, b in zip(*pair) if a == b and re.search(r"[A-Za-zÀ-ÿ]{3,}", a)
            and a not in SAME_IN_BOTH and not NEUTRAL.match(a)]
    assert len(en) == len(fr) and not same, same
    agent.close()
    # the longest glute prompts fit the 10,000 characters of an image tool's prompt box, each line break counted twice, in both languages
    for extra in ("glutesDef: ['sag', 'square', 'dips'], glutesShape: 'low', gluteMus: 4, fatGlutes: 4, glutes: 4, a3gBottom: 'SHORT_COMPRESSION'",
                  "a3gBottom: 'CULOTTE_REMBOURREE', a3gGrade: '4', glutesShape: 'shelf', gluteMus: 3, fatGlutes: 2",
                  "a3gBottom: 'UNE_PIECE', glutesDef: ['sag'], fatGlutes: 3, gluteMus: 1"):
        pg = saved_page(glute_state + ", " + extra)
        pg.get_by_role("tab", name=re.compile(r"^Body")).click()
        for label, code in (("Français", "fr"), ("English", "en")):
            set_lang(pg, label, code)
            text = pg.evaluate(A3G)
            assert text.startswith(("Personnage 3D ", "Adult ")) and len(text) + text.count("\n") <= 10000, (extra, code, len(text))
        pg.close()
    assert not errors, errors

    # An engine nobody picked follows the subject live, and a reload keeps it: GPT for a person in 3D, Seedream again in Photo.
    auto = clipboard_page(browser, errors)
    for style, model in (("3D", "gpt"), ("Photo", "seedream")):
        auto.get_by_role("radio", name=style, exact=True).click()
        auto.wait_for_function(f"{SAVED}.model === '{model}'")
        auto.reload()
        assert auto.evaluate(f"{SAVED}.model") == model and not auto.evaluate(f"{SAVED}.modelPick"), style
    assert not errors, errors

    # v110b modes: reuse the same bilingual check for every visible tab and the new tool.
    new_found = {}
    for model in ("gpt", "seedream"):
        for baby in (False, True):
            child = saved_page(f"model: '{model}', child: true, baby: {str(baby).lower()}")
            tabs = child.get_by_role("tab")
            for i in range(tabs.count()):
                tabs.nth(i).click()
                untranslated(child, f"{model} / {'Baby' if baby else 'Child'} / {i}", new_found)
            child.close()
        integ = saved_page(f"model: '{model}', view: 'integ', integLit: true")
        untranslated(integ, f"{model} / Image integration", new_found)
        integ.close()
    assert not new_found, "untranslated: " + repr(new_found)
    assert not errors, errors
    browser.close()

subprocess.run([sys.executable, str(ROOT / "tests/v110b/test_upgrade.py"), str(page_path.resolve())], check=True)
print("smoke test passed")
