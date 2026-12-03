#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261203.

Copies the bundled front-page image (entry.png, composed at authoring
time from verified 3 December 2026 reporting) to /output/entry.png.

Standard library only, no network, deterministic: every run writes the
same bytes.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)


if __name__ == "__main__":
    main()
