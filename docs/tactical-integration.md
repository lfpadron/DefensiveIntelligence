# Tactical selection and explorer integration

The single match selector owns the active match. `_tactical[match_id]` stores the
verified catalogue, filters, sorted results, selected catalogue ID, margins,
window diagnostics and export state. Native persistent widgets retain compatible
settings across navigation. An unavailable match starts with its own default
state; returning restores the earlier match. No second match selector is added.

`EpisodeSelection` remains the shared receiving contract. A catalogue selection
uses the original XY domain, phase, period, frame and timestamp bounds; margins
default to 5/5 seconds, with 0/2/3/5/10/custom controls. Custom UI margins allow up
to 600 seconds, but the existing 6001-XY/1501-pose record limits still apply to the
whole requested sequence. Oversized windows fail explicitly instead of returning
a partial preview. Original phase boundaries are never edited by padding.

`Inspect indexed window` and the two **Open in ...** actions open only existing
compatible indexes, verifying the database once and then reusing the access
object. `TrackingAccess` and `PoseAccess` are used directly. F2.3 never calls an
index builder, cache worker, download function or F1 analysis. Missing cache or
data remains an explanation, not an automatic preparation action.
If an existing XY index cannot open, independent Body Pose remains available
with an explicit synchronization warning; the XY index is never repaired here.

Resolution calls the existing `resolve_episode`, which checks source endpoints,
original frame/clock consistency and period. XY and pose frame identifiers remain
distinct. Ceiling conversion of phase boundaries identifies interval membership;
exact pose/XY synchronization separately requires unique equal-period/equal-clock
observations with `2P = 5T`. No nearest-frame substitution is introduced.

Opening publishes `_episode_selections[match_id]`, pauses playback, reuses an
engine and requests navigation before navigation widgets render. Both explorers
consume the existing contract. Their compatible display widgets remain intact;
the selected interval starts at its first original record. Player skeleton (3D)
remains the Body Pose default. The selected pose source is explicit; a partial
sample never silently switches to full.

**Back to episode catalog** preserves filters, sort, selection and margins.
**Previous/Next episode** follows the current filtered order and republishes the
same margins. **Clear episode selection** clears the catalogue choice and shared
constraint; **Release shared episode** retains the catalogue choice but returns
that explorer to independent controls. The earlier Key moments picker remains
available and may explicitly replace the shared selection.

The catalogue contains no ranking of importance, rupture detection, pressure
model, orientation/scanning estimate or other F3/F4 output. Playback scheduling
is unchanged; TECH-003 and TECH-004 remain open. All paths derive from the project
or configurable external cache; no machine/user identity enters the source.
