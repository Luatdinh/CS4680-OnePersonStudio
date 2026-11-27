# Independent QA review — round 1

**Reviewed:** `runs/demo04/output/team/index.html` (byte-identical to `runs/demo04/evidence/draft-r1.html`, confirmed with `cmp`).
**Against:** `runs/demo04/request.txt`, `roles/reviewer.md`.
**Verdict:** revise (two minor, actionable improvements; no required check fails).

## Automated check

`python3 company.py --run runs/demo04 check team` → **9/9 static checks passed** (shop name; three products and exact prices; care light/watering terms; semantic landmarks and headings; valid internal section link; responsive viewport and styles; labeled required name and email; local-only form and inline script; no obvious remote dependencies).

## Findings by requirement (source inspection)

| Requirement | Result | Evidence |
|---|---|---|
| Single self-contained index.html, no dependencies/remote assets | Met | Inline `<style>` (L8–87) and `<script>` (L271–315); all art is inline SVG; system font stacks only; no `http(s)://`, `<link>`, `src=` or `@import`. Works offline by construction. |
| Hero with shop intro + link to plants | Met | `h1#hero-heading` (L105), intro (L106), CTA `a.button[href="#plants"]` (L107) targets `h2#plants` (L129). |
| Three plant cards with prices and distinct care tips | Met | Snake Plant $24 (L146), Pothos $18 (L173), ZZ Plant $32 (L205); each has Light/Water `<dl>` and a different care tip (dry-through check, trimming vines, drainage/yellow leaves). |
| Useful light/watering guide | Met | `#care` (L213–236): four light levels mapped to the three plants; three watering steps with per-plant soil checks. |
| Contact form: labeled name/email, validates required, explicit local-only confirmation | Met, with Q1 | `label[for=name]`, `label[for=email]` (L244, L249); `required`; JS sets inline errors, `aria-invalid`, focuses first invalid field (L295–304); `role="status"` confirmation says no email sent / not saved (L303); note at L254. Submit button disabled until JS runs, with `<noscript>` fallback (L253, L256, L314). |
| Footer | Met | `<footer>` L260–270 with nav and "fictional plant shop" note. |
| Responsive phone/desktop | Met (source only), with Q2 | Viewport meta; fluid `.wrap`, `clamp()` type; one-column default, 2/3-column grids at `min-width: 48rem` (L80–86); `flex-wrap` on header/footer bars; 44px min targets. |
| Semantic headings, keyboard-accessible controls | Met | One `h1`, `h2` per section, `h3` per card/guide column; skip link (L90); landmarks header/nav/main/footer; native links/inputs/button; visible `:focus-visible` outline (L29). |
| Warm, modern botanical identity | Met | Cream/sage/clay/fern palette, Georgia headings, hand-drawn SVG plants. |
| No invented reviews, real address or business claims | Met | None found; footer states the shop is fictional. |

## Issues

### Q1 (minor) — Email validation accepts addresses with no domain suffix
- **Evidence:** `validate()` (L278–284) relies only on `field.validity.typeMismatch` for `type="email"`. The HTML email grammar treats `sam@gmail` or `you@example` (no dot in the domain) as valid, so these pass and the success message "Thanks, …! Your details were checked…" is shown.
- **Impact:** The brief asks the form to validate and confirm. A beginner who drops the `.com` gets a positive confirmation that their details were "checked", which is misleading for the most common email typo.
- **Fix:** After the `typeMismatch` check, also reject values that lack a dot-separated domain, e.g. `else if (field === emailField && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(field.value.trim()))` and reuse the existing message "Please enter a valid email address, like you@example.com." Keep the `type="email"` attribute for mobile keyboards.

### Q2 (minor) — Plants-section divider sits flush against the heading text
- **Evidence:** `#plants { border-top: 1px solid #d7ded1; }` (L50) matches the `h2#plants` (L129), not its `<section>` (L128). The h2 has no padding, so the rule is drawn directly on top of the heading glyphs, inside the section's top padding, and only as wide as the heading box. The other section transitions (hero→plants is the only bordered one; `#care` uses a full-bleed background) are not treated this way.
- **Impact:** Visual polish: the line crowds the heading at both widths and reads as a heading underline-over rather than a section separator; inconsistent with the otherwise careful spacing.
- **Fix:** Move the separator to the section, e.g. give L128 `class="wrap plants"` and change L50 to `.plants { border-top: 1px solid #d7ded1; }`, leaving the `id="plants"` on the h2 so the CTA/nav targets are unchanged. Alternatively add `padding-top: 1.5rem` to `#plants`.

## Notes (not blocking)
- `validate()` looks up the error node via `getAttribute('aria-describedby')`; if a hint id is later added to that attribute it will break. Consider a `data-error` attribute.
- `h2[tabindex]:focus` (L29) is not limited to `:focus-visible`, so a programmatic focus on the target heading will show the blue outline for mouse users too; acceptable but worth confirming in a browser.

## Test limitations
- **No browser was available** in this environment (no Chrome/Chromium, no Playwright). All findings above come from source inspection and the static `check` command. I did **not** manually test 390×844 or 1440×900 layouts, the hero CTA scroll/focus, keyboard tab order, the required/malformed/valid form flows, screen-reader announcements, or offline loading in a browser. The Q1 behaviour follows from the HTML email-validation algorithm, not from an observed run.
