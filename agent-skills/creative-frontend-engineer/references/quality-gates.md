# Frontend quality gates

Use this checklist before declaring a substantial frontend task complete.

## Design
- [ ] The page has a clear concept and coherent art direction.
- [ ] The first viewport communicates purpose and primary action.
- [ ] Typography, spacing, grid, color, and imagery feel intentional.
- [ ] Sections have distinct rhythm; the page is not a repeated card template.
- [ ] No generic filler, fake metrics, fake testimonials, or invented logos.
- [ ] Motion and 3D support the content rather than compete with it.

## Functionality
- [ ] Navigation and links work.
- [ ] Buttons perform their advertised action.
- [ ] Forms validate and show pending, success, and error states.
- [ ] Menus, dialogs, tabs, accordions, and other controls work with keyboard.
- [ ] No obvious console errors or broken assets.

## Responsive
- [ ] Narrow mobile layout checked.
- [ ] Desktop layout checked.
- [ ] No unintended horizontal overflow.
- [ ] Text does not clip or overlap.
- [ ] Touch interactions work without hover.
- [ ] Heavy motion and 3D are adapted for mobile.

## Accessibility
- [ ] Semantic landmarks and heading order.
- [ ] Accessible names and form labels.
- [ ] Visible focus indicators and sensible tab order.
- [ ] Sufficient contrast and scalable text.
- [ ] Informative images have useful alt text.
- [ ] Reduced-motion preference is respected.
- [ ] Essential information is available outside canvas/WebGL.

## Performance
- [ ] Heavy code and assets are loaded only when needed.
- [ ] Images are sized and optimized.
- [ ] WebGL pixel ratio and rendering cost are controlled.
- [ ] No avoidable per-frame React re-renders or allocations.
- [ ] No unnecessary dependencies.
- [ ] No obvious layout shift or blocking animation.

## Engineering
- [ ] Existing project conventions were preserved.
- [ ] Types, lint, tests, and build run where available.
- [ ] No unrelated files or configuration were rewritten.
- [ ] No secrets or credentials were added.
- [ ] Limitations and unverified checks are reported honestly.
