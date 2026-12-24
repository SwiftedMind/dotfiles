---
name: swiftedmind-brand
description: Make or use anything with the SwiftedMind / Dennis Müller logo (the "Orbit Road" mark). Use for avatars, profile pictures, favicons, app icons, social headers and banners, link previews (OG images), logo files, lockups with the name, slides or docs that need the logo, the React OrbitMark component, the SwiftUI OrbitMark view, the custom SF Symbols, or any question about brand colors, rules and motion.
---

# SwiftedMind brand

The brand lives in its own repo. It holds the rules, the generator, the ready-made assets and the React and SwiftUI components. All of them come from one spec, so never draw, retype or recolor the logo yourself.

- Use the thread’s brand checkout when present. Otherwise use `~/Code/swiftedmind-brand`.
- Remote: `git@github.com:SwiftedMind/swiftedmind-brand.git` (private)

## 1. Get the repo ready

1. If neither exists, ask before cloning:
   `git clone git@github.com:SwiftedMind/swiftedmind-brand.git ~/Code/swiftedmind-brand`
2. When using the separate shared checkout, run `git fetch` and compare with its upstream.
   - If it's behind and the working tree is clean, say so and ask before `git pull --ff-only`.
   - If it has local changes or diverged, leave it alone and tell the user. Work from the local state only if they agree.
3. If `node_modules` is missing, run `bun install` in the repo. That's needed to render assets.

## 2. Follow the toolkit

From the selected repo root, read `BRAND.md` (the rules) and `TOOLKIT.md` (how to render, preview inline and deliver). Follow them and run the commands there.

Deliver finished files where the user asked. The default is `~/Downloads/swiftedmind-<what>/`. Don't write generated files into the project you're working in unless the user asks for that.

## Using the logo in another project

- React or web: depend on the repo (`"@swiftedmind/brand": "github:SwiftedMind/swiftedmind-brand"`) or copy the SVGs from `assets/`. Never hand-copy the mark's geometry.
- SwiftUI: add the repo as a Swift package and `import SwiftedMindBrand`.
- Static files (favicons, app icons, avatars): copy from `assets/` and name the source in the commit.
