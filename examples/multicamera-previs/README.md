# Multicamera previs

A courier crosses an empty room. Start wide, move to a side tracking shot, and finish wide. Try a different camera for the middle of the cut.

## Build the scene

Run these commands from the repository root. Use Python 3.10 or later and a browser with WebGL 2.
The commands run offline and need no account or API key.

```sh
python3 scripts/shotspeak.py plan \
  --phrase 'Show a courier crossing an empty room from several camera angles' \
  --subject 'one courier' \
  --action 'walks across the room from left to right' \
  --setting 'an empty room with a tall doorway' \
  --techniques tracking_side,locked_wide,top_down \
  --count 3 --out shotspeak_out/multicamera-previs

python3 scripts/shotspeak.py sequence \
  --options shotspeak_out/multicamera-previs/options.json \
  --pick A --pattern coverage --seconds 8 \
  --anchor 'the doorway' \
  --beats 'the wide shot establishes the crossing; the side camera tracks the courier; the close shot follows the stride; the profile shows where the courier is looking; the wide shot finishes the crossing'

python3 scripts/shotspeak.py previs \
  --options shotspeak_out/multicamera-previs/options.json \
  --sequence shotspeak_out/multicamera-previs/sequence.json
```

Open `shotspeak_out/multicamera-previs/previs/index.html` from disk. Keep the files in `previs/` together.
The 5 cameras cover the same moving stand-in. The sequence uses these cuts at 24 frames per second.

| Time in the sequence | Camera | What to check |
|---|---|---|
| 0 to 1.6 s | the place | Read the room and see which way the courier travels. |
| 1.6 to 4.0 s | the move | Compare the side tracking shot with the wide shot. |
| 4.0 to 5.2 s | the detail | Decide if a wider frame would keep more of the room in view. |
| 5.2 to 6.8 s | the reaction | Check the profile and screen direction. |
| 6.8 to 8.0 s | the end | Check where the courier ends the crossing. |

The studio rounds cut times to the nearest frame. The shot text in `sequence.md` describes the planned performance.
The studio uses a moving stand-in to show position and timing.

## Try a new cut

1. In **Director notes**, select the cut at **4.00 s**. Set **Camera** to **the place** to see the same moment from the wide camera.
2. Open **Place and animate a camera** and click **Add camera from current view**. Choose a **35 mm** lens preset and save a keyframe.
3. Open **Camera ranges**. Enter **4** and **5.2** for the start and end. Select the new custom camera and click **Apply range**.
4. Use **Edited timeline** to play the cut. At **4.00 s**, switch **Light** presets to compare the lighting at the same position.
5. Add a **Current subscene** note such as "Keep the doorway in view." Use **Replay** to watch the subscene with the edit.
6. Add a **Current frame** note at a specific frame. Click **Download cut and notes** to save `previs-A-edit.json`.
7. Click **×** beside the custom range to restore the original camera in that part of the cut.

The JSON contains the custom cameras, keyframes, assigned ranges and notes. Download it before removing the range to keep that edit.
For more controls and file details, see the [browser blocking guide](../../references/previs/index.md).
