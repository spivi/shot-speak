# Browser blocking previs

Use previs.js to review camera options or an edited sequence. It runs offline in a WebGL 2 browser.
Start with the [runnable multicamera example](../../examples/multicamera-previs/README.md) to try the full workflow.

```sh
python3 scripts/shotspeak.py previs --options PATH/options.json
python3 scripts/shotspeak.py previs --options PATH/options.json --sequence PATH/sequence.json
```

Open the printed `index.html`. Scrub to the moment you want to inspect. Choose a camera or the top view.
Human stand-ins show eyes and a facing arrow. The arrow turns with the stand-in.
Open **Place and animate a camera**. Select **Add camera from current view** to create a separate camera.
Set its lens, XYZ position, pan, tilt, and roll. Save keyframes to animate that camera.
In **Camera ranges**, select which camera plays between two times. A new assignment replaces overlapping frames.
Select the **×** beside a range to restore the original camera for those frames.
The **Light** control compares lighting studies without changing the pose.
Add a director note to the current subscene or frame. Use **Replay** on a subscene note to review that section of the edited cut.
Select **Download cut and notes** to export the camera ranges, custom cameras, keyframes, and notes as JSON.
Subscene notes include a name and frame range.

The studio uses the numeric plan from the selected option. Coverage cameras share one cast and prop timeline.
The browser uses simple stand-ins and stages. Review provider attachments under the production's normal approval rules.
The `studio-plan.json` file contains the scene and camera data. The `previs.json` manifest records the studio file hashes.
Keep the generated studio files in the same folder when you move the preview.

## Archived examples

- [Routes](routes.md): Read to reproduce archived Blender renders.
- [Scene contents](scene.md): Read for the shared geometric solver.
- [Legacy outputs](outputs.md): Read for the archived stills and file manifest.
- [Review and limits](show-and-limits.md): Read before attaching layout media.
