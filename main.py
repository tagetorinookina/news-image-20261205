#!/usr/bin/env python3
"""Entry point: place the pre-rendered entry image at /output/entry.png.

The artwork is produced by generate_image.py (kept alongside this
file); main.py only copies the finished PNG to the harness location.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(BASE, "image.png")
TARGET_DIR = "/output"
TARGET = os.path.join(TARGET_DIR, "entry.png")


def main():
    os.makedirs(TARGET_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)
    print(f"wrote {TARGET} ({os.path.getsize(TARGET)} bytes)")


if __name__ == "__main__":
    main()
