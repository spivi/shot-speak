"""Publish sampled blocking plans as an offline previs.js studio."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import shutil

import previs as P

ASSETS = Path(__file__).resolve().with_name("studio")
ARTIFACTS = ("index.html", "studio.css", "studio.js", "THREE-LICENSE", "plan-data.js", "studio-plan.json")
USE_RULE = "Use the studio to review framing, lens, camera path, and positions. Lighting and stand-ins are layout studies."


def source_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _scaled_sequence(option, context, sequence, size):
    """Sample one performance and place each coverage camera on its timeline."""
    shots = sequence.get("shots")
    if sequence.get("picked") != option["label"] or not isinstance(shots, list) or not shots:
        raise P.PrevisError("Sequence must use a hero option in this options file and contain shots.")
    seconds = sequence["seconds"]
    if not 4 <= seconds <= 30:
        raise P.PrevisError("Sequence length must be 4 to 30 seconds.")
    hero = copy.deepcopy(option)
    hero["previs"] = {**hero.get("previs", {}), "duration": seconds}
    plan = P.solve(hero, context, size)
    plan["cameras"], plan["cuts"] = [], []
    prior = 0
    for number, shot in enumerate(shots):
        start, end = (round(shot[key] * plan["fps"]) for key in ("start_s", "end_s"))
        if start != prior or not start < end <= plan["frames"]:
            raise P.PrevisError("Sequence shots must be consecutive and match the sequence duration.")
        prior = end
        name = shot.get("role") or f"Shot {number + 1}"
        if shot.get("hero"):
            samples = plan["camera"]["samples"]
        else:
            base = P.parse_lens(shot.get("size_lens", ""))[0]
            size_label = shot.get("size_lens", "").lower()
            if "close" in size_label or "insert" in size_label:
                distance, height, aim, side = 2.6, 1.47, 1.35, 55
            elif "wide" in size_label:
                distance, height, aim, side = 7.3, 2.3, .9, 88
            else:
                distance, height, aim, side = 4.3, 1.69, 1.13, 66
            offset_x, offset_y, _ = P._polar(side, distance, height)
            tracks = [subject.get("track") or [subject["at"]] * plan["frames"] for subject in plan["subjects"]]
            samples = []
            for positions in zip(*tracks):
                x, y, z = [sum(axis) / len(positions) for axis in zip(*positions)]
                samples.append([P.r4(x + offset_x), P.r4(y + offset_y), height,
                                P.r4(x), P.r4(y), P.r4(z + aim), base, 0])
        plan["cuts"].append({"frame": start, "camera": number, "detail": shot.get("beat", "")})
        plan["cameras"].append({"name": name, "samples": samples})
    if prior != plan["frames"]:
        raise P.PrevisError("Sequence shots do not cover the full timeline.")
    return plan


def package(doc, only=None, size=P.DEFAULT_LONG_EDGE, sequence=None):
    context = {key: doc.get(key, "") for key in ("subject", "action", "setting", "aspect")}
    options = []
    for option in doc["options"]:
        if (only and option["label"] not in only) or (sequence and option["label"] != sequence["picked"]):
            continue
        plan = _scaled_sequence(option, context, sequence, size) if sequence else P.solve(option, context, size)
        if not sequence:
            # Preserve the solver's exact recommended samples and expose coverage from the same action.
            center = plan["subjects"][0]
            track = center.get("track") or [center["at"]] * plan["frames"]
            plan["cameras"] = [
                {"name": "Recommended camera", "samples": plan["camera"]["samples"]},
                {"name": "Wide coverage", "samples": [[x + 3.0, y - 7.1, 2.2, x, y, z + .9, 29, 0] for x, y, z in track]},
                {"name": "Side coverage", "samples": [[x, y - 4.9, 1.46, x, y, z + 1.08, 38, 0] for x, y, z in track]},
            ]
        options.append({"id": option["label"], "title": sequence["pattern_name"] if sequence else option["pro_term"],
                        "direction": (sequence["plain"] if sequence else option["movement"] + " " + option["placement"]),
                        "lightKey": option.get("light", {}).get("key"), "plan": plan})
    if not options:
        raise P.PrevisError("The selected options do not contain a plan for this preview.")
    payload = {"schema": 1, "brief": doc.get("phrase", ""), "options": options}
    return {**payload, "revision": source_digest(payload)}


def publish(doc, out, only=None, size=P.DEFAULT_LONG_EDGE, sequence=None):
    return write_studio(package(doc, only, size, sequence), out)


def write_studio(payload, out):
    """Write the offline studio for a sampled plan."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name in ARTIFACTS[:4]:
        shutil.copyfile(ASSETS / name, out / name)
    source = json.dumps(payload, indent=2, ensure_ascii=True)
    (out / "studio-plan.json").write_text(source + "\n", encoding="utf-8")
    (out / "plan-data.js").write_text("window.previsData = " + source + ";\n", encoding="utf-8")
    files = [{"role": "studio" if name == "index.html" else "studio_data", "path": name,
              "sha256": P.sha256_file(out / name), "bytes": (out / name).stat().st_size} for name in ARTIFACTS]
    manifest = {"schema": 1, "tool": "shot-speak", "route": "browser", "revision": payload["revision"],
                "use": USE_RULE, "options": [
                    {"label": item["id"], "pro_term": item["title"], "status": "ok",
                     "frames": item["plan"]["frames"], "fps": item["plan"]["fps"],
                     "summary": item["plan"]["summary"], "notes": item["plan"]["notes"], "files": files}
                    for item in payload["options"]]}
    (out / "previs.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest
