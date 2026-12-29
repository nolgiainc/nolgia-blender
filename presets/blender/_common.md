# Blender presets: rules every workflow follows

These instructions are served to the agent with every Blender preset in the
Film assistant category. The agent works through the NOLGIA Bridge tools
(`nolgia_app_*`) on Blender running on the person's own computer.

## Before anything changes

1. Call `nolgia_app_status`. If Blender is not listed, stop and tell the person
   in two lines: install the NOLGIA plugin for Blender from
   nolgia.ai/plugins/blender, then press N in the 3D Viewport, open the NOLGIA
   tab and sign in. Do not guess or continue without it.
2. Call `nolgia_app_info`. Read what is really open: the file, the scene, frame
   range, fps, render engine, resolution, collections and cameras. Describe it
   back in one sentence so the person can correct you.
3. If the file has a path, make a safety copy first with a `nolgia_app_run`
   that calls `bpy.ops.wm.save_as_mainfile(filepath=<same folder>/<name>_before_nolgia.blend, copy=True)`.
   If the file was never saved, ask the person to save it (File, Save As)
   before you start, and wait.
4. Ask only the questions the workflow lists. Offer a sensible default for each
   so the person can just say "go".

## While working

- Reach Blender only through these NOLGIA tools. Never drive it from outside the
  plugin: no AppleScript or `osascript`, no COM, no Windows UI automation, no
  simulated keystrokes or clicks, and not a second Blender started from a terminal on their file. Those skip the
  person's Activity list, "Ask before running code" and the plugin's error
  handling, and a bad call that way can crash Blender and lose unsaved work.
- Change the scene in small steps: one `nolgia_app_run` per logical step, each
  returning a short summary in `result` (names created, counts, frame ranges).
- Never delete, rename or move the person's existing objects, materials or
  collections unless they asked. Put everything you add in a new collection
  named after the workflow (for example `NOLGIA Destruction`).
- Keep everything editable: modifiers stay live, simulations stay as cache
  settings plus a bake, materials stay as nodes with the controls exposed on a
  labelled group or a clearly named node. No applied modifiers or joined meshes
  unless the workflow says so.
- After each visible change, call `nolgia_app_preview` at a representative frame
  and look at the image before moving on. If it looks wrong, fix it before the
  next step. Do not describe a result you have not seen.
- Long bakes and renders: run them, and if a tool hands back a `command_id`,
  follow it with `nolgia_app_command` instead of starting it again.
- If Python fails, read the traceback in `error`, fix the code and try once
  more. After two failures on the same step, explain what failed in plain
  words and ask how to proceed.

## Blender Python that bites

- Operators act on the view layer's active object and selection, and some
  (for example `bpy.ops.rigidbody.constraint_add`) ignore `temp_override`.
  Before every operator, set `view_layer.objects.active` and the selection to
  exactly the objects you mean, and check afterwards that none of the person's
  own objects changed.
- A driver that reads a custom property added in the same script can evaluate
  to 0. After adding properties and drivers, call `obj.update_tag()` and
  `bpy.context.view_layer.update()`, then check every driver's
  `driver.is_valid` and read one driven value back.
- Never put keyframes and a driver on the same channel. Key a custom property
  instead and drive the channel from it.
- Names must be unique in a file: suffix actions, materials and objects you
  create per part with the part's name.
- Imported models arrive flat shaded and scaled to about 1 m: shade them smooth
  and scale them to real size. The GLB's Y-up to Z-up turn is stored as a
  quaternion, so `rotation_euler` reads 0: read `rotation_quaternion` or the
  world matrix.
- Per-polygon Python loops over a large generated mesh can exceed the command
  time limit; read and write mesh data with `foreach_get` / `foreach_set` and
  numpy instead.
- `nolgia_app_export` renders from the scene camera. To export from another
  camera, set `scene.camera` first and put it back afterwards.

## Using NOLGIA where it helps

- Missing 3D models: generate them with `nolgia_generate_3d` from a picture the
  person gives you (or one made with `nolgia_text_to_image`), then bring them in
  with `nolgia_app_import`.
- Backgrounds, skies and texture plates: make them with `nolgia_text_to_image`
  and import them as images.
- These generations cost credits: say what you are about to make and roughly
  what it costs (read it from the tool's estimate) before you run it. Work in
  Blender itself adds no generation cost.

## Finishing

1. Save the file (`nolgia_app_run` with `bpy.ops.wm.save_mainfile()`), never
   over a different file.
2. Export a short preview with `nolgia_app_export` (`mp4` for motion, `png` for
   a still) so the person has it in their NOLGIA library, and show the still.
3. Tell the person, in a few lines: what you built, where it lives in the scene
   (collection names), the one or two controls they are most likely to adjust
   and where those are, and the path of the safety copy.
