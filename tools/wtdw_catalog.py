#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 SillySmoll (West Tennessee Digital Wireless)
"""Keeps data/releases.json to the WTDW DM-32 image alone (tools/set_firmware.py leaves the other radios' entries the
upstream site carried) and names it WTDW DM-32; the flasher lists the DM-32UV alone."""
import json
import pathlib

p = pathlib.Path(__file__).resolve().parent.parent / "data" / "releases.json"
d = json.loads(p.read_text(encoding="utf-8"))
d["releases"] = [r for r in d["releases"] if r["board"] == "dm32" and r["variant"] == "full"
		 and r["image"].startswith("firmware/dm32/")]
for r in d["releases"]:
	r["name"] = "WTDW DM-32 " + r["version"]
p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

# The flasher's radio list: the DM-32UV alone (the app carries no firmware for the others)
r = p.parent / "radios.json"
d = json.loads(r.read_text(encoding="utf-8"))
d["radios"] = [x for x in d["radios"] if x.get("id") == "dm32"]
r.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

# No bench images (extended FM / TX): the upstream ones aren't WTDW builds and aren't carried
(p.parent / "extended-radio.json").write_text("{}\n", encoding="utf-8")

# No language packs: those were built for the upstream images; the WTDW build is English itself (languages.js)
(p.parent / "firmware-languages.json").write_text("{}\n", encoding="utf-8")
