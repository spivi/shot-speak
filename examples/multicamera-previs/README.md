# Green Light · Ensemble previs

Four stage crew approach a cue desk from separate marks. When the light changes from amber to cyan, they turn and clear the centre aisle. The 15-second cut uses six cameras across eight shots. The wide and high angles return to show how the blocking has changed.

[Play and edit Green Light in your browser](https://spivi.github.io/shot-speak/docs/previs-demo/).

## Build it locally

Run this command from the repository root with Python 3.10 or later. Open the printed `index.html` in a WebGL 2 browser. Keep the output files together for offline use.

```sh
python3 examples/multicamera-previs/build.py
```

[The scene source](build.py) supplies the crew marks, cue timing, six camera setups and cut list. Each shot views the same 24 fps timeline. The [blocking guide](../../references/previs/index.md) shows how to build an initial preview directly from Shot-speak options or a sequence.

| Starts at | Camera | What to check |
|---:|---|---|
| 0.00 s | Stage wide | Read the stage and all four starting positions. |
| 2.25 s | Console track | Follow Flo as she approaches the cue desk. |
| 4.13 s | Crossing high | See the space between Rui and Sol. |
| 6.00 s | Cue insert | See amber give way to cyan at 6.83 s. |
| 7.75 s | Crew reaction | Catch Flo and Inez turning toward the stage. |
| 9.50 s | Aisle low | Follow Rui out of the aisle. |
| 11.75 s | Crossing high | Check the centre lane from above. |
| 13.50 s | Stage wide | Confirm that the aisle is clear. |

## Try a different cut

1. Play **Edited timeline**. Switch to **Top view** to see the four paths and the aisle.
2. In **Director notes**, jump to **6.00 s**, then set **Camera** to **Crossing high**. Check how the console reads from above.
3. Select **Add camera from current view** under **Place and animate a camera**. Set a **35 mm** lens or change the camera height.
4. In **Camera ranges**, assign the new camera from **6.00** to **7.75** seconds. Use **Edited timeline** to see how it cuts to the reaction.
5. Attach a **Current subscene** note such as “Keep the cyan cue visible.” Add a **Current frame** note near **6.83 s**. Select **Replay** to review the beat.
6. Select **Download cut and notes** to save the edit as JSON. Use **×** beside the camera range to restore the planned angle.

After editing the scene source, run `python3 examples/multicamera-previs/build.py --pages` to refresh the public demo.
