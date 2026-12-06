"""Deterministic Blender runner for cozy-cafe-kit build.py scripts."""
import argparse
import base64
import hashlib
import importlib.util
import json
import mimetypes
import pathlib
import sys
import tempfile
from urllib.parse import unquote

import bpy

sys.dont_write_bytecode = True

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _export_embedded_gltf(out_gltf: pathlib.Path, allowed_sha256: dict) -> None:
    if out_gltf.suffix.lower() == ".glb":
        bpy.ops.export_scene.gltf(
            filepath=str(out_gltf),
            export_format="GLB",
            export_image_format="AUTO",
            export_yup=True,
            export_apply=True,
            export_texcoords=True,
            export_normals=True,
            export_materials="EXPORT",
            export_cameras=False,
            export_lights=False,
        )
        return

    with tempfile.TemporaryDirectory(dir=str(out_gltf.parent)) as tmp_dir:
        tmp_path = pathlib.Path(tmp_dir)
        tmp_root = tmp_path.resolve()
        sep_gltf = tmp_path / "export.gltf"
        bpy.ops.export_scene.gltf(
            filepath=str(sep_gltf),
            export_format="GLTF_SEPARATE",
            export_image_format="AUTO",
            export_yup=True,
            export_apply=True,
            export_texcoords=True,
            export_normals=True,
            export_materials="EXPORT",
            export_cameras=False,
            export_lights=False,
        )
        doc = json.loads(sep_gltf.read_text(encoding="utf-8"))

        def _resolve_tmp_uri(uri: str) -> pathlib.Path:
            resolved = (tmp_path / unquote(uri)).resolve()
            if not resolved.is_relative_to(tmp_root):
                raise ValueError(f"Refusing URI outside export temp dir: {uri}")
            return resolved

        for buf in doc.get("buffers") or []:
            uri = buf.get("uri")
            if isinstance(uri, str) and not uri.startswith("data:"):
                raw = _resolve_tmp_uri(uri).read_bytes()
                buf["uri"] = "data:application/octet-stream;base64," + base64.b64encode(raw).decode("ascii")

        for img in doc.get("images") or []:
            uri = img.get("uri")
            if isinstance(uri, str) and not uri.startswith("data:"):
                img_path = _resolve_tmp_uri(uri)
                mime = img.get("mimeType") or mimetypes.guess_type(img_path.name)[0] or "image/jpeg"
                raw = img_path.read_bytes()
                sha = hashlib.sha256(raw).hexdigest()
                if allowed_sha256 and sha not in allowed_sha256:
                    raise RuntimeError(f"Texture {uri} SHA-256 {sha} is not in kit/materials/manifest.json")
                img["mimeType"] = mime
                img["uri"] = f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")

        out_gltf.write_text(json.dumps(doc, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description="Build a cozy-cafe-kit slot into glTF/GLB.")
    parser.add_argument("slot_dir", help="Slot directory containing build.py")
    parser.add_argument("out_pos", nargs="?", help="Optional positional output glTF path")
    parser.add_argument("--out", dest="out_flag", help="Output glTF path")
    ns = parser.parse_args(argv)

    out_arg = ns.out_flag if ns.out_flag and not ns.out_pos else (ns.out_pos if ns.out_pos and not ns.out_flag else None)
    if not out_arg:
        out_arg = str(pathlib.Path(ns.slot_dir) / "part.gltf")

    slot_dir = pathlib.Path(ns.slot_dir).resolve()
    out_gltf = pathlib.Path(out_arg).resolve()
    build_py = slot_dir / "build.py"
    if not build_py.is_file():
        raise SystemExit(f"Missing {build_py}")

    manifest_path = REPO_ROOT / "kit" / "materials" / "manifest.json"
    allowed_sha256 = {}
    if manifest_path.is_file():
        allowed_sha256 = json.loads(manifest_path.read_text(encoding="utf-8")).get("allowed_sha256", {})

    bpy.ops.wm.read_factory_settings(use_empty=True)
    spec = importlib.util.spec_from_file_location("slot_build", str(build_py))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if hasattr(mod, "build_part") and callable(mod.build_part):
        mod.build_part()
    elif hasattr(mod, "build") and callable(mod.build):
        mod.build()
    else:
        raise RuntimeError(f"{build_py} must define build_part() or build()")

    out_gltf.parent.mkdir(parents=True, exist_ok=True)
    _export_embedded_gltf(out_gltf, allowed_sha256)
    print(f"BUILT_GLTF {out_gltf} ({out_gltf.stat().st_size / 1024.0:.1f} KiB)")


if __name__ == "__main__":
    main()
