# Magik Show Any

Inspect any value without breaking the chain. Magik Show Any accepts any
input type, renders a readable text description of it inside the node, and
passes the original value through unchanged on its single output. Insert it
in the middle of a connection (A → Show Any → B) to see what flows through.

## Installation

Extract `comfyui-magik-show-any` into `ComfyUI/custom_nodes/`, restart
ComfyUI, then refresh the browser (Ctrl+Shift+R if necessary).
Add **Magik → Display → Magik Show Any**.
No Python dependencies are required.

## Usage

Connect any output to **value**. The node runs on every execution even when
its output is unconnected. The **value** output returns the input object
itself — no copy, no conversion — so downstream nodes receive exactly what
upstream sent.

## What it shows

- `None`, booleans, numbers and strings are shown directly; strings are
  truncated at 30 000 characters.
- Torch tensors and numpy arrays show only their type, shape, dtype and
  device. Tensor data is never read or copied, so the display causes no
  GPU synchronization.
- Dicts, lists, tuples and sets expand up to 4 levels deep and 50 entries
  per container; deeper or larger parts show their type and size instead.
- `bytes`/`bytearray` show their length plus a short preview.
- Circular references are labeled. Custom objects are identified by their
  type without running their `__repr__`, which may be slow or huge.
- If inspection itself fails, the panel reports the failure instead of
  erroring the workflow.

Every description is capped at 30 000 characters.

## Node panel

- **Font** and **Font size** (1–128 px, default 16) restyle the display
  immediately, without rerunning.
- **node autofit** resizes the node to fit its content (width capped at
  720 px). Turn it off to set the node size manually.
- The displayed text and these settings are saved with the workflow.
- Double-click the text to open a large panel that auto-fits the font
  (8–128 px) with a Copy button.

## Implementation

`__init__.py` registers `MagikShowAny` and exposes `js/`.
`show_any.py` performs the bounded inspection and returns
`{'ui': {'text': [text]}, 'result': (value,)}`.
`js/show_any.js` creates the DOM text panel, the typography controls and the
detail dialog; only this node type is patched. The Font / Font size / node
autofit controls are frontend-only, never sent to the backend, and persist
in the workflow through node properties.

## Compatibility

The backend/ frontend contract (`ui.text` → `onExecuted`, `addDOMWidget`,
`hideOnZoom`, `getMinHeight`, `toggle` widgets) was verified against the
ComfyUI 0.47.1 backend and frontend sources. Backend requires Python 3.10+.
The display panel, sizing and dialog require the bundled JavaScript; without
it the node still executes and passes values through.

## Tests

Pure-Python unit tests, standard library only (no ComfyUI, no torch):

```
cd comfyui-magik-show-any
python3 -m unittest discover -s tests -v
```
