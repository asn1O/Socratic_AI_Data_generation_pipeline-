#!/usr/bin/env python3
"""Generate multiple question-bank prompts and save them into a single .txt file."""

import argparse
from pathlib import Path
from typing import List, Optional

try:
    from .question_bank_generator import TOPIC_POOL, build_prompt
except ImportError:  # pragma: no cover
    from question_bank_generator import TOPIC_POOL, build_prompt


def generate_batch_prompts(
    runs: int = 5,
    count: int = 8,
    prefix: str = "b",
    start: int = 1,
    domains: Optional[List[str]] = None,
    seed: Optional[int] = None,
    out_path: str = "question_bank_prompts.txt",
) -> Path:
    """Run build_prompt multiple times with unique batch tags and write them to out_path."""
    if runs < 1:
        raise ValueError("runs must be at least 1")

    width = max(2, len(str(start + runs - 1)))
    sections: List[str] = []

    for i in range(runs):
        batch_num = start + i
        batch_tag = f"{prefix}{batch_num:0{width}d}"
        run_seed = (seed + i) if seed is not None else None
        prompt = build_prompt(
            count=count,
            batch_tag=batch_tag,
            domains=domains,
            seed=run_seed,
        ).strip()

        header = (
            "=" * 80 + "\n"
            f"PROMPT {i + 1}/{runs}  |  batch: {batch_tag}  |  questions: {count}\n"
            + "=" * 80
        )
        footer = f"--- END OF PROMPT {i + 1}/{runs} (batch: {batch_tag}) ---"
        sections.append(f"{header}\n\n{prompt}\n\n{footer}")

    target = Path(out_path)
    target.write_text("\n\n\n".join(sections) + "\n", encoding="utf-8")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run question_bank_generator multiple times and save all prompts to one .txt file."
    )
    parser.add_argument(
        "-r", "--runs", type=int, default=5,
        help="Number of prompts to generate (default: 5).",
    )
    parser.add_argument(
        "-n", "--count", type=int, default=8,
        help="Number of questions per prompt (default: 8).",
    )
    parser.add_argument(
        "--prefix", type=str, default="b",
        help="Batch tag prefix for unique question IDs (default: b -> b01, b02, ...).",
    )
    parser.add_argument(
        "--start", type=int, default=1,
        help="Starting batch number (default: 1).",
    )
    parser.add_argument(
        "-d", "--domains", nargs="+", default=None,
        help=f"Optional subset of domains. Choices: {list(TOPIC_POOL.keys())}",
    )
    parser.add_argument(
        "-s", "--seed", type=int, default=None,
        help="Optional base random seed (incremented per run for reproducibility).",
    )
    parser.add_argument(
        "-o", "--out", type=str, default="question_bank_prompts.txt",
        help="Output .txt file path (default: question_bank_prompts.txt).",
    )

    args = parser.parse_args()
    saved = generate_batch_prompts(
        runs=args.runs,
        count=args.count,
        prefix=args.prefix,
        start=args.start,
        domains=args.domains,
        seed=args.seed,
        out_path=args.out,
    )
    print(f"Saved {args.runs} prompt(s) ({args.count} questions each) to {saved}")


if __name__ == "__main__":
    main()
