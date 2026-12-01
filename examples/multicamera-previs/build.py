"""Build the ensemble rehearsal as an offline studio or as the GitHub Pages demo."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import previs_studio as studio

FPS = 24
FRAMES = 360
BRIEF = (
    "Green Light. Four stage crew approach a cue console from separate marks. "
    "When the signal changes, they clear the centre aisle."
)

# Marks are [frame, X across the stage, Z along it, facing in degrees].
CREW = [
    ("Flo", (0.88, 0.55, 0.20), 1.72, [
        (0, -4.3, 1.55, 0), (54, -3.6, 1.35, 26), (120, -2.25, 0.14, 45),
        (178, -2.20, 0.14, 40), (220, -2.20, 0.14, 85), (359, -2.20, 0.14, 85),
    ]),
    ("Inez", (0.25, 0.7, 0.81), 1.76, [
        (0, -3.85, -2.7, -9), (90, -2.6, -2.35, -24), (169, -1.82, -1.82, -28),
        (207, -1.82, -1.82, 42), (287, -3.35, -2.05, 160), (359, -3.35, -2.05, 65),
    ]),
    ("Sol", (0.66, 0.49, 0.77), 1.68, [
        (0, 4.45, 0.67, 175), (70, 3.59, 0.46, 155), (146, 2.4, -0.47, 130),
        (196, 2.40, -0.47, 124), (238, 2.40, -0.47, 85), (324, 3.0, -1.8, 65),
        (359, 3.0, -1.8, 65),
    ]),
    ("Rui", (0.78, 0.82, 0.67), 1.85, [
        (0, 1.74, 2.18, 170), (66, 1.43, 2.0, 160), (118, 0.58, 1.55, 165),
        (166, 0.02, 1.02, 120), (211, 0.02, 1.02, 82), (303, 1.24, -1.47, 70),
        (359, 1.24, -1.47, 70),
    ]),
]

# Camera keys use [frame, eye in X/Y/Z, aim in X/Y/Z, focal length in mm].
CAMERAS = [
    ("Stage wide", [(0, (0.3, 3.05, 8.8), (0, 0.95, -0.75), 26)]),
    ("Console track", [
        (54, (-4.0, 1.55, 4.35), (-3.40, 1.0, 1.20), 34),
        (98, (-3.15, 1.66, 3.55), (-2.66, 1.01, 0.55), 34),
    ]),
    ("Crossing high", [(0, (0.15, 6.75, 3.90), (-0.22, 0.42, -0.97), 24)]),
    ("Cue insert", [(0, (-1.85, 2.47, 1.31), (-1.50, 1.16, -0.42), 42)]),
    ("Crew reaction", [(0, (-3.42, 1.95, 3.1), (-1.10, 1.21, -1.05), 33)]),
    ("Aisle low", [
        (228, (3.87, 1.16, 4.43), (0.95, 1.05, 0.41), 28),
        (281, (3.74, 1.29, 3.54), (1.55, 1.16, -0.98), 28),
    ]),
]
CUTS = [
    (0, 0, "Establish all four crew and the centre aisle."),
    (54, 1, "Track Flo approaching the cue desk."),
    (99, 2, "Separate Rui and Sol's paths in depth."),
    (144, 3, "Hold the console as amber changes to cyan."),
    (186, 4, "Catch Flo and Inez turning toward the stage."),
    (228, 5, "Follow Rui out of the aisle with Sol on the right."),
    (282, 2, "Check the centre lane from above."),
    (324, 0, "Return wide on the open aisle."),
]


def blend(keys, frame):
    for left, right in zip(keys, keys[1:]):
        start, end = left[0], right[0]
        if frame <= end:
            t = max(0, (frame - start) / (end - start))
            t = t * t * (3 - 2 * t)
            return [round(a + (b - a) * t, 4) for a, b in zip(left[1:], right[1:])]
    return list(keys[-1][1:])


def stage_point(x, y, z):
    return [x, -z, y]


def crew_member(name, rgb, height, marks):
    track = [blend(marks, frame) for frame in range(FRAMES)]
    positions = [stage_point(x, 0, z) for x, z, _ in track]
    return {
        "id": name, "rgb": rgb, "height": height, "shape": "person",
        "facing_deg": track[0][2], "at": positions[0], "track": positions,
        "facingTrack": [yaw for _, _, yaw in track],
    }


def camera_samples(keys):
    samples = [(frame, *stage_point(*eye), *stage_point(*aim), lens, 0) for frame, eye, aim, lens in keys]
    return [blend(samples, frame) for frame in range(FRAMES)]


def box(name, x, z, width, depth, height, y=0, shade="prop", signal=None):
    unit = {"name": name, "type": "box", "at": stage_point(x, y, z), "size": [width, depth, height], "shade": shade}
    if signal:
        color, start, end = signal
        unit["signal"] = {"color": color, "from": start, "to": end}
    return unit


def scene():
    cameras = [{"name": name, "samples": camera_samples(keys)} for name, keys in CAMERAS]
    cuts = [{"frame": frame, "camera": camera, "detail": action} for frame, camera, action in CUTS]
    stage = [
        box("Cue desk base", -1.56, -0.42, .38, .38, .97, shade="dark"),
        box("Cue desk", -1.56, -0.42, .88, .49, .2, y=.97),
        box("Amber indicator", -1.75, -0.41, .31, .29, .038, y=1.17, signal=(0xff831d, 138, 164)),
        box("Cyan indicator", -1.37, -0.41, .31, .29, .038, y=1.17, signal=(0x4df3ef, 164, FRAMES)),
        box("Left wing", -4.1, -4.2, 3.08, .28, 2.95, shade="dark"),
        box("Right wing", 4.1, -4.2, 3.08, .28, 2.95, shade="dark"),
        box("Stage threshold", 0, -4.21, 5.07, .29, .16, shade="prop"),
        *[box("Aisle tape", x, -0.99, .043, 5.20, .014, shade="prop") for x in (-.83, .83)],
        *[box("Crew mark", x, z, .40, .08, .018, shade="prop") for x, z in ((-2.2,.14),(-3.35,-2.05),(3,-1.8),(1.24,-1.47))],
    ]
    plan = {
        "fps": FPS, "frames": FRAMES, "resolution": [1280, 720], "floor_half": 9,
        "camera": {"samples": cameras[1]["samples"], "sensor_mm": 36},
        "cameras": cameras, "cuts": cuts, "subjects": [crew_member(*member) for member in CREW],
        "set": stage, "props": [], "summary": "Four crew. Six cameras. Seven cuts.", "notes": [],
    }
    payload = {"schema": 1, "brief": BRIEF, "options": [{
        "id": "A", "title": "Green Light", "lightKey": "hard_backlight", "plan": plan,
        "direction": "Watch the four paths, the console cue, and the open aisle in the last wide.",
    }]}
    return {**payload, "revision": studio.source_digest(payload)}


def pages(payload, check):
    target = ROOT / "docs" / "previs-demo"
    html = (studio.ASSETS / "index.html").read_text(encoding="utf-8")
    for name in ("studio.css", "studio.js"):
        html = html.replace(f'="{name}"', f'="../../scripts/studio/{name}"')
    source = json.dumps(payload, separators=(",", ":"), ensure_ascii=True)
    for name, value in {"index.html": html, "plan-data.js": f"window.previsData = {source};\n"}.items():
        path = target / name
        if check:
            if not path.is_file() or path.read_text(encoding="utf-8") != value:
                raise SystemExit(f"{path.relative_to(ROOT)} is stale. Run examples/multicamera-previs/build.py --pages.")
        else:
            path.write_text(value, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pages", action="store_true", help="Refresh the public demo.")
    mode.add_argument("--check", action="store_true", help="Check the public demo matches this source.")
    parser.add_argument("--out", type=Path, default=ROOT / "shotspeak_out" / "multicamera-previs")
    args = parser.parse_args()
    payload = scene()
    if args.pages or args.check:
        pages(payload, args.check)
    else:
        studio.write_studio(payload, args.out)
        print(args.out / "index.html")
