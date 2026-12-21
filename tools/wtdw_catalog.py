#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 SillySmoll (West Tennessee Digital Wireless)
"""Keeps data/releases.json to the WTDW DM-32 image alone (tools/set_firmware.py leaves the other radios' entries the
upstream site carried) and names it WTDW DM-32."""
import json
import pathlib

p = pathlib.Path(__file__).resolve().parent.parent / "data" / "releases.json"
d = json.loads(p.read_text(encoding="utf-8"))
d["releases"] = [r for r in d["releases"] if r["board"] == "dm32" and r["variant"] == "full"
		 and r["image"].startswith("firmware/dm32/")]
for r in d["releases"]:
	r["name"] = "WTDW DM-32 " + r["version"]
p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
