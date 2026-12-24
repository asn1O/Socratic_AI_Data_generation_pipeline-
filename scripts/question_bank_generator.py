import argparse
import random
from pathlib import Path
from typing import Dict, List, Optional, Tuple


DOMAIN_PREFIX: Dict[str, str] = {
    "computer_science": "cs",
    "mathematics": "math",
    "physics": "phy",
    "chemistry": "chem",
    "history": "hist",
    "civics": "civ",
    "geography": "geo",
    "mental_ability": "mat",
}

TOPIC_POOL: Dict[str, List[str]] = {
    "computer_science": [
        "DSA - Time and space complexity (Big-O intuition)",
        "DSA - Recursion and call stack tracing",
        "DSA - Arrays vs linked lists trade-offs",
        "DSA - Stacks and queues applications",
        "DSA - Binary search invariants and boundary conditions",
        "DSA - Binary Search Trees (BST) operations and properties",
        "DSA - Hashing, collisions, and load factor",
        "DSA - Greedy vs Dynamic Programming intuition",
        "OS - Processes vs threads and shared memory",
        "OS - CPU scheduling algorithms (FCFS, SJF, Round Robin)",
        "OS - Deadlock conditions and prevention",
        "OS - Virtual memory, paging, and page replacement",
        "OS - Race conditions, mutexes, and semaphores",
        "DBMS - Candidate keys, primary keys, and foreign keys",
        "DBMS - Normalization (1NF, 2NF, 3NF, BCNF)",
        "DBMS - SQL joins, GROUP BY, and HAVING behavior",
        "DBMS - ACID properties and transaction anomalies",
        "DBMS - Indexing and B+ tree lookup intuition",
        "Networks - TCP vs UDP trade-offs and reliability",
        "Networks - HTTP, DNS resolution, and client-server flow",
        "Architecture - CPU cache locality, hits, and misses",
        "Architecture - Binary, two's complement, and Boolean logic",
    ],
    "mathematics": [
        "CBSE 9-12 - Quadratic equations and nature of roots",
        "CBSE 9-12 - Arithmetic and Geometric Progressions (AP/GP)",
        "CBSE 9-12 - Trigonometry identities and heights/distances",
        "CBSE 9-12 - Coordinate geometry (lines, slopes, circles)",
        "CBSE 9-12 - Permutations and combinations (counting constraints)",
        "CBSE 9-12 - Conditional probability and Bayes' theorem",
        "CBSE 9-12 - Matrices and determinants properties",
        "CBSE 9-12 - Limits, continuity, and differentiability",
        "CBSE 9-12 - Applications of derivatives (maxima, minima, rates)",
        "CBSE 9-12 - Definite integration and area intuition",
        "CBSE 9-12 - Vectors (dot product, cross product, projections)",
        "CBSE 9-12 - Linear inequalities and domain/range of functions",
    ],
    "physics": [
        "CBSE 9-12 - Newton's laws, tension, and friction",
        "CBSE 9-12 - Work, energy, power, and conservation of energy",
        "CBSE 9-12 - Momentum, impulse, and collisions",
        "CBSE 9-12 - Rotational motion, torque, and moment of inertia",
        "CBSE 9-12 - Gravitation, orbital velocity, and apparent weight",
        "CBSE 9-12 - Heat transfer and first law of thermodynamics",
        "CBSE 9-12 - Electrostatics, Gauss's law, and electric potential",
        "CBSE 9-12 - Capacitors in series and parallel with dielectrics",
        "CBSE 9-12 - Current electricity, Ohm's law, and circuit power",
        "CBSE 9-12 - Magnetic force on charges/currents and Lenz's law",
        "CBSE 9-12 - Ray optics (mirrors, lenses, total internal reflection)",
        "CBSE 9-12 - Photoelectric effect and wave-particle duality",
    ],
    "chemistry": [
        "CBSE 9-12 - Mole concept, limiting reagent, and stoichiometry",
        "CBSE 9-12 - Atomic structure, quantum numbers, and electron configuration",
        "CBSE 9-12 - Periodic trends (ionization energy, atomic radius, electronegativity)",
        "CBSE 9-12 - Chemical bonding, hybridization, and VSEPR shapes",
        "CBSE 9-12 - Chemical thermodynamics (enthalpy, entropy, Gibbs free energy)",
        "CBSE 9-12 - Chemical equilibrium and Le Chatelier's principle",
        "CBSE 9-12 - Acids, bases, pH, and buffer solutions",
        "CBSE 9-12 - Redox reactions and electrochemistry (galvanic cells)",
        "CBSE 9-12 - Chemical kinetics (order of reaction and activation energy)",
        "CBSE 9-12 - Organic effects (inductive, resonance, hyperconjugation)",
        "CBSE 9-12 - Organic mechanisms (SN1 vs SN2, Markovnikov rule)",
        "CBSE 9-12 - Solutions and colligative properties",
    ],
    "history": [
        "CBSE 9-10 - The French Revolution (causes, Estates system, aftermath)",
        "CBSE 9-10 - Socialism in Europe and the Russian Revolution",
        "CBSE 9-10 - Nazism and the rise of Hitler (Weimar crisis)",
        "CBSE 9-10 - The Rise of Nationalism in Europe (unification movements)",
        "CBSE 9-10 - Nationalism in India (Non-Cooperation and Civil Disobedience)",
        "CBSE 9-10 - The Making of a Global World (trade, Great Depression)",
        "CBSE 9-10 - The Age of Industrialisation (Britain and colonial India)",
        "CBSE 9-10 - Print Culture and the Modern World (social impact)",
    ],
    "civics": [
        "CBSE 9-10 - Power sharing (Belgium vs Sri Lanka case studies)",
        "CBSE 9-10 - Federalism and Centre-State division of powers in India",
        "CBSE 9-10 - Constitutional design and fundamental rights",
        "CBSE 9-10 - Electoral politics and why reserved constituencies exist",
        "CBSE 9-10 - Working of institutions (Parliament, Executive, Judiciary checks)",
        "CBSE 9-10 - Political parties and coalition vs single-party systems",
        "CBSE 9-10 - Outcomes of democracy (accountability vs economic efficiency)",
    ],
    "geography": [
        "CBSE 9-10 - Physical features of India (Himalayas, plateaus, coastal plains)",
        "CBSE 9-10 - Drainage systems (Himalayan vs Peninsular rivers)",
        "CBSE 9-10 - Climate and mechanism of the Indian monsoon",
        "CBSE 9-10 - Natural vegetation and climate-biome relationships",
        "CBSE 9-10 - Resources, land degradation, and soil types in India",
        "CBSE 9-10 - Water resources, multi-purpose dams, and rainwater harvesting",
        "CBSE 9-10 - Agriculture (cropping seasons, Green Revolution impacts)",
        "CBSE 9-10 - Minerals, energy resources, and industrial location factors",
    ],
    "mental_ability": [
        "Logical Deduction - Blood relations",
        "Logical Deduction - Direction sense and relative positioning",
        "Logical Deduction - Syllogisms and Venn diagram reasoning",
        "Logical Deduction - Compact seating or ranking arrangement (4-6 people)",
        "Logical Deduction - Truth-tellers and liars",
        "Quantitative Aptitude - Average speed and relative motion (trains/boats)",
        "Quantitative Aptitude - Time and work / pipes and cisterns",
        "Quantitative Aptitude - Percentages and successive percentage change traps",
        "Quantitative Aptitude - Mixtures, ratios, and alligation",
        "Pattern & Constraints - Clocks (angle between hands, overlap)",
        "Pattern & Constraints - Calendars (odd-day reasoning)",
        "Pattern & Constraints - Pigeonhole principle or classic weighing puzzles",
    ],
}


