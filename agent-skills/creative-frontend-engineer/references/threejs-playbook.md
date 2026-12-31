# Three.js and WebGL playbook

Use this guide when the experience genuinely benefits from 3D, WebGL, shader effects, or spatial interaction.

## 1. Choose the lightest tool that achieves the effect

| Desired result | First choice |
|---|---|
| Layered depth, tilt, perspective cards | CSS transforms |
| Vector lettering, masks, line animation | SVG |
| 2D particles, procedural canvas graphics | Canvas |
| Interactive 3D object or scene | Three.js |
| 3D inside a React component tree | React Three Fiber |
| Common cameras, controls, loaders, helpers | Drei |
| Custom surface, distortion, displacement | ShaderMaterial / GLSL |
| Many repeated meshes | InstancedMesh / instancing |

Do not use WebGL for a static decorative shape that CSS or SVG can render cleanly.

## 2. Scene design

A scene needs a deliberate visual plan:
- Subject: what is the visitor looking at?
- Composition: focal point, framing, depth layers, negative space.
- Camera: perspective or orthographic, field of view, position, movement limits.
- Lighting: key, fill, rim, environment, shadows.
- Materials: roughness, metalness, transmission, opacity, emissive response.
- Background: match the DOM design system.
- Interaction: pointer, scroll, drag, click, or time-based motion.
- Fallback: static image, CSS rendering, or simplified scene.

The scene should support the page's message and layout. Do not let it cover headings, calls to action, or navigation.

## 3. Performance

- Cap renderer pixel ratio (often around 1–1.5 on high-DPI devices; tune by testing).
- Compress and resize textures; use appropriate texture formats.
- Prefer simple geometry and materials until detail is needed.
- Use instancing for repeated meshes.
- Avoid expensive real-time shadows and post-processing unless visually essential.
- Use baked lighting/environment maps where suitable.
- Avoid excessive transparent layers and overdraw.
- Avoid unnecessary per-frame allocations.
- Avoid React state updates in `useFrame`; mutate refs instead.
- Pause rendering when offscreen or when the document is hidden where feasible.
- Lazy-load scene code and assets.
- Test on an integrated-GPU or mobile-class device if possible.

## 4. React Three Fiber patterns

- Put WebGL code in a client-only boundary.
- Dynamically import the scene when using SSR frameworks.
- Use `Canvas` with deliberate camera and renderer settings.
- Use `Suspense` for async assets and a designed fallback.
- Use Drei helpers selectively; understand what they add to the render loop.
- Use refs and `useFrame` for continuous animation.
- Use `useLoader` or current loader APIs for assets, with caching behavior understood.
- Keep DOM controls outside the canvas when they are better as semantic HTML.
- Clean up external listeners, controls, and custom resources.
- Avoid creating a new material or geometry on every render.

Example architecture (adapt to the project's installed versions):

```tsx
"use client";

import { Canvas } from "@react-three/fiber";
import { Suspense } from "react";

function SceneContent() {
  // Scene meshes, lights, and frame-driven animation.
  return null;
}

export function HeroScene() {
  return (
    <div aria-hidden="true" className="hero-scene">
      <Canvas dpr={[1, 1.5]} camera={{ position: [0, 0, 5], fov: 40 }}>
        <Suspense fallback={null}>
          <SceneContent />
        </Suspense>
      </Canvas>
    </div>
  );
}
```

This is an architectural sketch, not a complete scene. Add a DOM fallback and ensure meaningful content is outside the canvas.

## 5. Shader design

Use custom GLSL when a visual effect cannot be achieved efficiently with built-in materials:
- vertex displacement for waves, ripples, and spatial distortion;
- fragment shaders for gradients, noise, scanlines, masks, and procedural surfaces;
- uniforms for time, pointer position, scroll progress, and intensity.

Rules:
- Keep shader code small and explain non-obvious math.
- Clamp inputs and avoid unstable divisions.
- Avoid excessive loops and expensive noise functions on mobile.
- Keep uniforms stable; do not recreate materials unnecessarily.
- Provide a non-shader fallback.
- Test shader compilation and browser compatibility.

## 6. Interaction

- Pointer response should be damped and bounded, not twitchy.
- Scroll should map to a meaningful, understandable progress value.
- Drag controls need touch behavior and a visible affordance.
- Do not make essential content accessible only through a 3D interaction.
- Respect reduced motion by freezing or simplifying the scene.
- Avoid moving the camera so aggressively that users lose spatial orientation.

## 7. Visual restraint

A single beautifully lit, well-composed object can be more compelling than dozens of particles. Use contrast, silhouette, scale, and timing before adding more geometry or effects.
