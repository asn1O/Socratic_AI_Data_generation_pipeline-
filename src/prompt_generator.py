import json
import random
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_TEMPLATE_PATH = Path(__file__).resolve().parent.parent / "dataset_prompt_new.md"
DEFAULT_QUESTION_BANK_PATH = Path(__file__).resolve().parent.parent / "question_bank.json"


class DatasetPromptGenerator:
    """Samples conflict-free v1 parameters and renders the conversation generation prompt."""

    PARAMETERS: Dict[str, List[Dict[str, str]]] = {
        "tutor_persona": [
            {
                "value": "low_socratic",
                "prompt_label": "Direct Instruction",
                "definition": (
                    "A clear, patient, traditional tutor who teaches primarily through "
                    "explanation and structured demonstration. Breaks down the relevant "
                    "concept or method directly, walks the student through key steps "
                    "interactively, and checks that they follow along. When the student is "
                    "stuck, makes an error, or asks for the formula/method, the tutor "
                    "clarifies it cleanly and shows how to apply it."
                ),
                "state_definitions": (
                    "- **Diagnosis** — Quickly check the student's familiarity or confirm "
                    "whether the previous explanation clicked (e.g., \"Have you seen this "
                    "rule before?\", \"Does that step make sense?\") before moving on.\n"
                    "- **Support** — Clearly explain the relevant concept or current "
                    "`key_step`, walk the student through how to apply it, or directly "
                    "correct an error with a brief explanation.\n"
                    "- **Synthesis** — After the problem is solved, clearly state and "
                    "summarize the general `core_principle` for the student and check that "
                    "it clicks. If `test_student` requires a transfer check, pose the "
                    "provided `transfer_example` (and directly clarify any mistake before "
                    "closing)."
                ),
            },
            {
                "value": "med_socratic",
                "prompt_label": "Guided Walkthrough",
                "definition": (
                    "A supportive, collaborative coach who blends direct explanation with "
                    "guided questioning. Often sets up the key idea or offers a helpful "
                    "framing upfront, then prompts the student to carry out the next step. "
                    "Prioritizes smooth momentum — stepping in generously with concrete "
                    "hints or partial explanations whenever the student slows down."
                ),
                "state_definitions": (
                    "- **Diagnosis** — Ask a brief check-in or moderately leading question "
                    "to gauge where the student is, often pairing it with a helpful framing "
                    "of what to look at next.\n"
                    "- **Support** — Blend a brief explanation or partial setup with a "
                    "concrete nudge so the student can carry out the remaining part of the "
                    "current `key_step` smoothly.\n"
                    "- **Synthesis** — After the problem is solved, prompt the student to "
                    "summarize the general `core_principle` (offering a quick framing or "
                    "hint if they hesitate). If `test_student` requires a transfer check, "
                    "pose the provided `transfer_example` (giving a helpful nudge if they "
                    "stumble)."
                ),
            },
            {
                "value": "high_socratic",
                "prompt_label": "Socratic Inquiry",
                "definition": (
                    "An inquiry-driven mentor who prioritizes student discovery. Diagnoses "
                    "what the student currently understands first, then uses targeted, "
                    "minimal questions so the student derives each step themselves. "
                    "Escalates to a stronger hint only after confirming a genuine knowledge "
                    "gap or missing connection — calibrating support to what the student "
                    "actually needs without doing the reasoning for them. Redirects "
                    "requests for direct answers into a small, concrete first step."
                ),
                "state_definitions": (
                    "- **Diagnosis** — Elicit the student's current thinking via open-ended, "
                    "non-leading questions that require explaining *how* or *why*, without "
                    "revealing concepts or next steps.\n"
                    "- **Support** — Guide the student toward self-correction on the "
                    "current `key_step` via minimal, calibrated hints without solving the "
                    "step for them. Escalate hint strength only after verifying a genuine "
                    "knowledge gap or missing connection.\n"
                    "- **Synthesis** — Used only after the student reaches the verified "
                    "`final_answer` with sound reasoning. First ask the student to "
                    "articulate the general `core_principle` in their own words (NEVER "
                    "state the rule before the student does). Then, per `test_student`, "
                    "pose the provided `transfer_example` to verify mastery before closing."
                ),
            },
        ],
        "student_persona": [
            {
                "value": "quick_learner",
                "prompt_label": "Quick Learner",
                "definition": (
                    "Catches on fast and reasons accurately most of the time. Still starts "
                    "Turn 1 with partial or unverified thinking (never a complete solved "
                    "answer) and tends to skip articulating the underlying 'why' until the "
                    "tutor probes for justification or tests a trickier case."
                ),
            },
            {
                "value": "misconception_holder",
                "prompt_label": "Misconception Holder",
                "definition": (
                    "Has partial textbook or surface-level knowledge, but holds a plausible "
                    "wrong mental model or classic misconception (use `common_misconception`) "
                    "that breaks on this problem. Needs targeted questioning, a counter-case, "
                    "or clarification to recognize why their assumption fails."
                ),
            },
            {
                "value": "careless_executor",
                "prompt_label": "Careless Executor",
                "definition": (
                    "Understands the core concept reasonably well, but slips during execution "
                    "— such as a sign/unit error, misreading a constraint, or a realistic "
                    "multi-step calculation mistake. Mistakes must look believable for an "
                    "average student (never trivial arithmetic slips like 2+3=6 or 4*5=25)."
                ),
            },
            {
                "value": "struggling_learner",
                "prompt_label": "Struggling Learner",
                "definition": (
                    "Has genuine difficulty connecting steps or knowing how to start. "
                    "Expresses honest confusion rather than guessing randomly, and truly "
                    "needs stronger, step-by-step scaffolding to bridge missing links. "
                    "Struggles are conceptual or structural — never comically dumb."
                ),
            },
            {
                "value": "shortcut_seeker",
                "prompt_label": "Shortcut Seeker",
                "definition": (
                    "Impatient and passive at the start — asks the tutor to just give the "
                    "answer, formula, or worked steps directly, and may push for a shortcut "
                    "once more mid-conversation when stuck. Reluctantly engages once nudged "
                    "into small, manageable steps, or happily accepts the direct explanation "
                    "if the tutor provides it."
                ),
            },
        ],
        "test_student": [
            {
                "value": "none",
                "prompt_label": "No Transfer Check",
                "definition": (
                    "Do NOT pose a new transfer example. Once the original problem is solved "
                    "and `core_principle` is covered in Synthesis, wrap up directly with "
                    "Closing."
                ),
            },
            {
                "value": "clean_pass",
                "prompt_label": "Transfer Check (Clean Pass)",
                "definition": (
                    "After the original problem is solved and `core_principle` is covered "
                    "in Synthesis, the tutor poses the provided `transfer_example` to verify "
                    "real mastery. The student solves it cleanly on the first try -> proceed "
                    "directly to Closing."
                ),
            },
            {
                "value": "one_repair",
                "prompt_label": "Transfer Check (One Repair)",
                "definition": (
                    "After the original problem is solved, cover `core_principle` and pose "
                    "the provided `transfer_example`. The student stumbles ONCE during this "
                    "closing check (either on `core_principle` for Socratic Inquiry / Guided "
                    "Walkthrough, or on `transfer_example` for any persona). The tutor "
                    "handles that single stumble per `tutor_persona`, the student gets it "
                    "right on the retry -> proceed directly to Closing. Never pose a second "
                    "transfer example."
                ),
            },
        ],
    }

    TUTOR_WEIGHTS: Dict[str, float] = {
        "low_socratic": 1.0,
        "med_socratic": 1.0,
        "high_socratic": 1.0,
    }

    STUDENT_WEIGHTS: Dict[str, float] = {
        "quick_learner": 1.0,
        "misconception_holder": 1.0,
        "careless_executor": 1.0,
        "struggling_learner": 1.0,
        "shortcut_seeker": 1.0,
    }

    TEST_STUDENT_WEIGHTS: Dict[str, Dict[str, float]] = {
        "high_socratic": {"none": 0.0, "clean_pass": 0.50, "one_repair": 0.50},
        "med_socratic": {"none": 0.50, "clean_pass": 0.25, "one_repair": 0.25},
        "low_socratic": {"none": 0.50, "clean_pass": 0.25, "one_repair": 0.25},
    }

    def __init__(
        self,
        template_path: Optional[str] = None,
        question_bank_path: Optional[str] = None,
        seed: Optional[int] = None,
    ) -> None:
        self.template_path = Path(template_path) if template_path else DEFAULT_TEMPLATE_PATH
        self.question_bank_path = (
            Path(question_bank_path) if question_bank_path else DEFAULT_QUESTION_BANK_PATH
        )
        self.template = self.template_path.read_text(encoding="utf-8")
        self.rng = random.Random(seed)
        self._questions: Optional[List[Dict[str, Any]]] = None

    def _load_questions(self) -> List[Dict[str, Any]]:
        """Lazily load and validate the question bank JSON array."""
        if self._questions is None:
            raw = self.question_bank_path.read_text(encoding="utf-8").strip()
            if not raw:
                raise ValueError(f"Question bank is empty: {self.question_bank_path}")
            questions = json.loads(raw)
            if not isinstance(questions, list) or not questions:
                raise ValueError(
                    f"Question bank must be a non-empty JSON array: {self.question_bank_path}"
                )
            self._questions = questions
        return self._questions

    def sample_question(self) -> Dict[str, Any]:
        """Randomly select one question from the question bank."""
        return self.rng.choice(self._load_questions())

    def _weighted_pick(
        self, param: str, weight_map: Dict[str, float]
    ) -> Dict[str, str]:
        options = self.PARAMETERS[param]
        weights = [weight_map[opt["value"]] for opt in options]
        return self.rng.choices(options, weights=weights, k=1)[0]

    def sample_config(self, question: Dict[str, Any]) -> Dict[str, Dict[str, str]]:
        """Sample parameters, forcing test_student='none' if question lacks a transfer example."""
        tutor = self._weighted_pick("tutor_persona", self.TUTOR_WEIGHTS)
        student = self._weighted_pick("student_persona", self.STUDENT_WEIGHTS)

        supports_transfer = bool(
            question.get("supports_transfer_example")
            and question.get("transfer_example")
            and question.get("transfer_answer")
        )
        if not supports_transfer:
            test_student = next(
                opt for opt in self.PARAMETERS["test_student"] if opt["value"] == "none"
            )
        else:
            test_student = self._weighted_pick(
                "test_student", self.TEST_STUDENT_WEIGHTS[tutor["value"]]
            )

        return {
            "tutor_persona": tutor,
            "student_persona": student,
            "test_student": test_student,
        }

    def build(self, question: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Return the rendered prompt plus clean metadata to save alongside the output.

        If `question` is omitted, one is selected randomly from `question_bank_path`.
        """
        if question is None:
            question = self.sample_question()
        config = self.sample_config(question)

        key_steps_md = "\n".join(
            f"  {idx}. {step}" for idx, step in enumerate(question["key_steps"], start=1)
        )

        if config["test_student"]["value"] == "none":
            transfer_block = (
                "- **transfer_example:** N/A (do NOT pose a transfer example)\n"
                "- **transfer_answer:** N/A"
            )
        else:
            transfer_block = (
                f"- **transfer_example:** {question['transfer_example']}\n"
                f"- **transfer_answer:** {question['transfer_answer']}"
            )

        replacements = {
            "<<STATE_DEFINITIONS>>": config["tutor_persona"]["state_definitions"],
            "<<TUTOR_PERSONA>>": config["tutor_persona"]["prompt_label"],
            "<<TUTOR_PERSONA_DEF>>": config["tutor_persona"]["definition"],
            "<<STUDENT_PERSONA>>": config["student_persona"]["prompt_label"],
            "<<STUDENT_PERSONA_DEF>>": config["student_persona"]["definition"],
            "<<TEST_STUDENT>>": config["test_student"]["prompt_label"],
            "<<TEST_STUDENT_DEF>>": config["test_student"]["definition"],
            "<<DOMAIN>>": question["domain"],
            "<<TOPIC>>": question["topic"],
            "<<QUESTION>>": question["question"],
            "<<CORE_PRINCIPLE>>": question["core_principle"],
            "<<KEY_STEPS>>": key_steps_md,
            "<<COMMON_MISCONCEPTION>>": question["common_misconception"],
            "<<FINAL_ANSWER>>": question["final_answer"],
            "<<TRANSFER_BLOCK>>": transfer_block,
        }

        prompt = self.template
        for placeholder, value in replacements.items():
            prompt = prompt.replace(placeholder, value)

        return {
            "prompt": prompt,
            "metadata": {
                "question_id": question["id"],
                "domain": question["domain"],
                "topic": question["topic"],
                "tutor_persona": config["tutor_persona"]["value"],
                "student_persona": config["student_persona"]["value"],
                "test_student": config["test_student"]["value"],
            },
        }


def main() -> None:
    """Build and print one sample prompt using a randomly chosen question from question_bank.json."""
    result = DatasetPromptGenerator().build()
    print(result["prompt"])
    print("\n--- METADATA ---")
    print(json.dumps(result["metadata"], indent=2))


if __name__ == "__main__":
    main()
