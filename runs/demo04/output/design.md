# Fern & Finch design handoff

## Visual system

| Token | Value | Use |
| --- | --- | --- |
| Canvas | `#FBF7EF` | Warm ivory page background |
| Surface | `#FFFDF8` | Cards and form fields |
| Ink | `#223329` | Headings and body copy |
| Muted ink | `#4C6053` | Supporting copy and care labels |
| Fern | `#28513B` | Primary CTA and links |
| Fern hover | `#1F422F` | Primary CTA hover |
| Sage | `#E6EDE0` | Guide and confirmation backgrounds |
| Clay | `#F1DED0` | One plant illustration background |
| Line | `#788675` | Field boundaries and dividers |
| Focus | `#174EA6` | Focus ring on light surfaces |
| Error | `#9A3224` | Field border and error text |

Use Georgia, "Times New Roman", serif for headings and system-ui, -apple-system, "Segoe UI", sans-serif for body and controls. Use a 2.5rem phone and 4rem desktop hero heading with 1.05 line height, 2–2.5rem section headings with 1.15 line height, and 1.25rem card headings. Set body copy at 1rem with 1.55 line height and cap longer prose at 60ch. Use surface-colored text on fern buttons and underline body text links.

Use a 4, 8, 12, 16, 24, 32, 48, 64px spacing scale. Give sections 48px vertical padding on phones and 64px on desktop. Center content in a 1120px max-width container with 16px phone gutters and 32px desktop gutters. Use 16px card padding on phones and 24px on desktop, with 16–24px grid gaps. Give controls at least 44px of height and use 12px card corners. Keep a single column below 768px, then switch to desktop grids.

## Section wireframe

| Section | Phone, including 320px | Desktop, 768px and up |
| --- | --- | --- |
| Header | Shop wordmark above a wrapping row of Plants, Care Guide and Contact links | Wordmark left, anchor links right |
| Hero | Shop introduction and CTA first, then a shallow botanical illustration | Two columns with copy and CTA left and artwork right |
| Plants | Section heading followed by three stacked cards | Three equal-width cards aligned along the top |
| Care guide | Light and watering blocks stacked inside a sage panel | Two equal columns inside the same panel |
| Contact | Intro, name field, email field, submit button and feedback in vertical reading order | Intro left, stacked fields and feedback right |
| Footer | Wordmark and back-to-top link on separate lines | Wordmark left, back-to-top link right |

Use one H1 in the hero and H2s for Plants, Care Guide and Contact. Use H3s for plant names and the two guide topics. Structure the page with header, labeled nav, main and footer landmarks. Use articles for the plant cards. Keep DOM order consistent with the visual order at both widths.

Introduce Fern & Finch as a neighborhood plant shop for beginners. Place the primary “Explore plants” link immediately after the intro and use an ordinary anchor pointing to the Plants heading. Put illustration, name, price and care tip in the same order on each card.

- **Snake plant, $24.** Let the potting mix dry completely between waterings.
- **Pothos, $18.** Water when the top inch of mix feels dry.
- **ZZ plant, $32.** Start in indirect light and let the mix dry completely before watering.

In the guide, explain that bright indirect light means near a bright window with direct rays filtered or avoided. Describe low light as reduced daylight. For watering, tell readers to check the soil by touch, water only when the plant needs it, and let excess water drain from the pot.

## Artwork

Embed a decorative SVG beside the hero copy with broad leaves, curved stems and a simple pot on a warm background. Give each card a distinct silhouette in a roughly 4:3 illustration area. Use upright blades for snake plant, trailing heart-shaped leaves for pothos and upright stems with paired oval leaflets for ZZ plant. Use sage, clay and ivory backdrops with fern foliage. Mark decorative SVGs `aria-hidden="true"` and `focusable="false"`, omit text within the artwork and size it fluidly with a viewBox. Keep all SVG, CSS and JavaScript inside the HTML file.

## Keyboard and form behavior

- Start with a “Skip to main content” link that becomes visible on focus. Tab proceeds through header links, the hero CTA and the contact controls in DOM order. Use native anchors and a native submit button, with Enter activating links and Enter or Space activating the button. Give the Plants heading `tabindex="-1"` so the CTA fragment points to a focusable destination and subsequent Tab continues from that section.
- Apply a 3px blue outline with a 3px offset on `:focus-visible`. Keep it visible outside the control and clear of clipping. Give inline links an underline, including when hovered or focused.
- Provide visible “Name” and “Email” labels linked to their inputs. Mark both as required in text and with `required`. Use `autocomplete="name"` and `type="email" autocomplete="email"` respectively. Keep field instructions and feedback beside the relevant inputs.
- Handle submit locally and prevent navigation. For consistent inline feedback, use `novalidate` and explicitly validate the trimmed name, email presence and email validity in JavaScript. On failure, retain entered values, show a short error below each invalid field, set `aria-invalid="true"` and associate the error via `aria-describedby`. Move focus to the first invalid input so its label and error can be read together. Clear each error and invalid state when corrected. Pair the error-colored border with written guidance such as “Enter your name” or “Enter an email address in the format name@example.com.”
- Place an initially empty `role="status"` region below the submit button. On valid submission, clear errors and update it with “Form completed locally. No email was sent.” The polite live region announces success without moving focus. Style the confirmation with the sage background and ink text. Keep the values on screen and send or store nothing.
