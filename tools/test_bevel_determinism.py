"""Run `python3 tools/test_bevel_determinism.py` with the kit's Blender on PATH."""

from hashlib import sha256
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest


# Exercise both bevel paths in a known fixture instead of executing a submitted part.
PROBE = """
import bmesh
from kit.lib.geom import add_box, add_cyl, link_mesh


def build_part():
    boxes, turned = bmesh.new(), bmesh.new()
    for i in range(12):
        x = i * .2
        add_box(boxes, (x, 0, .06), (.15, .14, .12), bevel=.008, bevel_segs=3)
        add_cyl(turned, (x, 0, .115), (x, .02, .20), .035, .028, bevel_caps=.004)
    link_mesh("boxes", boxes, "warm_walnut_wood")
    link_mesh("turned", turned, "brushed_brass")
"""


class BevelDeterminism(unittest.TestCase):
    def test_fresh_processes_export_identical_meshes(self):
        runner = Path(__file__).resolve().with_name("build_part.py")
        with TemporaryDirectory() as scratch:
            slot = Path(scratch)
            (slot / "build.py").write_text(PROBE, encoding="utf-8")
            hashes = []
            for _ in range(2):
                subprocess.run(
                    ["blender", "--background", "--threads", "2", "--factory-startup",
                     "--disable-autoexec", "--offline-mode", "--python-exit-code", "1",
                     "--python", str(runner), "--", str(slot)],
                    check=True, stdout=subprocess.DEVNULL,
                )
                result = slot / "part.gltf"
                hashes.append(sha256(result.read_bytes()).hexdigest())
                result.unlink()
        self.assertEqual(*hashes, "Beveled meshes must export identically in fresh Blender runs")


if __name__ == "__main__":
    unittest.main()
