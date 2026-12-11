#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Command-line interface for RootformerAnalyzer v5.5.0."""

from __future__ import annotations

import argparse
import json
import re
from rootformer_analyzer import RootformerAnalyzerV5, SarfiHomographDisambiguator, __version__


def main() -> None:
    parser = argparse.ArgumentParser(description=f"RootformerAnalyzer v{__version__} — Classical & MSA Root, Wazn & Sarfi Disambiguator")
    parser.add_argument("text", nargs="?", help="Arabic word or sentence to analyze")
    parser.add_argument("--sarfi", action="store_true", help="Also run contextual active/passive مـ participle disambiguation")
    parser.add_argument("--version", action="version", version=f"rootformer-analyzer {__version__}")
    args = parser.parse_args()

    if not args.text:
        parser.print_help()
        return

    an = RootformerAnalyzerV5()
    words = re.findall(r"[\u0621-\u064A\u0671-\u06D3\u064B-\u065F\u0670]+", args.text)
    analyses = []
    for w in words:
        r = an.analyze(w)
        analyses.append({
            "word": w,
            "root": r.get("root"),
            "wazn": r.get("wazn"),
            "abstain": bool(r.get("abstain")),
            "tier": r.get("tier"),
        })

    out = {"version": __version__, "tokens": analyses}
    if args.sarfi or len(words) > 1:
        sarfi = SarfiHomographDisambiguator()
        out["sarfi_homographs"] = sarfi.disambiguate(args.text)["resolutions"]
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
