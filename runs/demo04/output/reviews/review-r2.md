# Independent QA review — round 2

**Reviewed:** `runs/demo04/output/team/index.html`, which is byte-identical to `runs/demo04/evidence/draft-r2.html` (confirmed with `cmp`). I compared it with `draft-r1.html`, `review-r1.md`/`.json` and `revisions/developer-r2.md`.
**Verdict:** **pass**

## Automated check

`python3 company.py --run runs/demo04 check team` → **9/9 static checks passed** (same set as round 1, all true).

## Change scope (diff r1 → r2)

Only three edits, all tied to the prior findings:
1. L50: `#plants { border-top … }` → `.plants { border-top … }`
2. L128: `<section class="wrap">` → `<section class="wrap plants">`
3. L282–283: email branch now `field === emailField && (field.validity.typeMismatch || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(field.value.trim()))`

There are no other changes, so markup, copy, styles and behaviour outside these lines are the same as the version reviewed in round 1.

## Prior findings

### Q1 — Email without a dotted domain: **Resolved**
- **Evidence:** In `validate()` (L282–284), an email that fails either `typeMismatch` or the dotted-domain regex now gets "Please enter a valid email address, like you@example.com." in `#email-error` and `aria-invalid="true"`. The submit handler (L295–304) then focuses the first invalid field and returns before setting the confirmation.
- **Regex check (Node, run by me):** `sam@gmail` → false, `you@example` → false, `sam@@x.com` → false, `sam@gmail.com` → true, `" sam@gmail.com "` (trimmed) → true, `a@b.co` → true.
- **Valid path:** When both fields validate, `#form-status` (`role="status"`) is set to "Thanks, <name>! Your details were checked on this page only. No email was sent and your information was not saved." (L303). This is unchanged from r1.
- **Side effect check:** The new `field === emailField` guard means the format check can only fire for the email field, so name validation keeps its required-only behaviour.

### Q2 — Plants divider: **Resolved**
- **Evidence:** The border is now on `section.plants` (L50, L128). The section's `padding-block: 3rem` (4rem ≥ 48rem) places the line above the section's top padding, so it separates the hero from the plants section instead of crowding the heading. Its width matches the `.wrap` content width, the same as the other content.
- **CTA target:** `id="plants"` is still on `h2` (L129, `tabindex="-1"`), and the hero CTA (L107), header nav (L95) and footer nav (L265) still use `href="#plants"`. The section's `aria-labelledby="plants"` still resolves.

## Brief coverage (re-verified on r2 source)

| Requirement | Status |
|---|---|
| Single self-contained HTML/CSS/JS, offline, no remote assets | Met: inline style/script, inline SVG, system fonts, no external URLs |
| Hero with intro and link to plants | Met (L102–127) |
| Snake plant $24, pothos $18, ZZ plant $32 with distinct care tips | Met (L146–208) |
| Useful light/watering guide | Met (L213–236) |
| Labeled name/email form, required validation, explicit local-only confirmation | Met, now including the dotted-domain check |
| Footer | Met (L260–270) |
| Responsive phone/desktop layouts | Met by source: fluid wrap, `clamp()` type, grids switch to columns at 48rem, wrapping bars |
| Semantic headings, keyboard-accessible controls | Met: h1→h2→h3, landmarks, skip link, native controls, `:focus-visible` outline |
| Warm modern botanical identity | Met |
| No invented reviews, real address or business claims | Met: footer states the shop is fictional |

The non-blocking notes from round 1 (error lookup via `aria-describedby`, `h2[tabindex]:focus` outline) remain. They are not brief requirements or prior issues and don't block a pass.

## Limitations
- **No browser was available** (no Chrome/Chromium or Playwright). I did not render the page at 390×844 or 1440×900, click the CTA, tab through the page, submit the live form, or load it offline. The Q2 layout result comes from CSS inspection, not a rendered view.
- The Q1 verification is a Node test of the regex plus code reading of the handler. The developer also reports a simulated-DOM run (developer-r2.md), which I did not repeat.