PROMPT_TEMPLATE = """You are designing a curated Question Bank for training and evaluating a Socratic AI tutor.

Generate exactly <<NUM_QUESTIONS>> high-quality tutoring questions — one for each assigned slot below.

## ASSIGNED SLOTS
<<TOPIC_ASSIGNMENTS>>

---

## QUESTION DESIGN RULES

1. **Socratic Suitability (Crucial):**
   - Every question must require genuine multi-step reasoning, causal explanation, or resolving a conceptual tension — NEVER pure rote memorization (e.g., avoid "Define X", "State formula Y", or "In which year did Z happen?").
   - A good student should be able to engage with it through 3 to 5 logical reasoning checkpoints (`key_steps`).
   - Every question must have a realistic, non-trivial `common_misconception` that a typical student actually falls for (never comically dumb errors).

2. **Text-Only Format:**
   - Every question must be 100% self-contained in plain text. Do NOT rely on diagrams, images, graphs, or visual/spatial puzzles.
   - Keep numbers and constraints clean enough to work through in a text chat without tedious calculator grinding.

3. **Academic & Factual Accuracy:**
   - Double-check every calculation, formula, sign, unit, code trace, chemical balance, historical cause-effect link, and logical deduction before writing the final JSON.
   - For CBSE topics, stay accurate to standard NCERT/CBSE syllabus concepts.
   - For Mental Ability, never use arbitrary "guess the obscure trick" number series — every step must be logically deducible.

4. **`supports_transfer_example` Rules:**
   - Set `"supports_transfer_example": true` when the underlying principle cleanly transfers to a compact new mini-problem (different numbers, constraints, or analogous scenario — typical for CS, Math, Physics, Chemistry, Mental Ability, and principle-based Geography/Civics).
     - When `true`, provide `"transfer_example"`: ONE concise 1-2 sentence micro-problem solvable in 1-2 student turns (NOT a long multi-part exam question), and `"transfer_answer"`: its verified concise answer.
   - Set `"supports_transfer_example": false` when the question is about a specific historical event, constitutional provision, or unique factual case where inventing an isomorphic example would feel forced.
     - When `false`, set BOTH `"transfer_example"` and `"transfer_answer"` to `null`.

---

## OUTPUT FORMAT — return ONLY a valid JSON array, nothing else

Use the exact `id`, `domain`, and `topic` from each assigned slot. Do not include commentary before or after the JSON array.

[
  {
    "id": "<exact assigned id>",
    "domain": "<exact assigned domain>",
    "topic": "<exact assigned topic>",
    "supports_transfer_example": true,
    "question": "<clear, self-contained problem statement>",
    "core_principle": "<1-2 sentence general rule or underlying principle the student should eventually articulate>",
    "key_steps": [
      "<step 1: first logical checkpoint>",
      "<step 2: second logical checkpoint>",
      "<step 3: third logical checkpoint>",
      "<step 4: final reasoning checkpoint leading to the answer>"
    ],
    "common_misconception": "<realistic mistake or flawed intuition a student commonly brings to this problem>",
    "final_answer": "<concise, verified final answer>",
    "transfer_example": "<1-2 sentence compact transfer micro-problem, or null if supports_transfer_example is false>",
    "transfer_answer": "<concise verified answer to transfer_example, or null if supports_transfer_example is false>"
  }
]

## FINAL VERIFICATION BEFORE OUTPUT
- Exactly <<NUM_QUESTIONS>> objects in the JSON array, matching the assigned ids, domains, and topics in order.
- Every `key_steps` array has 3 to 5 ordered, concrete checkpoints.
- All math, physics, chemistry, CS traces, and logic deductions have been re-solved and verified error-free.
- If `supports_transfer_example` is `true`, both `transfer_example` and `transfer_answer` are non-null and verified; if `false`, both are `null`.
- Valid JSON only — starts with `[` and ends with `]`.
"""


