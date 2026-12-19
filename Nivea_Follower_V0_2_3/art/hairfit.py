"""HairFit 0.2.1a. Check or reconstruct only the exact reference NIF."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import numpy as np
from pyn.pynifly import NifFile

SOURCE = "FC4773A3D9C4A1AE3CB36CA163F80C1FEDD189AFF77B1DCF633B4B44824D4C16"
TARGET = "D467C5F763D6D182515EF5E4C26FDFD2DAC266AB9A01114E0E29F816FF44F0A4"
allowed = {"Niv37_face"} | {f"Niv{i}_locks" for i in range(53, 75)}


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def ease(a, b, x):
    q = ((x - a) / (b - a)).clip(0.0, 1.0)
    return q * q * (3.0 - 2.0 * q)


def norm(x):
    return np.linalg.norm(x, axis=-1)


def unit(x):
    return x / np.maximum(norm(x)[:, None], 1.0e-10)


def delta(v, j):
    x, y, z = v.T
    ax = abs(x - 0.14)
    d = np.zeros_like(v)
    # Fit the empty band between the brow and the fringe with a smooth spatial
    # field. The same displacement applies across UV islands and detail meshes.
    if j in (37, 53, 54, 56, 57, 58, 71, 72, 73, 74):
        skin = 5.61 - 0.076 * ax * ax - 0.053 * (z - 119.0) ** 2
        clearance = y - np.maximum(skin, 4.76 - 2.25 * ease(116.75, 119.0, z))
        side = ease(3.7, 6.35, ax)
        # Let the hanging central fringe follow the arc through the tips without
        # moving the orbital surface or introducing a shoulder in the silhouette.
        front = ease(114.62, 117.55, z) * ease(126.4, 120.4, z)
        front *= ease(7.68, 5.32, ax) * ease(2.58, 4.40, y)
        # Leave the original forehead, brows and loose side tips unchanged. Saturation
        # translates overlapping hair layers together instead of shrinking them.
        strength = (0.51 - 0.215 * side) * ease(0.42, 1.62, clearance) * front
        d[:, 1] -= strength
    # The six outer, sculpted ribbons have extra lift along their top arcs.
    # Feather the roots inward radially, retaining the free falls at the ends.
    if j in (63, 64, 71, 72, 73, 74):
        top = {63: 128.12, 64: 127.25, 71: 126.88, 72: 127.90, 73: 125.57, 74: 124.57}[j]
        amp = {63: 0.22, 64: 0.205, 71: 0.125, 72: 0.245, 73: 0.165, 74: 0.125}[j]
        r = unit(v - [0.14, -2.47, 118.4])
        d -= r * (amp * ease(top - 5.8, top - 1.0, z))[:, None]
    return d


def tweak(h, j, b, raw):
    v = np.array(h.verts, dtype="f")
    p = v.astype("d")
    dv = delta(p, j)
    mask = norm(dv) > 1.0e-5
    if j == 37:
        # The shell also contains detached brows and an ahoge. Lock them explicitly.
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components

        _, inv = np.unique(v.round(4), axis=0, return_inverse=True)
        a = inv.ravel()[np.array(h.tris)]
        graph = coo_matrix((np.ones(a.size), (a.ravel(), np.roll(a, 1, axis=1).ravel())))
        _, comp = connected_components(graph, directed=False)
        mask &= comp[inv.ravel()] == np.bincount(comp).argmax()
    if not np.any(mask):
        return
    # Check exact vertex stream layout against the NIF reader, never assume an
    # offset from the shape name. Preserve all original non-geometric bytes.
    off = raw.find(v[:1].tobytes())
    assert off >= 0

    def field(ty, w, shift):
        return np.ndarray(
            (len(v), w),
            dtype=ty,
            buffer=b,
            offset=off + shift,
            strides=(40, np.dtype(ty).itemsize),
        )

    xyz = field("<f4", 3, 0)
    uv = field("<f2", 2, 16)
    assert np.array_equal(xyz, v) and np.array_equal(uv, np.asarray(h.uvs)), h.name
    fn = field("u1", 3, 20)
    ft = field("u1", 3, 24)
    bx = field("<f4", 1, 12)
    by = field("u1", 1, 23)
    bz = field("u1", 1, 27)
    dec = lambda a: a.astype(float) / 127.5 - 1.0
    enc = lambda a: np.rint((a.clip(-1.0, 1.0) + 1.0) * 127.5).astype("u1")
    n = dec(fn)
    t = dec(ft)
    bit = np.c_[bx, dec(by), dec(bz)]
    assert np.allclose(n, h.normals, atol=1.0e-6)
    # Inverse transpose for custom normals, direct differential for tangent
    # frame. Preserve the original UV handedness and split normals.
    m = p[mask]
    J = np.eye(3) + np.stack(
        [(delta(m + e, j) - delta(m - e, j)) / 0.0004 for e in np.eye(3) * 0.0002], axis=-1
    )
    assert np.min(np.linalg.det(J)) > 0.35

    def times(a, x):
        return (a @ x[:, :, None])[:, :, 0]

    nn = unit(times(np.swapaxes(np.linalg.inv(J), 1, 2), n[mask]))
    tt = unit(times(J, t[mask]))
    bt = unit(times(J, bit[mask]))
    bt = unit(bt - np.sum(bt * tt, axis=1)[:, None] * tt)
    xyz[mask] = m + dv[mask]
    fn[mask] = enc(nn)
    ft[mask] = enc(tt)
    bx[mask, 0] = bt[:, 0]
    by[mask, 0] = enc(bt[:, 1])
    bz[mask, 0] = enc(bt[:, 2])
    return dict(
        moved=int(mask.sum()),
        max_delta=round(float(norm(dv).max()), 5),
        z_min=round(float(m[:, 2].min()), 4),
        z_max=round(float(m[:, 2].max()), 4),
    )


def section(v, t):
    # Intersect a ray from +Y with the actual triangles at x=2.5, z=119.
    a, b, c = v[t].transpose(1, 0, 2)
    m = np.stack((b - a, c - a), axis=2)[:, [0, 2], :]
    keep = abs(np.linalg.det(m)) > 1e-12
    rhs = [2.5, 119.0] - a[keep][:, [0, 2]]
    uv = np.linalg.solve(m[keep], rhs[..., None])[..., 0]
    y = a[keep, 1] + (uv * np.stack((b - a, c - a), axis=2)[keep, 1, :]).sum(1)
    hits = np.unique(
        np.round(y[(uv.min(1) >= -1e-8) & (uv.sum(1) <= 1.00000001) & (y > 0)], 6)
    )[::-1]
    if len(hits) != 3:
        raise ValueError(f"Section requires 3 distinct positive-y intersections, got {hits}")
    return {"surfaces_y": hits.tolist(), "clearance": round(float(hits[1] - hits[2]), 6)}


def attributes(h):
    props = h.shader.properties
    alpha = h.alpha_property.properties if h.alpha_property else None
    return {
        "shape": (
            h.blockname,
            h.skin_instance_name,
            bytes(h.transform),
            bytes(h.global_to_skin),
        ),
        "partitions": ([(p.id, p.flags) for p in h.partitions], list(h.partition_tris)),
        "weights": h.bone_weights,
        "bind": {b: bytes(h.get_shape_skin_to_bone(b)) for b in h.bone_names},
        "textures": dict(h.textures),
        "material": (bytes(props), (alpha.flags, alpha.threshold) if alpha else None),
        "uv": np.asarray(h.uvs).tobytes(),
        "triangles": np.asarray(h.tris).tobytes(),
    }


def audit(original, candidate):
    org, out = [NifFile(str(path.resolve(strict=True))) for path in (original, candidate)]
    if org.game != out.game or [h.name for h in org.shapes] != [h.name for h in out.shapes]:
        raise ValueError("Game or shape list changed")
    errors, moved = [], {}
    count = flips = collapses = 0
    for h, k in zip(org.shapes, out.shapes):
        name = h.name
        ref, target = attributes(h), attributes(k)
        errors.extend(f"{name}/{key}" for key in ref if ref[key] != target[key])
        v, w, t = map(np.asarray, (h.verts, k.verts, h.tris))
        if w.shape != v.shape or not np.isfinite(w).all():
            raise ValueError(f"{name}/bad vertices")
        count += len(t)
        d = np.linalg.norm(v - w, axis=1)
        n = np.linalg.norm(k.normals, axis=1)
        if not ((n > 0.9) & (n < 1.1)).all():
            errors.append(f"{name}/normal")
        if name == "Niv37_face":
            sections = [section(a, t) for a in (v, w)]
        if name not in allowed and not np.array_equal(h.normals, k.normals):
            errors.append(f"{name}/normals")
        if d.max() == 0:
            continue
        if name not in allowed or v[d > 0, 2].min() < 108:
            errors.append(f"{name}/out of scope")
        moved[name] = [int((d > 0).sum()), round(float(d.max()), 6)]
        e, f = [a[t[:, 1:]] - a[t[:, :1]] for a in (v, w)]
        p, q = [np.cross(j[:, 0], j[:, 1]) for j in (e, f)]
        old, new = [np.linalg.norm(j, axis=1) > 1e-9 for j in (p, q)]
        flips += int((old & new & ((p * q).sum(1) <= 0)).sum())
        collapses += int((old & ~new).sum())
    return dict(
        ok=not (errors or flips or collapses),
        shapes=len(out.shapes),
        triangles=count,
        moved_count_and_max=moved,
        new_flips=flips,
        new_collapses=collapses,
        section_before_after=sections,
        errors=errors,
    )


def reconstruct(source):
    raw = source.read_bytes()
    if digest(raw) != SOURCE:
        raise ValueError("Input does not match the 0.2.1 reference")
    nif = NifFile(str(source.resolve(strict=True)))
    assert len(nif.shapes) == 94
    result = bytearray(raw)
    for shape in nif.shapes:
        if shape.name in allowed:
            tweak(shape, int(shape.name[3:5]), result, raw)
    if digest(result) != TARGET:
        raise ValueError("Patch output differs from reference. Nothing written.")
    return result


def main():
    if not __debug__:
        raise SystemExit("Run without -O so layout checks are enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="0.2.1 NIF")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--compare", type=Path, help="Check an existing 0.2.1a NIF, read only")
    action.add_argument(
        "--write", type=Path, help="Create a new NIF, refusing an existing path"
    )
    args = parser.parse_args()
    lib = Path(os.environ["NIVEA_PYNIFLY"]) / "NiflyDLL.dll"
    NifFile.Load(str(lib.resolve(strict=True)))
    data = reconstruct(args.source)
    if args.write:
        with args.write.open("xb") as stream:
            stream.write(data)
    candidate = args.compare or args.write
    if not candidate:
        print("Verified in memory:", digest(data))
        return
    if candidate.read_bytes() != data:
        raise ValueError("Candidate differs from reconstructed output")
    result = audit(args.source, candidate)
    print(json.dumps(result, indent=2))
    if not result["ok"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
