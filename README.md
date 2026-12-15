# blender-ipa

Unofficial mirror of the **-=S=-** Blender for iPad builds from
[arshlevon/-S-](https://github.com/arshlevon/-S-).

The only change: the app's display name is set to **Blender**. FlareStore builds its
install link from the display name without URL-encoding it, so the `=` characters in
`-=S=-` stop iPadOS fetching the install manifest and the install silently fails.

- A GitHub Action checks upstream daily, verifies the IPA against upstream `SHA256SUMS`,
  renames the app and publishes it as a release here.
- IPAs are **unsigned**. Sign them in FlareStore (or any signer).
- Repo source for FlareStore / AltStore / ESign:
  `https://raw.githubusercontent.com/totalitarian/blender-ipa/main/source.json`

All credit to the upstream author. This repo hosts no source changes.
