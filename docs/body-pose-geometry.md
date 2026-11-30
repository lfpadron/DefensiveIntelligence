# Geometry and anatomical representation

Official SkillCorner Body Pose README states that joints are positioned on the
pitch with 3D coordinates. The official `joints_to_frame` helper copies joint XYZ
directly; it does not add player XY. The cached official sources are revision
`4340d274572876239c154c90bc507a9b3250a656`, referenced in the F1.4 evidence manifest.
See [official README](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/data/bodypose/README.md)
and [loading helper](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/src/data/pose_loading.py).

Before any field plotting, all 309 sample frames were checked empirically. The XY
centroid of available joints spans approximately X −7.46 to 50.96 m and Y −24.75
to 32.21 m. Its separation from delivered pose XY has median 0.00006897 m and
maximum 0.00021809 m. This supports absolute pitch XY, not player-relative XY.
Adding player XY would double translation and is explicitly prohibited in the
renderer. The check is sample evidence, not an anatomical accuracy certification.

There are 29 official named joints and 28 documented connecting edges, reused from
the F1.4 contract. An edge is drawn only when both original endpoints have finite
XYZ. No point is reconstructed or anatomically corrected. Left and right colours
identify the source's anatomical labels, not inferred orientation.

The collective field uses metadata length/width (105 × 68 m for the verified
match), source X and graphical −Y. The optional 180° rotation and zoom change
only the view. Full-size detection markers remain for players without joints;
small anchors and actual joint locations prevent markers hiding skeletons.

The 3D figure uses original XYZ, with optional subtraction of the **first available
posture's joint centroid** from the whole displayed sequence. One common origin
preserves translations across motion; individual postures are not independently
recentred. Rotation is explicitly visual. Camera presets Front (XZ), Side (YZ),
Top (XY) and Oblique refer to pitch axes, not to anatomical heading. Drag, zoom
and reset operate locally through Plotly bundled by Streamlit; no CDN is required.

Z is reliable relative to the player's centroid according to the provider. It is
**not height above grass**. `p90_mae_cm` is the provider's predicted error, not a
measured ground-truth residual. Green/pink/grey and circle/cross/diamond distinguish
threshold review and missing errors in 3D; high-error joints stay visible. Original
nulls and missing keys remain distinguishable in tables and exports.

Static individual SVG is an explicitly labelled original XZ projection, with
graphical −Z; it does not claim to reproduce an arbitrary interactive camera.
Plotly is the single new runtime dependency (6.9.0 in this lockfile), selected for
interactive local 3D and browser PNG export. Native Streamlit/Altair remain for
the existing 2D report views. `ty` is a development-only type checker.
