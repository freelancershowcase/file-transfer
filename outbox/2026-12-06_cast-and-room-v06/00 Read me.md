# Cast and room v06

- `Chamber-v06-with-cast.blend`: the chamber with all three characters posed in their places. Blocking pass for positions. Split into parts; the notebook joins them.
- `Storytelling-Chamber-v06.blend`: the room on its own, with the book fixed (see below).
- `characters/`: Shahrazad v07 and Dunyazad v04 with the looser open scarf, Shahryar v03 with curly hair, trimmed beard and fixed shoulders. Standing A-pose, for animation.
- `renders/`: the three shots with the cast, and the page turn at six moments.

## The book
- Book and stand are 62% of their old size, close to a large manuscript: each page is about 40 by 47 cm.
- The content markers `Left_Rect` and `Right_Rect` now lie on the page.
- `Turning page` with `Page turn rig` (4 bones) and the action `PageTurn_LeftToRight` (24 frames, 1 s at 24 fps). The page lifts from the left and lays over to the right, as in a Persian book. The action is stored on a muted NLA track, so shots show the book at rest.
- `Page grab · hand target` follows the page's outer corner: use it as the IK target for Shahrazad's hand in Godot.

## Poses
Seated poses come from the generator's `sit_idle` clip. The sisters' legs are folded by hand to kneel on their heels. The clothes follow the body through skin weights and have not been re-simulated in these poses, so expect some clipping at the knees and hem.