def sample_slots(
    count: int,
    domains: Optional[List[str]] = None,
    seed: Optional[int] = None,
) -> List[Tuple[str, str]]:
    """Sample (domain, topic) pairs spread evenly across domains without repeating topics."""
    rng = random.Random(seed)
    active_domains = domains if domains else list(TOPIC_POOL.keys())

    for d in active_domains:
        if d not in TOPIC_POOL:
            raise ValueError(f"Unknown domain '{d}'. Valid: {list(TOPIC_POOL.keys())}")

    # Copy and shuffle each domain's topic list so we never repeat a topic in a batch
    shuffled_pool = {d: rng.sample(TOPIC_POOL[d], len(TOPIC_POOL[d])) for d in active_domains}
    max_available = sum(len(v) for v in shuffled_pool.values())
    if count > max_available:
        raise ValueError(f"Requested {count} questions, but only {max_available} topics exist in selected domains.")

    selected: List[Tuple[str, str]] = []
    while len(selected) < count:
        round_domains = [d for d in active_domains if shuffled_pool[d]]
        rng.shuffle(round_domains)
        for d in round_domains:
            if len(selected) >= count:
                break
            topic = shuffled_pool[d].pop()
            selected.append((d, topic))

    return selected


def build_prompt(
    count: int = 8,
    batch_tag: str = "b01",
    domains: Optional[List[str]] = None,
    seed: Optional[int] = None,
) -> str:
    """Build a ready-to-paste question-bank generation prompt."""
    slots = sample_slots(count=count, domains=domains, seed=seed)

    # Track per-domain numbering within the batch so IDs stay clean and unique
    domain_counters: Dict[str, int] = {}
    assignment_lines: List[str] = []

    for idx, (domain, topic) in enumerate(slots, start=1):
        domain_counters[domain] = domain_counters.get(domain, 0) + 1
        prefix = DOMAIN_PREFIX[domain]
        qid = f"{prefix}_{batch_tag}_{domain_counters[domain]:02d}"
        assignment_lines.append(
            f'{idx}. id: "{qid}" | domain: "{domain}" | topic: "{topic}"'
        )

    return (
        PROMPT_TEMPLATE
        .replace("<<NUM_QUESTIONS>>", str(count))
        .replace("<<TOPIC_ASSIGNMENTS>>", "\n".join(assignment_lines))
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a copy-pasteable prompt for building the Socratic Question Bank."
    )
    parser.add_argument(
        "-n", "--count", type=int, default=8,
        help="Number of questions to request in this prompt (default: 8).",
    )
    parser.add_argument(
        "-b", "--batch", type=str, default="b01",
        help="Batch tag embedded in question IDs to avoid collisions across runs (e.g. b01, gpt01, claude02).",
    )
    parser.add_argument(
        "-d", "--domains", nargs="+", default=None,
        help=f"Optional subset of domains. Choices: {list(TOPIC_POOL.keys())}",
    )
    parser.add_argument(
        "-s", "--seed", type=int, default=None,
        help="Optional random seed for reproducibility.",
    )
    parser.add_argument(
        "-o", "--out", type=str, default=None,
        help="Optional file path to save the generated prompt (otherwise prints to stdout).",
    )

    args = parser.parse_args()
    prompt = build_prompt(
        count=args.count,
        batch_tag=args.batch,
        domains=args.domains,
        seed=args.seed,
    )

    if args.out:
        Path(args.out).write_text(prompt, encoding="utf-8")
        print(f"Prompt saved to {args.out}")
    else:
        print(prompt)


if __name__ == "__main__":
    main()
