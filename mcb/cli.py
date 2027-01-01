import argparse

from .atlas import load_demo_atlas, load_freesurfer_atlas
from .blocks import BlockModel
from .export import export_npz, export_viewer
from .params import write_template


def main(argv=None):
    p = argparse.ArgumentParser(prog="mcb", description="Braincraft: like Minecraft for the brain")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("build-demo", help="build from the bundled FreeSurfer cvs_avg35_inMNI152 aparc+aseg")
    d.add_argument("--out", default="viewer/data"); d.add_argument("--npz")
    b = sub.add_parser("build", help="build from a FreeSurfer aparc+aseg.mgz (your own subject)")
    b.add_argument("aparc_aseg"); b.add_argument("--lut"); b.add_argument("--out", default="viewer/data"); b.add_argument("--npz")
    t = sub.add_parser("param-template", help="write a blank parameter table (parameters/template.csv)")
    t.add_argument("--out", default="parameters/template.csv")
    a = p.parse_args(argv)
    if a.cmd == "param-template":
        write_template(a.out); print("wrote", a.out); return
    atlas = load_demo_atlas() if a.cmd == "build-demo" else load_freesurfer_atlas(a.aparc_aseg, a.lut)
    m = BlockModel.from_atlas(atlas)
    print(m.summary().round(1).to_string()); print(f"{m.n_blocks:,} blocks")
    export_viewer(m, a.out)
    if a.npz:
        export_npz(m, a.npz)
    print("viewer data written to", a.out)


if __name__ == "__main__":
    main()
