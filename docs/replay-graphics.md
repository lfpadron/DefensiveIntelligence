# Replay graphics and coordinates

The renderer returns standalone SVG using standard-library string/XML escaping.
Streamlit displays it through **`st.image`**, which encodes SVG as an image URI.
The original `st.html` approach produced no visible field in the inspected
browser; native image display was verified instead. No JavaScript, plotting
library, font download or external image service is needed.

Canonical data coordinates are the original centred SkillCorner XY metres.
Length runs along x, width along y. Rendering uses `(x_screen,y_screen)=(x,-y)`
because SVG y grows downward. Optional explicit 180° rotation is `(-x,y)`.
Neither transform modifies the state or original/exported data. Attack direction
and `home_team_side` do not automatically invert the field.

Length/width must be finite, positive metadata values; the reference field is
105 × 68 m. SVG viewBox and native aspect preservation keep metres isotropic.
Touchlines, goal lines, halfway line, centre circle/spot, penalty areas (16.5 m),
goal areas (5.5 m), penalty spots (11 m), penalty arcs and 7.32 m goals follow
[IFAB field markings](https://www.theifab.com/laws/latest/the-field-of-play/).
The centre circle and penalty arcs use 9.15 m radius. These are schematic
regulation markings, not individually surveyed geometry. Actual outer pitch
dimensions always come from metadata. The view expands to include visible
out-of-pitch player/ball/trail coordinates rather than clipping them silently.

Home is orange, away blue, unknown team lavender. Detection also changes shape:
filled circle = detected; dashed hollow square = extrapolated; outlined diamond
= unknown. The ball is white and follows the same detection shape convention.
Selected players have a yellow halo; an identified tracking possessor has a
separate white dashed ring. Names/numbers/IDs are independent layers. All labels
are escaped, including SVG metadata; source strings cannot insert markup.

Trail lines: solid detected; dashed extrapolated; dotted mixed; sparse dotted
unknown. No line bridges a continuity break. Hidden extrapolated observations
remain present in the frame's quality denominators and data exports. Empty frames
display an empty field and explicit availability warnings. Rendering never
retains a prior frame's positions. SVG has a title and coordinate/configuration
metadata; interactive controls retain English labels and text legends.
