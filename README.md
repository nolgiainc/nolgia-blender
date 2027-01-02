# NOLGIA for Blender

NOLGIA's plugin for Blender. It connects Blender on your computer to
NOLGIA, so NOLGIA Agent can look at your scene, make changes in it, render
previews and move files between Blender and your NOLGIA library. Tell it what
you want right in the NOLGIA tab, so you never need to leave NOLGIA. You can
also use Claude, Cursor, Codex or another agent with NOLGIA connected
(through NOLGIA's MCP server).

```
your agent --MCP--> mcp.nolgia.ai --> api.nolgia.ai <--(the plugin connects out)-- Blender on your computer
```

The plugin always connects out to NOLGIA; nothing connects in to your
computer. It only takes commands while you are signed in and have it switched
on, and it lists every command it runs.

## Install and use

1. Get `nolgia-blender-<version>.zip` from [nolgia.ai/plugins/blender](https://nolgia.ai/plugins/blender)
   (or the [releases](https://github.com/nolgiainc/nolgia-blender/releases) here).
   Safari unpacks a downloaded zip by itself, into a folder named up to the
   first dot (`nolgia-blender-0`): Control-click that folder, choose Compress
   and use the zip that makes.
2. In Blender, open Edit > Preferences > Get Extensions, click the small arrow
   at the top right, choose Install from Disk and pick the zip. (Dragging the
   zip into Blender works too.)
3. In the 3D Viewport, press N and open the NOLGIA tab.
4. Click Sign in. Your browser opens a NOLGIA page; check that the code
   matches the one in Blender and approve it.
5. Keep Connected on and tell NOLGIA Agent what to do in the box under
   NOLGIA Agent, then press Enter (or click Send). Each command it runs here shows up in the
   Activity list. Click Pause (or turn Connected off) to stop at any time.

When a newer version is out, the NOLGIA tab says so, with what changed. Update
opens the plugin's page on nolgia.ai, with the download and the steps, and Not
now hides the line until the next version. The plugin reads the newest version
from NOLGIA's public list when Blender starts and about every 6 hours, without
your sign in. It installs nothing by itself, and it does not look while
Blender's own Allow Online Access is off (Preferences, System).

### The chat with NOLGIA Agent

The NOLGIA Agent part of the tab is a chat with your NOLGIA Agent, which
works in this Blender through the plugin:

- Type what you want in the box and press Enter, or click Send. (Blender
  also confirms a text box when you click away from it, so that sends too.)
  Before your first message it suggests a few things to try (a click puts one
  in the box to edit; it is not sent until you press Enter).
- One message is one turn: while NOLGIA Agent works, the box waits and Stop
  ends the turn. What it does in Blender shows in Activity.
- Each reply shows what its turn cost. The line under the box gives what a
  turn typically costs on your NOLGIA Agent's model and the most a turn's own
  work is billed ("about 120 credits a turn on your model, never more than 200
  for its own work" on Claude Opus 5.5). Anything the Agent makes, such as a
  render on NOLGIA, is billed on its own.
- The chat is the same chat as on [nolgia.ai/agent](https://nolgia.ai/agent)
  ("Open this chat on nolgia.ai"), named "Blender: " and your first words.
  This Blender remembers it; New chat starts another. It is pinned to this
  Blender, so NOLGIA Agent knows the work is in this window.
- The chat needs Connected and Allow NOLGIA Agent on; the tab offers the one
  click that switches on whichever is off.
- When work NOLGIA Agent started in the background finishes after its reply,
  the chat shows one line, "Background work finished. NOLGIA is reporting
  what it produced.", and the Agent's next reply says what it produced.
- The tab shows the last three turns; the whole chat is on nolgia.ai. The
  sidebar scrolls (mouse wheel), and Settings and Activity fold away by their
  headers. Activity shows the newest six commands, or all of them.

Settings in the NOLGIA tab (also in the add-on's preferences):

- **Connected**: NOLGIA can send commands to this Blender only while this is on.
- **Allow NOLGIA Agent**: let NOLGIA Agent work here (the chat needs it), as
  well as the agent apps you run yourself.
- **Ask before running code**: show every piece of Python NOLGIA wants to run
  and wait for you to click Approve or Deny.

A request waits in the NOLGIA panel and opens a NOLGIA request window. Only a
click answers it: Approve and Deny take a click 1 second after the request
shows (in the panel they look greyed out until then), the mouse button has to
go down and up on the button after that, and Return or any other key never
answers (Return closes the window and the request keeps waiting). The
Blender console logs every answer, and every click it ignored, with its
request.
- **Sign out**: disconnect and forget the sign in on this computer.

Python that NOLGIA runs in Blender runs on your computer with your
permissions, like any add-on or script. Turn on Ask before running code if you
want to see it first.

## Tested on

- **0.2.7** (the NOLGIA tab says when a newer version is out, NOL-3286): one
  line with the version, what changed, Update and Not now. Against the mock
  API with a made up newer version. macOS 27.2 with Blender 5.2.2: the end to
  end test (32 checks) passes, the line shows, and Not now hides it. With
  Blender's Allow Online Access off, NOLGIA asks for nothing. Windows with
  Blender 5.3.1 at 150% scaling: a note of 200 characters shows in full, Not
  now still holds after a restart, the line comes back for the next version,
  and Update opens the plugin's page. In a sidebar narrower than about 290
  pixels on that screen, the word Update is cut short.
- **0.2.6** (failures in plain words, NOL-2952): when NOLGIA cannot be reached
  or refuses something, the NOLGIA tab says what happened without a status
  number or a system error; both go to the Blender console. Blender 4.2.23 LTS
  on Linux, without a window, against the mock API: the end to end test (32
  checks) passes. With nothing listening at NOLGIA's address, the tab said
  "Cannot reach NOLGIA (the connection was refused). Trying again in 1 s." and
  the console had "[Errno 111] Connection refused". Not run in a Blender with a
  window, and not yet on Windows or macOS.
- **0.2.5** (the cost line says what a turn typically costs on your model and
  the cap on a turn's own work, from nolgia-api #1378, instead of the flat
  minimum "each turn from 70 credits"): unit tests against the mock API; not
  run in Blender, and not yet on macOS.
- **0.2.4** (a save from NOLGIA Agent's own code no longer crashes Blender,
  from the plugin demo of November 1, 2026, where Blender 4.5.15 crashed
  straight after the Agent's `run` saved the file, in the same place as a
  crash on October 6): Blender 4.2 to 4.5 let go of Python's lock while an
  operator runs, and inside a context override they then use Python without
  it whenever another thread holds it. 0.2.3 pushed its undo step inside such
  an override while the heartbeat that the save asked for ran on the network
  thread. Now the undo push opens no override, and the plugin's network and
  chat threads wait (running no Python) while the Agent's code runs inside
  one; a save or open from that code sends its heartbeat after the command.
  The chat also shows work the Agent finished in the background as one line,
  never that row's text (it had shown the server's shell commands). Windows 11
  with Blender 4.5.15 LTS, with a window, against the mock API
  ([`tools/repro_save_crash.py`](tools/repro_save_crash.py)): 0.2.3 crashed
  on the first save from code (EXCEPTION_ACCESS_VIOLATION in python311.dll,
  as in the demo); 0.2.4 ran 120 saves from code and closed normally. The
  end-to-end test (32 checks) passes. On macOS it waits for its re-test.
- **0.2.3** (reconnecting, from the owner's fourth Mac test, where After
  Effects lost its connection while macOS showed another Space and was
  silent for 5 minutes; the Adobe and Photoshop plugins got the same change
  in 0.2.6 and 0.2.5): the first network failure after a working connection
  is tried again at once; after that, network failures wait at most 10 s
  (NOLGIA's own 429 and 5xx still up to 60 s); a failed heartbeat's wait ends
  as soon as a poll gets through; and a heartbeat that is due is also sent
  each time a poll comes back, since a poll's answer is network input, which
  wakes the app however slow its timers are (macOS App Nap slows an app it
  does not show). Unit tests with a relay that breaks every connection or
  refuses them for a while (after a 14 s outage: back within 3.5 s; 0.2.2 took
  7.7 to 8.1 s, and up to 60 s after a long one), and Blender 4.5.8 LTS on
  Windows 11 minimized behind that relay (results in the release notes). On
  macOS it waits for its re-test.
- **0.2.2** (a request is answered only by a deliberate click, from the
  owner's third Mac test, where a request in the Resolve plugin was approved
  with nobody clicking): Windows 11 with Blender 4.5.8 LTS, in a real Blender
  window driven by Blender's own event simulation (no input from the
  computer's mouse or keyboard). 0.2.1 approved a click 0.3 s after the
  request showed (in the window and in the panel), a press made before the
  window opened and released on Run code (Blender's popups run a button on
  a bare release), and Return in the window or over the panel's button.
  0.2.2 approved none of these, nor a press 0.3 s after the request showed
  and released at 1.5 s, and approved a click 1.5 s after it showed, in the
  window and in the panel. On macOS it waits for its re-test.
- **0.2.1** (Enter sends; the plugin reports the computer's own name, on a Mac
  the one in System Settings > General > About, and its operating system):
  Windows 11 with Blender 4.5.8 LTS, against the mock API. On macOS it waits
  for its re-test.
- **0.2.0** (the chat): Windows 11 with Blender 4.5.8 LTS, and macOS 26.6.2
  (Apple silicon) with Blender 5.2.2, against NOLGIA itself (October 29, 2026).
- **0.1.1**: Windows and macOS.

## What your agent can do

| Command | Arguments | Result |
|---|---|---|
| `info` | none | open file (name, path, unsaved changes), scene, frame range, fps, render engine and size, collections with object counts, selected and active object, cameras |
| `run` | `language: "python"`, `code`, `timeout_seconds?` | `{value, stdout, stderr}`; `value` is whatever the code puts in `result` (the code sees `bpy`, `mathutils`, `C`, `D`). A failure returns the traceback. |
| `preview` | `camera?`, `frame?`, `width?` (16 to 1920), `engine?` (`current`, `eevee`, `workbench`, `cycles`) | renders a still and uploads it: `{asset_id, width, height, mime_type, camera, frame, engine}`. A PNG, or a JPEG when the PNG would be too big for your agent to see inline (about 3.6 MB). |
| `import_asset` | `asset_id`, `as?` (`plane`, `texture`, `clip`) | brings a NOLGIA asset into the scene: GLB models as objects, images as a plane (or a texture with `as: "texture"`), video as a movie clip (or a plane), audio as a sound: `{imported: [names], kind}` |
| `export` | `format` (`png`, `mp4`, `glb`, `blend`), `frames?` (`"24"` or `"1-120"`), `filename?`, `selected_only?` (glb) | renders a still or an H.264 video at the scene's settings, or exports a GLB, and uploads it: `{asset_id, format, filename}`. `blend` saves a copy on this computer instead (next to the open file, or in Documents/NOLGIA exports while it is unsaved) and never overwrites a file: `{asset_id: null, path, note}`. Blender files are not uploaded to NOLGIA. |
| `save` | `path?` | saves the file; without `path` only to the file that is already open: `{path}` |
| `open` | `path` | opens a .blend file; asks you first when the open file has unsaved changes: `{path}` |

## Blender without a window (render machines, scripts, tests)

```sh
NOLGIA_TOKEN=nol_... blender --background shot.blend --python-expr \
  "import addon_utils; addon_utils.enable('bl_ext.user_default.nolgia', default_set=True); \
   import bl_ext.user_default.nolgia as nolgia; nolgia.serve()"
```

`serve()` connects, runs commands until the plugin is switched off (or Ctrl+C),
and returns True after a normal stop. Without a window nobody can approve
code, so the plugin refuses to connect while Ask before running code is on.

| Variable | Effect |
|---|---|
| `NOLGIA_TOKEN` | use this token instead of signing in (never saved) |
| `NOLGIA_API_URL` | API to talk to (default `https://api.nolgia.ai/v1`) |
| `NOLGIA_BRIDGE_AUTOCONNECT=1` | connect as soon as Blender starts (with a window) |
| `NOLGIA_ASK_BEFORE_RUN=0/1` | set Ask before running code |
| `NOLGIA_ALLOW_AGENT=0/1` | set Allow NOLGIA Agent |
| `NOLGIA_UPDATE_CHECK=0` | do not look for a newer version of the plugin |
| `NOLGIA_INSTANCE_ID` | fixed session id for this Blender (render farms running many Blenders) |
| `NOLGIA_EXPORT_DIR` | where `export` `blend` puts copies of unsaved files |

## Development

Everything is standard library Python. The parts that do not need Blender
live in [`core/`](core/) and have unit tests that run with
plain Python 3.10 or newer:

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
```

The end-to-end test builds the extension, installs it into a throwaway Blender
user folder (your own settings are not touched), starts the mock API from
[`tools/mock_bridge_server.py`](tools/mock_bridge_server.py), runs Blender
without a window and drives every command through it:

```sh
python3 tests/e2e_blender.py --blender /path/to/blender
```

From WSL it works with a Windows `blender.exe` too (paths go through
`wslpath`, variables through `WSLENV`).

[`tools/repro_save_crash.py`](tools/repro_save_crash.py) runs a Blender with a
window (an undo push needs one) against the mock API and sends `run` commands
that save the file from code, the step that crashed Blender 4.5 with 0.2.3. It
ignores your mouse and keyboard and never takes focus. Point `--source` at an
older checkout to see the crash:

```sh
python3 tools/repro_save_crash.py --blender /path/to/blender --runs 80
```

Build the installable zip and check it. Releases are tagged `blender-v<version>`
with the zip attached as `nolgia-blender-<version>.zip`; the website links to
that exact name.

```sh
blender --command extension build --source-dir . --output-filepath dist/nolgia-blender-0.2.7.zip
blender --command extension validate dist/nolgia-blender-0.2.7.zip
```

Run the mock API on its own:

```sh
python3 tools/mock_bridge_server.py --port 8765 --token test-token --auto-approve-after 1
```

The wire format is the NOLGIA API's `/bridge/*` endpoints (`api/openapi.yaml`,
`internal/handlers/bridge.go`); the mock follows the same rules.

## This repository

| Path | What it holds |
|---|---|
| [`__init__.py`](__init__.py), [`ui.py`](ui.py), [`ops.py`](ops.py), [`runtime.py`](runtime.py), [`blender_manifest.toml`](blender_manifest.toml) | The Blender extension (this folder is the extension: `blender --command extension build --source-dir .`) |
| [`core/`](core/) | The parts that do not need Blender (protocol client, sign in, commands, the chat); NOLGIA for DaVinci Resolve keeps a copy of it |
| [`tests/`](tests/) | Unit tests and the end-to-end test |
| [`presets/blender/`](presets/blender/) | The Film assistant workflows for Blender and the rules they share |
| [`tools/mock_bridge_server.py`](tools/mock_bridge_server.py) | An in-memory mock of the NOLGIA API that the tests run against |

The mock API is the same file in every NOLGIA plugin repository ([Blender](https://github.com/nolgiainc/nolgia-blender), [After Effects, Premiere Pro and Illustrator](https://github.com/nolgiainc/nolgia-adobe), [Photoshop](https://github.com/nolgiainc/nolgia-photoshop) and [DaVinci Resolve](https://github.com/nolgiainc/nolgia-resolve));
copy a change to it into the others.

This plugin used to live in the `blender/` folder of
[nolgiainc/nolgia-plugins](https://github.com/nolgiainc/nolgia-plugins), with
the other NOLGIA plugins. On October 16, 2026 it moved here with its history,
its branches and its releases. The releases on nolgia-plugins stay where they
are, so links to them keep working. Issues and pull requests belong here.

## License

GPL-3.0-or-later ([`LICENSE`](LICENSE)).
