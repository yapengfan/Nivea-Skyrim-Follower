"""Selected numerical steps from the V5.4 to Skyrim SE port.

Inputs use game-space coordinates, matched triangle order and split UVs.
The calling exporter supplies the material masks and source correspondence.
"""
import numpy as np
from scipy.spatial import cKDTree


def game_space(vertices):
    """World positions from the evaluated frame-one Blender mesh."""
    return (np.asarray(vertices)[:, [1, 0, 2]] * [-1, 1, 1] + [-.01222, -.124, .5]) * 134


def unit(vectors):
    return vectors / np.maximum(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-15)


def face_normals(vertices, normals, skin):
    """Blend relief around the lids and lips on skin vertices only."""
    def ease(a, b, v):
        t = np.clip((v-a)/(b-a), 0, 1)
        return t*t*(3-2*t)

    x, y, z = np.asarray(vertices).T
    x = x - .12
    orbit = ease(2.75, 1.55, abs(abs(x)-2.945)) * ease(2.08, 1.16, abs(z-115.55))
    mouth = ease(2., 1., abs(x)) * ease(1.24, .46, abs(z-111.4))
    w = np.maximum(.94*orbit, .82*mouth) * np.asarray(skin, dtype=bool) * ease(.25, 2.1, y)
    smooth = unit(np.stack((x*.096, np.ones(len(x)), (z-116.05)*.065), axis=1))
    result = np.array(normals, dtype=float, copy=True)
    selected = w > 0
    amount = w[selected, None]
    result[selected] = unit(result[selected]*(1-amount) + smooth[selected]*amount)
    return result


def transfer_trim(points, original, fitted, corner_weights):
    """Interpolate shifts and skin weights from corresponding triangle pairs.

    Supply one material region per call. Both triangle arrays have shape
    (faces, 3, 3), corner_weights has shape (faces, 3, bones).
    """
    original, fitted = np.asarray(original), np.asarray(fitted)
    if original.shape != fitted.shape or original.shape[1:] != (3, 3) or not len(original):
        raise ValueError("Expected matching nonempty triangle arrays")
    if np.shape(corner_weights)[:2] != original.shape[:2]:
        raise ValueError("Expected one weight vector per corner")
    points = np.asarray(points)
    centers = original.mean(axis=1)
    tree = cKDTree(centers)
    distance, index = tree.query(points, k=list(range(1, min(7, len(centers))+1)))
    weights = (.012 + distance**2) ** -1.52
    weights /= weights.sum(axis=1, keepdims=True)

    def blend(values):
        return np.sum(values[index] * weights[:, :, None], axis=1)

    shift = blend((fitted-original).mean(axis=1))
    return points + shift, blend(np.mean(corner_weights, axis=1))


def four_influences(weights):
    """Keep up to four influences per vertex, preserving the column mapping."""
    a = np.maximum(np.asarray(weights, dtype=float), 0)
    if a.shape[1] > 4:
        np.put_along_axis(a, np.argsort(-a, axis=1)[:, 4:], 0, axis=1)
    a[a < .0002] = 0
    total = a.sum(axis=1, keepdims=True)
    if not np.isfinite(total).all() or np.any(total <= 0):
        raise ValueError("Invalid or unweighted vertex")
    return a / total


def half_safe_uv(uv):
    """Protect small UV triangles when the SSE exporter stores flipped V in binary16.

    Input and output use the original V axis and shape (faces, 3, 2).
    """
    def area(triangles):
        return np.linalg.det(triangles[:, 1:] - triangles[:, :1])

    output = np.array(uv, dtype=float, copy=True)
    raw = output * [1, -1] + [0, 1]
    half = raw.astype(np.float16).astype(float)
    exact = area(raw)
    bad = (np.abs(area(half)) < 1e-12) | (exact*area(half) < 0)
    for i in np.flatnonzero(bad):
        q = half[i].copy()
        distance = np.sum((q - np.roll(q, 1, axis=0))**2, axis=1)
        corner = (np.argmax(distance)+1) % 3
        axis = np.argmin(abs(q[corner-1] - q[corner-2]))
        for sign in (1, -1):
            q[corner, axis] = np.nextafter(np.float16(half[i, corner, axis]), np.float16(sign))
            fixed = area(q[None])[0]
            if abs(fixed) > 1e-12 and fixed*exact[i] >= 0:
                half[i] = q
                break
        else:
            raise ValueError(f"UV triangle {i} requires a new chart")
    output[bad] = half[bad]*[1, -1] + [0, 1]
    return output
