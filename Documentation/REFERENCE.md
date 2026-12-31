# Reference

The full spreadsheet format, frame layout tables, text markup, command-line flags, and the non-`render` actions. For the quick-start walkthrough, see the [main README](../README.md).

---

## Contents

1. [Spreadsheet columns](#1-spreadsheet-columns)
   - [Column table](#column-table)
   - [Card keys and filenames](#card-keys-and-filenames)
2. [Card relationships and numbering](#2-card-relationships-and-numbering)
   - [Categories and collector numbers](#categories-and-collector-numbers)
   - [Alternates](#alternates)
   - [Backsides](#backsides)
   - [Spellbooks](#spellbooks)
   - [Multi-set cards](#multi-set-cards)
   - [Art fallback](#art-fallback)
3. [The Frame(s) column in depth](#3-the-frames-column-in-depth)
   - [Masks](#masks)
   - [`{end}`](#end)
   - [Offsets](#offsets)
   - [Mixed resolutions](#mixed-resolutions)
   - [Shared frames](#shared-frames)
4. [Frame layouts](#4-frame-layouts)
   - [Standard shapes](#standard-shapes)
   - [Showcase layouts](#showcase-layouts)
   - [Dungeon layouts](#dungeon-layouts)
   - [Modifier tokens](#modifier-tokens)
5. [Text markup](#5-text-markup)
   - [Symbols](#symbols)
   - [Formatting tags](#formatting-tags)
   - [Font fallback tags](#font-fallback-tags)
   - [Directives and control tags](#directives-and-control-tags)
6. [Command-line options](#6-command-line-options)
7. [settings.json](#7-settingsjson)
8. [Google Sheets setup](#8-google-sheets-setup)
9. [Other actions](#9-other-actions)
   - [tile](#tile)
   - [art-extract](#art-extract)
   - [art-audit](#art-audit)

---

## 1. Spreadsheet columns

### Column table

| Column | Meaning |
|---|---|
| **Title** | Card name. Also the basis for the output filename and the art filename. |
| **Mana Cost** | Symbol tokens, e.g. `{2}{W}{U}`. Multi-line for layouts with more than one cost ([§4](#4-frame-layouts)). |
| **Rules Text** | Body text with markup ([§5](#5-text-markup)). `{end}` separates sections on sectioned layouts. |
| **Supertype(s)** | e.g. `Legendary`, `Snow`. |
| **Type(s)** | e.g. `Creature`, `Instant`. |
| **Subtype(s)** | e.g. `Human Wizard`. Joined to the types with an em dash. |
| **Power/Toughness** | `3/4`, or a planeswalker's starting loyalty. `*` renders as ★. |
| **Frame(s)** | Newline-separated frame paths ([§3](#3-the-frames-column-in-depth)). |
| **Frame Layout** | Layout name plus optional modifier tokens ([§4](#4-frame-layouts)). |
| **Rarity** | `common`, `uncommon`, `rare`, `mythic`, `land`, `lato`, `token`. Picks the set symbol and the footer initial (see `RARITY_TO_INITIAL` in `src/constants.py`). |
| **Watermark** | Filename (no extension) under `images/collector_info/watermarks/`. On layouts with several watermarks (Split, Fuse, Room, Chat), one entry goes on every watermark; separate entries with `{end}` to give each its own, with `{skip}` for none (e.g. `duck{end}{skip}`). |
| **Watermark Color(s)** | One or two lines naming colors, e.g. `red`, `gold`, `artifact`. Two colors split left/right. The full list is `WATERMARK_COLORS` in `src/constants.py`. On layouts with several watermarks, one entry colors every watermark; separate entries with `{end}` to color each separately, with `{skip}` for the default. |
| **Category** | Grouping for collector numbering and tile sheets ([§2](#categories-and-collector-numbers)). `{skip}` means "parse but never render". |
| **Creation Date** | `MM/DD/YYYY`. Used for sorting and date filtering. |
| **Set** | Output folder and art folder. Multi-line = one copy per set ([§2](#multi-set-cards)). |
| **Language** | Free text, shown in the footer. |
| **Artist** | Free text, shown in the footer with a brush icon. |
| **Add Total to Footer?** | `1` to show `007/250` instead of `007`. |
| **Additional Title(s)** | Extra names, used by layouts with more than one name ([§4](#4-frame-layouts)). |
| **Descriptor** | Marks this row as an alternate of another card ([§2](#alternates)). |
| **Orderer** | Integer used by `--sort-by-orderer`. |
| **Transform Hint** | The small grey reverse P/T on transform fronts, or the mana hint on modal fronts. |
| **Transform Frontside** | If set, this row is the *back* of the named card ([§2](#backsides)). |
| **Original** | Explicit card key of the card an alternate is based on ([§2](#alternates)). |
| **Spellbook(s)** | Newline-separated spellbook names ([§2](#spellbooks)). |
| **Overlay(s)** | Newline-separated images under `images/art/overlay/` drawn above everything (e.g. `foil`). |

Several of these are read line-by-line or split on `{end}` depending on the layout, see [Multi-line cells](../README.md#multi-line-cells) in the main README and the table in [§4](#4-frame-layouts).

### Card keys and filenames

Internally a card is identified by `Title - Descriptor - Spellbook` with all `{...}` markup stripped. That's what art files, **Original**, and **Transform Frontside** match on. **Additional Title(s)** is not part of the key, so two rows with the same Title are the same card unless a **Descriptor** sets them apart (e.g. several backsides that share their front's title); if two rows end up with the same key, the later one replaces the earlier and a warning is logged. For filenames, characters illegal on Windows are escaped (`:` → `{C}`, `/` → `{FS}`, and so on; see `cardname_to_filename` in `src/utils.py`).

## 2. Card relationships and numbering

### Categories and collector numbers

**Category** is a free-text grouping (e.g. `regular`, `token`, `basic land`). Collector numbers in the footer are assigned per (set, category), counting up in sort order, so `--sort-by-date` / `--sort-by-orderer` change the numbering, and re-sorting your sheet re-numbers your cards. Categories are also how the `tile` action groups cards onto sheets ([§9](#tile)). A category of `{skip}` parses the card but never renders it.

### Alternates

A row with a **Descriptor** (or an **Original**) is an alternate version of another card. Blank cells are filled from the original's row, except Set, Artist, Overlay(s), Transform Frontside, Category, and Spellbook(s). Its key and filename become `Title - Descriptor`. Without an **Original**, the original is the row whose key is just the alternate's Title; use **Original** when that's not the row it should copy from (e.g. an alternate of a backside that shares its front's title). An alternate with no art file of its own uses its original's art ([§2](#art-fallback)).

### Backsides

A row with **Transform Frontside** set is attached to that card and rendered with it, never on its own. It shares its front's collector number and, wherever its own cells are blank, inherits the front's Category, Rarity, Creation Date, Language, and Spellbook(s). A backside with no art file of its own uses its front's art ([§2](#art-fallback)).

### Spellbooks

Each name in **Spellbook(s)** produces a clone with its own `SB:<name>` footer line and its own numbering within that spellbook. `--no-spellbooks` suppresses them; `--spellbooks X` keeps *only* the copies for X.

### Multi-set cards

A multi-line **Set** produces one clone per set, each numbered within its own set. Art and set symbols fall back to the card's other sets when missing.

### Art fallback

A card looks for `images/art/<Set>/<card key>.png` in its own set, then in its other sets. If it has no art in any of them, it borrows art in this order: an alternate's original, then a backside's front, each followed by that card's own fallbacks (so an alternate of a backside ends up at the front's art if neither has its own). This means an alternate or backside only needs an art file when its art differs. `art-audit` doesn't report cards that borrow art as missing.

## 3. The Frame(s) column in depth

One path per line, relative to `images/frames/`, no `.png`, drawn bottom-to-top.

### Masks

Any path containing `mask/` isn't drawn. It's held and multiplied into the alpha of the *next* non-mask frame. Several masks in a row stack. This is how two-color frames work:

```
regular/mask/left
regular/red
regular/mask/right
regular/blue
regular/power_toughness/multicolor
```

### `{end}`

A line that is exactly `{end}` makes every following frame render *above* the text instead of below it.

### Offsets

Append `{offset:(x, y)}` to a line (before or after the path) to shift that frame. Ignored on mask lines.

### Mixed resolutions

Frames were authored at different sizes over the years. The generator knows each directory's native size and rescales per layer, so mixing e.g. a 2010×2814 crown over a 1500×2100 token frame just works.

### Shared frames

Some layouts use exactly the same frames as another. Those can be written under the layout's own name even though the files live in the other folder:

| Path | Files are in |
|---|---|
| `case/…` | `class/…` |

So `case/enchantment/green` draws `images/frames/class/enchantment/green.png`. Either path works. The list is `FRAME_DIRECTORY_ALIASES` in `src/constants.py`.

## 4. Frame layouts

The Frame Layout cell is case-insensitive. Anything unrecognised falls back to **Regular**. The authoritative mapping is `layout_to_subclass` in `src/main.py`.

In the **Multi-line cells** column, `⏎` means the cell is read line by line and `{end}` means Rules Text is split into sections ([Multi-line cells](../README.md#multi-line-cells) in the main README). Cells not listed take a single value.

### Standard shapes

| Frame Layout | Multi-line cells | Notes |
|---|---|---|
| `Regular` | — | The standard M15-style card. |
| `Regular Split Rules Text` | Rules Text: left `{end}` right | Regular, with two side-by-side text columns. |
| `Mutate` | Rules Text: mutate ability `{end}` rest of rules text | Regular, with the rules text box split into a top mutate box and a bottom box. |
| `Transform Frontside` / `Transform Backside` | — | Backside row sets **Transform Frontside** to the front's title. Front's **Transform Hint** is the grey reverse P/T. |
| `Meld Backside Top` / `Middle` / `Bottom` | — | Three landscape cards forming one meld back. |
| `Modal Frontside` / `Modal Backside`, `Short Modal …` | — | **Additional Title(s)** = bottom-left type hint, **Transform Hint** = mana hint. |
| `Split` / `Fuse` | Mana Cost ⏎ · Supertype/Type/Subtype ⏎ · Additional Title(s): second name · Rules Text: left `{end}` right (`{end}` reminder for Fuse) · Watermark / Watermark Color(s): one entry for both, or left `{end}` right | Landscape, two half-cards. A missing second type line is blank. |
| `Token`, `Short Token`, `Tall Token`, `Textless Token` | — | Regular with a centered small-caps title; variants differ in text box height. |
| `Magic 2015 Token`, `Textless Magic 2015 Token` | — | Token / Textless Token text layout with a gold title, for the bordered M15-era frames in `token/magic_2015/`. |
| `Old Token` | — | Original bordered token (`old/token/`): white drop-shadowed title and type, rules text on the parchment scroll, centered artist credit. |
| `Unglued Token` | — | Oval-art token (`showcase/token/unglued/`). Only P/T, set symbol (bottom left), and artist credit are drawn; Title, Type, and Rules Text are ignored. |
| `Emblem` | — | Planeswalker emblem (`token/emblem`): token title, with the type line and rules box below the planeswalker symbol. |
| `Jumpstart 2022 Token` | — | Jumpstart 2022 pack front card (`showcase/token/jumpstart_2022`): large centered title, the type cells as a centered small-caps subtitle, and Mana Cost as the pack's colors centered below. No rules text. |
| `Marker Token`, `Initiative Token`, `Monarch Token`, `Day Night Token` | — | Designation/marker cards (`token/marker`, `token/initiative`, `token/monarch/monarch`, `token/day_night`). No type line or mana cost. The title sits in the lower bar (top bar for Day Night) and rules text is white (black for Monarch); Day Night centers its rules text. |
| `Token Transform Frontside` / `Backside`, `Textless Token Transform …` | — | Token styling on the transform layouts. |
| `Planeswalker` | Mana Cost: cost ⏎ ability cost ⏎ … (`+1`, `-3`, `0`) · Rules Text: one section per ability | Ability boxes sized to their text. |
| `Saga` / `Transform Saga` | Rules Text: static text `{end}` chapter I `{end}` chapter II … | Identical consecutive chapters share a box. |
| `Class` | Mana Cost: cost ⏎ level cost ⏎ … · Additional Title(s): level name ⏎ … · Rules Text: one section per level | Level headers drawn between sections. |
| `Case` | Rules Text: ability `{end}` To solve `{end}` Solved | One text box with a dividing line between sections. Uses the Class frames, as `case/…` ([§3](#shared-frames)). |
| `Adventure` / `Omen` / `Prepare` | Mana Cost ⏎ · Supertype/Type/Subtype ⏎ · Additional Title(s): side name · Rules Text: main `{end}` side | Second spell in a side box. |
| `Battle` / `Transform Battle` | — | Landscape; otherwise standard elements. |
| `Room` | Mana Cost ⏎ · Additional Title(s): second door · Rules Text: shared `{end}` left `{end}` right · Watermark / Watermark Color(s): one entry for both, or left `{end}` right | Landscape, two doors plus shared text. |
| `Conspiracy` | — | Regular with a repositioned set symbol. |
| `Edifice` | — | Regular with a white P/T plate (custom type). |
| `Leveler` | Mana Cost: cost ⏎ level range ⏎ level range · Power/Toughness ⏎ ⏎ · Rules Text: three sections | Three tiers, each with its own P/T. |
| `Dungeon`, `Expanded Dungeon Global` / `Local` | Rules Text: one section per room | See [Dungeon layouts](#dungeon-layouts). |

### Showcase layouts

| Frame Layout | Multi-line cells | Notes |
|---|---|---|
| `Transparent` | — | Regular geometry; light/dark text via `white`/`light` tokens. |
| `Full Text` | — | No art; text box fills the card. |
| `Clear Textbox` | — | Regular with white type and rules text. |
| `Crystal` | — | All text white; resized rules text box, title box, set symbol, and P/T box. |
| `Stained Glass` | — | Regular geometry with all text white. |
| `Extended` | — | Regular geometry; type line text is white. |
| `Short Extended` | — | As `Extended`, but the rules text box is slightly shorter. |
| `Neon Dynasty` | — | Regular geometry; title, type, rules, and P/T text are all white. |
| `Short Neon Dynasty` | — | As `Neon Dynasty`, but the rules text box is shorter. |
| `Double Feature` | — | Regular geometry; title, type, rules, and P/T text are all white. Frames live in `showcase/double_feature/`: the color frame (or `land/<color>`), then optionally `holo/<color>`, `legendary_crown/<color>`, and `power_toughness/<color>`. |
| `Double Feature Planeswalker` | As `Planeswalker` | Identical to `Planeswalker`, but the title, type, and mana cost text are white (loyalty and ability costs already are) and the ability boxes use the solid backgrounds. |
| `Borderless` | — | Borderless showcase frame: full-bleed art behind translucent title bar, type bar and text box. Regular title, type, mana cost, set symbol and P/T positions; rules text fits the slightly smaller text box. All text is white, and the title, type and P/T text have a thin black outline. Use art that fills the whole card. Frames live in `showcase/borderless/`: the color frame (`white`, `blue`, `black`, `red`, `green`, `multicolor`, `artifact`, `colorless`, `land`), then optionally `power_toughness/<color>` (also `vehicle`). The color frames have a black bottom border with rounded corners; put `showcase/borderless/mask/no_border` before the color frame to remove it so the art runs to the bottom edge. |
| `Frameless` | — | No frame art but a footer bar; all text white and outlined; rules text starts at the top of its box instead of being vertically centered. Frames live in `showcase/frameless/`: `border`, then optionally `holo/<round\|triangle>` (the holo stamp with its black surround). For a flat grey stamp, add `holo/grey_round` or `holo/grey_triangle` after the matching holo. |
| `Textless` | — | No rules text or watermark; white title/type/P-T text; type line and set symbol moved 711px lower. |
| `Textless Magic Fest 2025` | — | As `Textless`, but with no type line or set symbol, and black P/T text. |
| `Japan` | — | Outlined white text, lower type line. |
| `Japanese Mystical Archive` | Watermark Color(s) ⏎ (title bar colors) | Vertical title bar grows to fit. |
| `Japanese Mystical Archive Horizontal` | — | Same fonts and symbols, normal title bar. |
| `Future Shifted` | — | Pips down the left edge (max six); type icon top-left. |
| `Zendikar` | — | Regular with white, drop-shadowed text. |
| `Draconic` | — | Regular geometry fitted to the draconic frame: title and mana cost lowered, rules text narrowed to clear the dragons' tails, P/T text raised. Frames live in `showcase/draconic/`: the color frame, then optionally `power_toughness/<color>`, `holo/<color>` (the holo frame includes the stamp) and `adventure_box/<color>`. Masks in `showcase/draconic/mask/`: `title`, `type`, `rules`, `frame`, `full_art`, `borderless`, `true_borderless`, `right_half`. |
| `Sketch` | — | Regular with a smaller title and nudged P/T / set symbol. |
| `Playtest` | Rules Text: main `{end}` reminder | Default reminder is "TEST CARD". Honors `rotate<deg>`. |
| `Pixel` | — | Pixel font and symbols, all-caps title and type. |
| `Pipboy` | — | Fallout Pip-Boy frame. White OCR-A title and P/T, white Neo Sans type and rules text. Put `showcase/pipboy/mask/no_screen` before the color frame to remove the screen's glass tint over the art. |
| `Vault` | — | Vault showcase frame. Regular fonts; mana cost sits lower and further in, rules text fits `showcase/vault/mask/rules`. Frames live in `showcase/vault/`: the color frame, then optionally `legendary_crown/<color>`, `power_toughness/<color>`, and `holo/<color>` (the holo frame includes the stamp). |
| `Woodland` | — | Bloomburrow woodland showcase frame. Regular geometry; title and type line text are white. Frames live in `showcase/woodland/`: the color frame, then optionally `multicolor_ring` (the multicolor bottom border with the holo bump), `legendary_crown/<color>`, `power_toughness/<color>`, and `holo/<color>` (the holo frame includes the stamp). `mask/pinline` and `mask/bottom_border` cut out the holo stamp's arc and body, e.g. to mix two holo colors. |
| `Samurai` | — | Kamigawa: Neon Dynasty Samurai showcase frame. Title bar and mana cost sit lower than the regular ones, below the crown's ornaments; title, type, rules, and P/T text are all white, with a light rules divider. Frames live in `showcase/samurai/`: the color frame (`white`, `blue`, `black`, `red`, `green`, `multicolor`), then optionally `artifact` (a silver overlay for artifacts of any color; it replaces the title bar, type bar and tassels and lets the color frame's text box show through), `legendary_crown/<color>`, `holo` (the stamp with its black arc; `holo_set` is the stamp alone), and `power_toughness/<color>`. Masks in `showcase/samurai/mask/`, e.g. to mix two colors: `frame` (title bar, type bar and tassels) and `rules_accents` (text box, bottom border and the accents around the title bar). |
| `Lorcana` | — | Disney Lorcana-style frame: the title sits on a painted band under the art. The all-caps title splits into a name and a smaller subtitle at the first comma, which is dropped ("Robin Hood, Unrivaled Archer" → "ROBIN HOOD" / "Unrivaled Archer"); put a line break in the Title to choose the split yourself. The first symbol of the mana cost goes in the gold medallion in the top-left corner and the rest hang below it in small hexagons (the medallion is drawn automatically, and only for cards with a mana cost; `{text}` isn't supported in it). Power and toughness go in separate icons at the right end of the band, so rules text gets the whole text box. The type line separates subtypes with a bullet instead of an em dash. Cabin Condensed text; title text is dark on the `white` frame and white on the others (with a dark outline on frames mixing white with another color). Frames live in `the_one_set/showcase/lorcana/`: the color frame (`white`, `blue`, `black`, `red`, `green`, `multicolor`, `colorless`, `land`), then optionally `legendary_crown/<color>` (the Floodborn look: a brushed ink type bar and a stained text box), `power_toughness/<color>` (always after the crown), and `holo/<round\|triangle>`. For a two-color frame, list the right color, then `mask/left_half`, then the left color; repeat the mask before the left color's `legendary_crown` if you use one. |
| `Elemental` | — | Avatar: The Last Airbender elemental showcase frame. Regular geometry; title and type line text are white. Frames live in `showcase/elemental/`: the color frame, then optionally `power_toughness/<color>` and `holo/<round\|triangle\|grey_triangle>`. Icons are never chosen automatically: add the one you want as a frame, e.g. `showcase/elemental/icon/earth`. The circle left of the type line takes an element (`air`, `earth`, `fire`, `water`, `spirit`, `default`), a card type (`artifact`, `battle`, `creature`, `enchantment`, `instant`, `land`, `sorcery`, `planeswalker`, `future_planeswalker`, `multitype`) or a color (`white`, `blue`, `black`, `red`, `green`, `colorless`). `icon/lesson` and `icon/dfc_front` sit at the left end of the title bar (shift the title with `{offset:(120, 0)}` in the Title cell to clear them) and `icon/dfc_back` at its right end. |
| `Invention` | — | Kaladesh Inventions showcase frame. Regular geometry; Matrix title, type line and P/T. Frames live in `showcase/invention/`: one color frame (`regular`, `silver`, `darksteel`, `phyrexian`, or `colored/<color>` for a colored text box border), then optionally `power_toughness/<regular\|silver\|darksteel\|phyrexian>`. Title/type text turns white on the `darksteel`/`phyrexian` frames, and P/T text on the `darksteel`/`phyrexian` P/T plates. |
| `Textless Invention` | — | As `Textless`, with the `showcase/invention/textless/<color>` frames (`<color>` also includes `base` and `phyrexian`); Matrix fonts and black text (white on `textless/phyrexian`). |
| `Wanted Poster` | — | Outlaws of Thunder Junction wanted poster frame. All-caps Davison Americana title, split into a large name line and a smaller subtitle line after the first comma ("Geralf, the Fleshwright" → "GERALF," / "THE FLESHWRIGHT"); put a line break in the Title to choose the split yourself, and a title with no comma or line break is centered on one line. Mana cost runs top-to-bottom down the right side of the art (up to 6 symbols) with wanted poster pips; symbols without wanted art (hybrid, phyrexian, 10+) use the standard pips. All-caps Officina type line, Decour rules text, Arial Black P/T, and black footer text. Frames live in `showcase/wanted_poster/`: the color frame, then optionally `power_toughness/<color>` and `holo/<color>`. |
| `Slay the Spire`, `Slay the Spire Attack` / `Skill` / `Power` / `Quest`, and any of these followed by `Transform Frontside` / `Transform Backside` (e.g. `Slay the Spire Attack Transform Frontside`) | Front: **Transform Hint** = the back's P/T | Slay the Spire 2-style card (art by Mega Crit). Frames live in `the_one_set/showcase/slay_the_spire/`: a card body `<shape>/<color>`, then a trim `<shape>/trim/<rarity>` (the title banner, plus the art border on every shape but `quest`), then optionally `power_toughness/<rarity>` (a P/T plaque on the text panel's bottom-right corner, for any card with P/T) and a transform badge `transform/front` or `transform/back` (Magic's up or down arrow in the top-right corner; `transform/sun_moon/front` and `transform/sun_moon/back` are a sun and a moon instead). Shapes are the game's `attack` (V-shaped art window), `skill` (square), `power` (rounded) and `quest` (a stone frame); colors are `white`, `blue`, `black`, `red`, `green`, `multicolor`, `colorless`, `artifact`, `land`; rarities are `common`, `uncommon`, `rare`, `mythic`, `lato`. Any shape goes with any card type and color. The shape in the layout only moves the rules text (the stone `quest` frame's text panel is larger); plain `Slay the Spire` uses the shape of the body in Frame(s). `Transform Frontside` adds the Transform Hint in small text above the P/T plaque; `Transform Backside` is the same as the layout without it (the badge is what marks the back). The mana cost's first symbol is drawn big in the top-left corner and the rest as gems in a column down the left side under it (squeezing together for long costs, like `Lorcana`). A number or X as the first symbol is on an energy orb, in the cost's color if it has just one and silver otherwise; any other first symbol is drawn as its own gem. Generic mana is never added up, so write the cost in the order it should show (`{text}` isn't supported in it). The type line and the set symbol sit on a plaque under the art that grows to fit them, in the trim's rarity color (or the card's Rarity without a trim). P/T text takes the P/T plaque's rarity color and shrinks to fit anything wider than 10/10. Kreon text (the game's font) in cream, with Bitter Italic for italics. Mana symbols are the characters' energy gems with the standard symbol's mark on them (Fool white, Defect blue, Necrobinder black, Ironclad red, Silent green, the quest gem for `{C}`, the colorless gem with a number for generic, two overlapping gems for hybrids, including `{C/W}` and `{2/W}` with the quest gem or the 2 gem, the standard tap arrow drawn like the numbers on the colorless gem for `{T}`, the Regent's star for `{E}`; anything else uses the standard pips; all are scaled so the gem is as big as a standard symbol). For a two-color body, list the right color, then `regular/mask/left`, then the left color. |
| `Burning Revelations` | — | Secret Lair Burning Revelations frame (art by Ricardo Cavolo). Everything is hand-lettered in the all-caps Burning Revelations font; spaces in the title and type line become interpuncts (`INSPIRING·OVERSEER`). Title/type text is white on the saturated frames (`blue`, `black`, `red`, `green`, `land`) and crimson on the pale ones; flavor text is upright (no italics) and tinted to match the frame, and the rules divider is a wavy ink line. Mana cost and rules text use hand-inked crimson pips (mono, 0–20, X/Y/Z, tap, two-color hybrid; anything else uses the standard pips). Frames live in `showcase/burning_revelations/`: the color frame (`white`, `blue`, `black`, `red`, `green`, `multicolor`, `artifact`, `colorless`, `land`), then optionally `legendary_crown/<color>` and `power_toughness/<color>`. These are recolored to the printed cards' crimson line art and border; the unaltered CardConjurer originals (black line art and border) live in `showcase/burning_revelations/black_border/` with the same file names and work with the same layout. |
| `Dnd Module` | Additional Title(s): supertitle ⏎ subtitle ⏎ module code ⏎ banner | Adventures in the Forgotten Realms "Dungeon Module" frame, styled as a classic D&D module cover. All text is Souvenir. The header is centered: white supertitle (default `Dungeon Module R17`), yellow title, white subtitle (default `AN ADVENTURE FOR CHARACTER LEVELS 11-16`). A title too long for one line wraps onto two smaller lines at the most even word break; put a line break in the Title to choose the split yourself. The mana cost (no drop shadow) goes in the top-right corner, level with the supertitle, which moves left (only as far as needed) and then shrinks to make room for it. The yellow module code in the top-left corner defaults to `R17`, and the black banner on the yellow corner stripe defaults to `DUNGEONS & DRAGONS` (split over two lines the same way). Each Additional Title(s) line is one of those four texts, in that order: a missing or blank line, or one that is just `{default}`, uses the default (use `{default}` to skip past a line, since cells are trimmed), and `{skip}` leaves that text off. Each line also takes `{offset:(x, y)}` and `{last}`. White type line and top-aligned rules text; flavor text stays upright. P/T is drawn straight onto the cover (there's no P/T plate). Frames live in `showcase/dnd/module/`: the color frame (`white`, `blue`, `black`, `red`, `green`, `multicolor`, `artifact`, `colorless`, `land`), then optionally `holo` (the black tab with the holo stamp). |
| `Breaking News` | — | Outlaws of Thunder Junction "Prosperity Post" newspaper frame (not the landscape One Set `TV News` layout). Mana cost sits in the masthead to the right of the newspaper name; long costs shrink to fit. The mana cost and rules text use breaking news pips (including two-color, colorless and generic hybrid; symbols without breaking news art, like tap and phyrexian, use the standard pips). All-caps Saloon Girl title centered in the headline bar, all-caps Saloon Girl type line and P/T, standard rules text. Frames live in `showcase/breaking_news/`: the color frame (incl. `land`), then optionally `legendary_crown/<color>`, `power_toughness/<color>`, and `holo`. |
| `Monopoly`, `Coup`, `Demotivational Poster` | — | Mana cost relocated off the title line; themed fonts. |
| `Chat` | Frame(s): one `chat/window` frame per window, each with `{offset:(x, y)}` · Supertype/Type/Subtype ⏎ per window · Additional Title(s): username per extra window · Rules Text: one `{end}` section per window · Watermark / Watermark Color(s): one entry for every window, or one `{end}` entry per window | Title becomes the first window's inline username, colored by its window's Watermark Color(s). The mana cost goes on the far right of the first window's title bar, in place of its rarity symbol (an `{offset}` on Mana Cost moves it and gives the first window its rarity symbol back). The rarity symbol otherwise only appears in windows with a non-blank type line. Window N's frame offset positions its rules text, type line, rarity symbol and watermark (an `{offset}` on a rules section or type line overrides it). Titles, type lines and rules sections are index-aligned: a `{skip}` entry blanks only that window's value, and missing trailing entries are blank. |
| `Poker` | — | Art drawn above the border, below the base overlay. |
| `TV News` | Rules Text: main `{end}` red box | Landscape. Title and type share one bar. |
| `Promo` | — | White, drop-shadowed text; lower type line. |
| `Extended Promo` / `Open House Promo` | — | Promo geometry with dark title, rules text, and P/T; type line stays white. |
| `Full Art Basic THB` / `SNC` | — | Type line at the bottom; SNC draws the subtype separately on the right. |
| `LOTR Ring` | — | Regular geometry with white title, type, and P/T text. |
| `LOTR Scroll` | — | Regular geometry with a narrower set symbol. |
| `Storybook` | — | Multiverse Legends storybook frame for non-adventure cards: regular title and type line positions, with one rules box spanning both pages of the book. Frames live in `showcase/storybook/`: the color frame (incl. `colorless`), then optionally `legendary_crown/<color>` and `power_toughness/<color>` (each incl. `colorless`). |
| `Storybook Adventure Multiverse Legends` | As `Adventure` | Multiverse Legends storybook adventure frame: regular title and type line positions, with the adventure on the left page and the main rules text on the right. Frames live in `showcase/storybook/adventure/` (color frames incl. `colorless`, and `mask/`), plus the shared `showcase/storybook/legendary_crown/<color>` and `showcase/storybook/power_toughness/<color>`. |
| `Storybook Adventure` | As `Adventure` | Throne of Eldraine storybook adventure frame, in `showcase/storybook/adventure/alternate/`: the color frame (incl. `colorless`), then optionally `legendary_crown/<color>` and `power_toughness/<color>` from the same folder (each incl. `colorless`). The title and the centered main type line sit further in to clear the frame's leaf ornaments. |

### Dungeon layouts

Each `{end}` section of Rules Text is a room: its first line is the room name, the rest is its body. Rooms fill rows left to right; start a new row with `{row}`. Rooms directly above/below each other are connected by doorways automatically. Other per-room directives, written anywhere in the section: `{span=1.5}` relative width, `{rowspan=2}`, `{height=1.2}` row height multiplier, `{id=name}` extra target names, `{to=Room Name, 3}` explicit doorways (replaces the automatic ones; `{to=none}` for none), `{nameless}`, `{noarrow}`, `{entrance}` / `{exit}` (an arrowless doorway through the outer wall to outside the dungeon: `{entrance}` defaults to the top edge, `{exit}` to the bottom; give another edge with e.g. `{exit=left}`; the room must touch that edge, and on an `Expanded Dungeon Local` card only the edges that carry the outer wall count).

`Expanded Dungeon Local` spreads a dungeon over several cards, each laid out on its own; the card's grid position goes in Frame Layout (e.g. `Expanded Dungeon Top Title Left`) and cross-card doorways are written `{to=Other Card: room: right}`. `Expanded Dungeon Global` lays the whole dungeon out on one primary card (e.g. `Expanded Dungeon Global 2x3`) and crops it per card; part cards carry `{dungeon=Primary Card}` and `{cell=row,column}` in their Rules Text.

For example, a dungeon spread over a 2×2 block of cards takes four rows, one per physical card:

| Title | Frame Layout | Rules Text |
|---|---|---|
| `Tomb of Echoes` | `Expanded Dungeon Global 2x2` | All the rooms (below) |
| `Tomb of Echoes II` | `Expanded Dungeon Global` | `{dungeon=Tomb of Echoes}{cell=1,2}` |
| `Tomb of Echoes III` | `Expanded Dungeon Global` | `{dungeon=Tomb of Echoes}{cell=2,1}` |
| `Tomb of Echoes IV` | `Expanded Dungeon Global` | `{dungeon=Tomb of Echoes}{cell=2,2}` |

The primary's Rules Text describes the whole dungeon as if it were one huge card. The app places the rooms and cuts the result into four faces:

```
Gate {entrance}
Scry 1.
{end}
Ossuary {span=1.5}
Create a 1/1 black Skeleton creature token.
{end}
Crypt {row}
You gain 2 life.
{end}
Echoing Hall {row} {span=2}
Draw a card.
{end}
Sanctum {row} {exit}
Each opponent loses 3 life.
```

- The primary card covers cell `1,1` (top left) unless it has its own `{cell=…}`.
- Cells are 1-based `row,column`. Each part must claim a different cell. A cell with no card claiming it is logged and not rendered.
- `{dungeon=…}` is the primary's card key: its Title, plus ` - Descriptor` if it has one.
- Parts don't have rules text of their own (anything else in that cell is ignored with a warning), and any wall textures in their Frame(s) are ignored too. Everything else on a part, such as its title, art, frames, and collector info, belongs to that card.
- Only top-row cards get a title by default. Add `title` or `titleless` to a card's Frame Layout to override it.
- Room doorways that would straddle a seam between two cards are moved off the seam automatically.

The full grammar is `_get_dungeon_placeholder_regex` in `src/model/dungeon/Dungeon.py`, with the expanded additions in `ExpandedDungeon.py` / `ExpandedDungeonGlobal.py`.

### Modifier tokens

Words that may follow the layout name (e.g. `Regular Pip Vehicle`). They're stripped off and used to tweak colors or positions. The most common:

| Token | Effect |
|---|---|
| `pip` | Shifts the type line right to clear a color-identity pip. |
| `white`, `light` | Dark text on frames with light title/type bars. |
| `black`, `dark` | Light text (Monopoly). |
| `vehicle` | White P/T text. |
| `rotate<deg>` | Rotates the frame/text layers (Playtest). |

The Expanded Dungeon position and grid tokens are also modifiers. The complete list is `FRAME_LAYOUT_EXTRAS_LIST` in `src/constants.py`.

## 5. Text markup

All of this works in Rules Text. Title, type line, P/T, and the modal hints support the `{color}` tag, the font-fallback tags, and the control tags.

### Symbols

Write mana as `{W}`, `{2}`, `{X}`, tap as `{T}`, hybrids as `{W/U}` or `{2/G}`, phyrexian as `{WP}`, energy as `{E}`. Hybrids accept any order. Unknown tokens render as a red `[token]` so you can spot them.

In Rules Text, symbols with no space between them and the neighboring text or symbols wrap with it as one word, unless the whole run is too wide for a line.

The complete token list, including snow, trybrids, hybrid phyrexian, and custom symbols, is `SYMBOL_PLACEHOLDER_KEY` in `src/constants.py`. Showcase layouts with their own symbol art define their own table in the layout's file (e.g. `PIXEL_SYMBOL_PLACEHOLDER_KEY` in `src/model/showcase/pixel/Pixel.py`).

### Formatting tags

| Tag | Effect |
|---|---|
| `{i}`…`{/i}` | Italics. |
| `{bold}`…`{/bold}` | Bold. |
| `{center}`, `{right}`, `{hardright}`, `{left}` | Line alignment. Put `{center}` at the **start** of a block. `{right}` dodges the P/T box; `{hardright}` doesn't. |
| `{nobreak}`…`{/nobreak}` | Break mid-word instead of wrapping whole words. |
| `{flavor}` | Everything after is an italic flavor block below a divider. |
| `{divider}` | Ends a flavor block / inserts a divider. |
| `{lns}` | Hard line break inside a block. |
| `{ln}` | Literal newline (for one-line cells). |
| `{bullet}` | `• ` with a hanging indent. |
| `{space}`…`{/space}` | Advance horizontally without drawing. |
| `{color(r,g,b)}`…`{/color}` | Colored text. |
| `{cardname}` | The card's Title. |
| `{-}` | Em dash. |
| `{dice-<color>}`…`{/dice}` | Striped dice-table rows; bare `1-5` / `6` tokens inside become the roll column. |
| `{text}`…`{/text}` | Mana Cost only: literal text instead of symbols. |

These are parsed by `parse_fragments` inside `RegularCard._get_rules_text_layout`.

### Font fallback tags

For characters the Magic fonts lack, wrap them: `{jp}…{/jp}` for Japanese, `{emoji}…{/emoji}`, `{ucs}…{/ucs}` for general Unicode, and so on. `{\jp}` also closes; an unclosed tag runs to the end. The fallback font is scaled and baseline-aligned to match its surroundings. The full set of tags is `DIRECTIVE_FONTS` in `src/constants.py`.

### Directives and control tags

Two kinds of tag look alike but are handled differently.

**Directives** have a colon: `{offset:(x, y)}` shifts an element (works on Title, Type, Mana Cost, Rules Text, P/T, Frame(s), Overlay(s)); `{symbol:path}` on Rarity overrides the set symbol image (relative to `images/collector_info/set_symbols/`, no extension). These are stripped centrally by `RegularCard._extract_directives` using `DIRECTIVE_PATTERN` in `src/constants.py`, before the cell text is used for anything else.

**Control tags** have no colon and are *not* centrally parsed, each `_create_*_layer` method checks for them itself:

| Tag | Effect | Honored by |
|---|---|---|
| `{skip}` | Don't draw this element. In Category, don't render the card (handled in `main.py`). | Title, Type, Mana Cost, Rules Text, P/T, Watermark, Rarity, Transform Hint |
| `{last}` | Draw this element above everything else. | Title, Type, Mana Cost, Rules Text, P/T, Watermark, Rarity |
| `{center}` | Center this element. | Title, Type, Mana Cost, modal type hint (in Rules Text it's an alignment tag, above) |
| `{end}` | Split the cell. | Frame(s) (below/above text) and whichever cells the layout class sections ([§4](#4-frame-layouts)) |

For developers: adding a new control tag means adding a check to every method that should honor it; adding a new directive means extending `DIRECTIVE_PATTERN` and reading it from the returned dict.

## 6. Command-line options

```
python src/main.py [options]
```

| Flag | Description |
|---|---|
| `-a, --action {render,tile,art-extract,art-audit}` | Default `render`. |
| `-c, --cards NAME [...]` | Only cards whose name contains one of these (case-sensitive substring). |
| `-s, --sets SET [...]` | Only these sets (case-insensitive). |
| `-cat, --categories CAT [...]` | Only these categories. |
| `-nsb, --no-spellbooks` | Don't generate spellbook copies. |
| `-sb, --spellbooks NAME [...]` | Only these spellbooks' copies; base versions dropped. |
| `-od, --oldest-date MM/DD/YYYY` | Earliest creation date. |
| `-ld, --latest-date MM/DD/YYYY` | Latest creation date. |
| `-sbd, --sort-by-date` | Sort by date → orderer → title (the default). |
| `-sbo, --sort-by-orderer` | Sort by orderer → date → title. |
| `-tn, --tile-nums CAT-N [...]` | `tile` only: e.g. `regular-12`, or `regular-*` for all. |
| `-sh, --sheets NAME [...]` | Only these spreadsheet files (filename without extension). |
| `-t, --tabs NAME [...]` | Only these XLSX / Google Sheets tabs. |
| `-gs, --google-sheets ID_OR_URL [...]` | Also fetch these Google Sheets. |
| `-gc, --google-credentials PATH` | Service-account JSON. Default `credentials/google_service_account.json`. |
| `-rsz, --render-size W H` | Resize final card images to `W`×`H`. Applies to `render` output and to each card's cell size when packing `tile` sheets (which otherwise default to 1500×2100). Default: native resolution. |
| `-tsz, --tile-size W H` | `tile` only: cap each full tile sheet image at `W`×`H`. Default 10000×10000. |
| `-w, --workers N` | Parallel processes for `render` and `tile`. Default 1. |
| `-cl, --compression-level N` | How hard to compress the PNGs from `render` and `tile`, from 0 (fastest, largest files) to 9 (slowest, smallest files). Never affects image quality. Level 3 saves about twice as fast as the default for files around 5-7% larger. Default 6. |

`python src/main.py --help` prints the same list.

## 7. settings.json

Any flag can be given a default in `settings.json` at the repo root; command-line flags override it. **Copy `settings.example.json` to `settings.json` and edit it**, it lists every available key with a sample value. Dates are written as `MM/DD/YYYY` strings.

## 8. Google Sheets setup

1. `pip install gspread google-auth`
2. In Google Cloud, create a project, enable the Sheets and Drive APIs, create a **service account**, and download its JSON key to `credentials/google_service_account.json`.
3. **Share each spreadsheet with the service account's email address** (Viewer is enough).
4. Run with `-gs <url or id>`, or add the IDs to `settings.json`.

Each tab is treated like a separate sheet and must have the full header row.

## 9. Other actions

### tile

`-a tile` packs rendered cards into large sheets for bulk printing: each card is resized to 1500×2100 and laid into a grid capped at 10000×10000 (24 cards per sheet). Use `-rsz` to change the per-card cell size and `-tsz` to change the sheet's maximum size (both also affect how many cards fit per sheet). Output: `processed_tiles/<Set>/<category>/<n>.png`, one sequence per Category ([§2](#categories-and-collector-numbers)). Backsides follow their fronts. `-tn` re-renders specific sheets.

### art-extract

`-a art-extract` crops the art window back out of finished card images in `existing_cards/` and writes full-canvas art files to `extracted_art/`. It uses the spreadsheet to know each card's layout and only proceeds for layouts and frames it recognises. With no matching spreadsheet data it blindly crops the regular art box from every PNG. See the [known gaps](CONTRIBUTING_CODE.md#functionality) before relying on it.

### art-audit

`-a art-audit` compares `images/art/<Set>/` with the spreadsheet and logs cards with no art (counting art borrowed through the [art fallback](#art-fallback)) and art with no card.
