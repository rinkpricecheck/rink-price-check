#!/usr/bin/env python3
"""Single-plate Bambu Studio project for the hockey-stick bracket (stick_bracket.scad).

The stick lies flat (one face on the bed) with its length along the plate's 320 mm side;
the wall flange stands next to it on its back plate with the sleeve pointing up.
Every colour part is pre-assigned to its filament.

usage: make_stick_3mf.py OUT.3mf NAME STL_DIR
       STL_DIR holds stick_black.stl, stick_yellow.stl, flange_black.stl
"""
import json
import os
import sys
import zipfile

import numpy as np

from make_3mf import COLOURS, mesh_xml, read_stl

FILAMENTS = ["black", "yellow"]
BED_X, BED_Y = 300.0, 320.0            # H2C printing with both nozzles


def stick_lay(v):      # front face down... any face: flat, then length (x) along the bed's Y
    flat = np.column_stack([v[:, 0], v[:, 2], -v[:, 1]])
    return np.column_stack([-flat[:, 1], flat[:, 0], flat[:, 2]])


def flange_lay(v):     # back plate (x = -12) on the bed, sleeve up
    return np.column_stack([v[:, 1], v[:, 2], v[:, 0]])


def main():
    out, name, d = sys.argv[1], sys.argv[2], sys.argv[3]
    items = [("stick", stick_lay, ["black", "yellow"], 115.0),
             ("flange", flange_lay, ["black"], 262.0)]   # stick x 6..224, flange x 232..292
    res, build, cfg_objs, plate, assemble = [], [], [], [], []
    nid, ident = 1, 100
    for label, lay, colours, cx in items:
        parts = []
        for c in colours:
            v, tri = read_stl(os.path.join(d, f"{label}_{c}.stl"))
            parts.append((c, lay(v), tri))
        lo = np.min([p[1].min(0) for p in parts], axis=0)
        hi = np.max([p[1].max(0) for p in parts], axis=0)
        shift = np.array([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])
        comps, cfg_parts = [], []
        for c, v, tri in parts:
            nid += 1
            res.append(f'<object id="{nid}" name="{name} - {label} - {c}" type="model">{mesh_xml(v + shift, tri)}</object>')
            comps.append(f'<component objectid="{nid}"/>')
            cfg_parts.append(f'<part id="{nid}" subtype="normal_part"><metadata key="name" value="{c}"/>'
                             f'<metadata key="extruder" value="{FILAMENTS.index(c) + 1}"/></part>')
        nid += 1
        gid = nid
        res.append(f'<object id="{gid}" name="{name} - {label}" type="model"><components>{"".join(comps)}</components></object>')
        tf = f"1 0 0 0 1 0 0 0 1 {cx:.3f} {BED_Y / 2:.3f} 0"
        build.append(f'<item objectid="{gid}" transform="{tf}" printable="1"/>')
        cfg_objs.append(f'<object id="{gid}"><metadata key="name" value="{name} - {label}"/>'
                        f'<metadata key="extruder" value="1"/>{"".join(cfg_parts)}</object>')
        ident += 1
        plate.append(f'<model_instance><metadata key="object_id" value="{gid}"/><metadata key="instance_id" value="0"/>'
                     f'<metadata key="identify_id" value="{ident}"/></model_instance>')
        assemble.append(f'<assemble_item object_id="{gid}" instance_id="0" transform="{tf}" offset="0 0 0"/>')
        size = hi - lo
        print(f"  {label}: {len(parts)} colours, {size[0]:.0f} x {size[1]:.0f} x {size[2]:.1f} mm")

    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
             'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">'
             '<metadata name="Application">BambuStudio-01.08.00.00</metadata>'
             '<metadata name="BambuStudio:3mfVersion">1</metadata>'
             f'<metadata name="Title">{name}</metadata>'
             f'<resources>{"".join(res)}</resources><build>{"".join(build)}</build></model>')
    cfg = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>' + "".join(cfg_objs) +
           '<plate><metadata key="plater_id" value="1"/><metadata key="plater_name" value="Stick bracket"/>'
           f'<metadata key="locked" value="false"/>{"".join(plate)}</plate>'
           f'<assemble>{"".join(assemble)}</assemble></config>')
    types = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
             '</Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/model_settings.config", cfg)
        z.writestr("Metadata/project_settings.config", json.dumps({
            "filament_colour": [COLOURS[c] for c in FILAMENTS],
            "filament_type": ["PLA"] * len(FILAMENTS),
            "filament_settings_id": ["Generic PLA"] * len(FILAMENTS),
            "version": "01.08.00.00",
        }, indent=4))
    print(f"{out}: {len(items)} items on 1 plate")


if __name__ == "__main__":
    main()
