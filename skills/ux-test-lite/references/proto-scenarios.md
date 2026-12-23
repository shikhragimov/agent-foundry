# Universal web UX proto-scenarios

Use these as a **coverage catalog**, not a mandatory dump. In **plan** mode,
map project goals onto the relevant protos; skip ones that cannot apply.

Each proto is a *kind* of probe. Expand into concrete scenarios with product
goals, expected outcomes, and constraints (see `scenario-format.md`).

## 1. First-time orientation

- Land cold (no tour spoilers). Can the user tell what the product is and what
  to do first within a few seconds?
- Is the primary next step obvious without reading a wall of text?
- Does empty/onboarding state teach by layout, not a modal essay?

## 2. Primary CTA discoverability

- Find and complete the main conversion / create / continue action.
- Count clicks from entry to success. Note competing CTAs and false affordances.
- Confirm success feedback (toast, navigation, new object visible).

## 3. Click depth & contextual shortcuts

- Reach a secondary but common action (share, rename, delete, duplicate,
  export, invite, settings for *this* object).
- Prefer **in-context** controls on the current object/view. Flag when the user
  must climb parent collections or global menus for something that belongs on
  the object (example: sharing a node only via a 4-level parent drill-down
  instead of a **Share node** control in the node view).
- Record full click path and depth. Suggest the missing shortcut.

## 4. Hidden / overlapped / unreachable controls

- Hunt controls that are off-screen, zero-opacity, covered by sticky chrome,
  disabled without reason, outside hit targets, or only on hover with no
  keyboard/mobile equivalent.
- Check overflow menus that hide primary actions without a visible cue.

## 5. Empty / loading / error states

- Empty lists, failed fetches, slow loads, validation errors, 404/403.
- Confirm skeleton/spinner vs blank freeze; recoverable errors with a next step.
- Ensure error copy is specific and actionable, not generic.

## 6. Desktop + mobile responsiveness

- Same goal on desktop and a narrow mobile viewport.
- Check reflow, tap targets, sticky headers covering content, horizontal scroll
  traps, and menus that become unreachable.
- Note hierarchy changes that bury the primary action on small screens.

## 7. Animation & interaction smoothness

- Transitions for open/close, drag, reorder, success/error.
- Flag jank, layout shift, animation that blocks input, missing feedback after
  a click, or motion that obscures the control still needed.
- Respect reduced-motion expectations when detectable.

## Coverage tip

A solid suite usually includes at least one concrete case from **1**, **2**,
**3**, plus whichever of **4–7** fit the surface under test.
