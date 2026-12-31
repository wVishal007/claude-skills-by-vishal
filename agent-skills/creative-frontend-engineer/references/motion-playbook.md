# Motion design playbook

## Motion system

Define a consistent motion language before animating:
- Fast feedback: approximately 120–220 ms.
- Interface transitions: approximately 220–450 ms.
- Large scene transitions: approximately 450–900 ms.
- Scroll-driven motion: continuous and tied to progress, not arbitrary timers.

These are starting ranges, not fixed rules. Match timing to distance, mass, and intent.

Define a small set of easing curves and use them consistently. Use spring motion only where physical response improves the interaction.

## Choose the right tool

- CSS transitions/keyframes: simple hover, focus, reveal, and state changes.
- Motion: component-level enter/exit, layout, and gesture interactions.
- GSAP: complex timelines, coordinated sequences, pinning, and scrubbed scroll scenes.
- ScrollTrigger: section-based scroll choreography.
- Lenis: optional smoothing where the overall experience benefits and native behavior remains usable.

Do not let two libraries animate the same property on the same element.

## Scroll storytelling

- Build a narrative: introduce, transform, reveal, resolve.
- Use pinning sparingly; pinned sections should earn the time they occupy.
- Ensure scroll progress is reversible and does not trap the user.
- Keep important copy readable while moving.
- Avoid huge dead zones and scroll-jacking.
- On touch devices, simplify or remove long pinned sequences.
- Ensure the page still makes sense when motion is reduced or JavaScript fails.

## Lifecycle and cleanup

- Scope GSAP selectors to the component or container.
- Use GSAP context/revert patterns in React.
- Kill timelines and ScrollTriggers on unmount.
- Disconnect observers and remove event listeners.
- Avoid layout reads/writes that cause forced synchronous reflow.
- Prefer transforms and opacity for continuous motion.
- Avoid animating width, height, top, left, or large blur radii continuously.

## Accessibility

Use `prefers-reduced-motion` in CSS and JavaScript. Reduced motion should remove nonessential parallax, camera movement, large transitions, and scroll-scrub effects—not merely shorten them. Keep state changes understandable without animation.
