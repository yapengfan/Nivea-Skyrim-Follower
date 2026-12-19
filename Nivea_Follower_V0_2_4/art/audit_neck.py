"""Read-only check of a Nivea SE 0.2.3 neck skin patch. Optional candidate NIF path."""
import hashlib
import json
import os
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
port = Path(os.environ["PORT"])
sys.path[:0] = [str(port / d) for d in ("deps", "local17", "lib/io_scene_nifly")]
import numpy as np
from pyn.pynifly import NifFile

mesh = Path("Data/meshes/Nivea01/Nivea.nif")
original = root.parent / "Nivea_Follower_V0_2_3/build" / mesh
if not original.exists():
    original = Path(os.environ["MOD"]) / Path(*mesh.parts[1:])
baseline_sha = "d467c5f763d6d182515ef5e4c26fdfd2dac266ab9a01114e0e29f816ff44f0a4"
mutable = {"NPC Head [Head]", "NPC Neck [Neck]", "NPC Spine2 [Spn2]"}


def shader(h):
    # Record numbers can change when rebuilding the palette. Check actual
    # textures separately rather than requiring the same textureSetID.
    props = h.shader.properties
    props.textureSetID = 0
    a = h.alpha_property
    return bytes(props), dict(h.textures), (a.properties.flags, a.properties.threshold) if a else None


def partition(h):
    return [(p.id, p.flags) for p in h.partitions], list(h.partition_tris)


def weights(h, names):
    a = np.zeros((len(h.verts), len(names)))
    if len(set(h.bone_names)) != len(h.bone_names) or len(h.bone_names) > 80:
        raise ValueError(f"{h.name}: invalid bone palette")
    for key, pairs in h.bone_weights.items():
        if not pairs:
            continue
        i, w = map(np.asarray, zip(*pairs))
        if (key not in h.bone_names or len(np.unique(i)) != len(i) or
                i.min() < 0 or i.max() >= len(a) or not np.isfinite(w).all() or
                w.min() < 0 or w.max() > 1):
            raise ValueError(f"{h.name}: invalid weight for {key}")
        a[i, names.index(key)] = w
    return a


def audit(candidate):
    if hashlib.sha256(original.read_bytes()).hexdigest() != baseline_sha:
        raise ValueError("0.2.3 baseline differs from the installed release")
    NifFile.Load(str(port / "lib/io_scene_nifly/NiflyDLL.dll"))
    org, out = [NifFile(str(p.resolve(strict=True))) for p in (original, candidate)]
    if org.game != out.game or [h.name for h in org.shapes] != [h.name for h in out.shapes]:
        raise ValueError("Shape list or game changed")
    binds = {n: bytes(h.get_shape_skin_to_bone(n)) for h in org.shapes for n in h.bone_names}
    errors, changed, palettes = [], {}, []
    counts = np.zeros(5, int)
    worst = 0.
    triangles = vertices = 0
    for n in binds:
        if (n not in out.nodes or bytes(org.nodes[n].transform) != bytes(out.nodes[n].transform)
                or org.nodes[n].parent.name != out.nodes[n].parent.name):
            errors.append(f"node/{n}")
    for h, k in zip(org.shapes, out.shapes):
        name = h.name
        vertices += len(k.verts)
        triangles += len(k.tris)
        for key in ("verts", "tris", "normals", "uvs", "colors"):
            if not np.array_equal(getattr(h, key), getattr(k, key)):
                errors.append(f"{name}/{key}")
        if (h.blockname != k.blockname or h.skin_instance_name != k.skin_instance_name or
                bytes(h.transform) != bytes(k.transform) or bytes(h.global_to_skin) != bytes(k.global_to_skin)):
            errors.append(f"{name}/skin")
        if shader(h) != shader(k):
            errors.append(f"{name}/shader")
        parts, tri_idx = partition(k)
        if ((parts, tri_idx) != partition(h) or parts != [(32, 257)] or
                len(tri_idx) != len(k.tris) or set(tri_idx) != {0}):
            errors.append(f"{name}/partition")
        if h.bone_names != k.bone_names:
            palettes.append(name)
        if (set(h.bone_names) ^ set(k.bone_names)) - mutable:
            errors.append(f"{name}/palette")
        for n in k.bone_names:
            if n not in binds or bytes(k.get_shape_skin_to_bone(n)) != binds[n]:
                errors.append(f"{name}/bind/{n}")
        names = sorted(set(h.bone_names) | set(k.bone_names))
        a, b = weights(h, names), weights(k, names)
        c = np.count_nonzero(b, axis=1)
        counts += np.bincount(c, minlength=5)[:5]
        err = float(np.max(abs(b.sum(axis=1) - 1)))
        worst = max(worst, err)
        if c.min() < 1 or c.max() > 4 or err > 0.0006:
            errors.append(f"{name}/weight normalization or count")
        diff = a != b
        ids = np.any(diff, axis=1)
        if ids.any():
            touched = [n for n, use in zip(names, diff.any(axis=0)) if use]
            if set(touched) - mutable:
                errors.append(f"{name}/unrelated bone weights")
            z = np.asarray(k.verts)[ids, 2]
            changed[name] = dict(count=int(ids.sum()), z=[round(float(x), 4) for x in (z.min(), z.max())],
                                 bones=touched)
    return dict(ok=not errors, sha256=hashlib.sha256(candidate.read_bytes()).hexdigest(), shapes=len(out.shapes),
                vertices=vertices, triangles=triangles, bones=len(binds), influences_0_to_4=counts.tolist(),
                max_weight_error=worst, palettes_changed=palettes, changed=changed, errors=errors)


if __name__ == "__main__":
    try:
        result = audit(Path(sys.argv[1]) if len(sys.argv) > 1 else root / "build" / mesh)
    except Exception as e:
        result = {"ok": False, "errors": [f"{type(e).__name__}: {e}"]}
    print(json.dumps(result, separators=(",", ":")))
    sys.exit(0 if result["ok"] else 1)
