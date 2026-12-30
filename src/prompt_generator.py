import json
import random
import re
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_TEMPLATE_PATH = Path(__file__).resolve().parent.parent / "dataset_prompt_new.md"
DEFAULT_QUESTION_BANK_PATH = Path(__file__).resolve().parent.parent / "question_bank.json"


class DatasetPromptGenerator:
    """Samples conflict-free v1 parameters and renders branch-clean conversation prompts."""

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
                "diagnosis_def": (
                    "Quickly check the student's familiarity or confirm whether the "
                    "previous explanation clicked (e.g., \"Have you seen this rule "
                    "before?\", \"Does that step make sense?\") before moving on."
                ),
                "support_def": (
                    "Clearly explain the relevant concept or current `key_step`, walk the "
                    "student through how to apply it, or directly correct an error with a "
                    "brief explanation."
                ),
                "synthesis_base_def": (
                    "After the problem is solved, clearly state and summarize the general "
                    "`core_principle` for the student and check that it clicks."
                ),
                "synthesis_transfer_addon": (
                    " Then pose the provided `transfer_example` (and directly clarify any "
                    "mistake before closing)."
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
                "diagnosis_def": (
                    "Ask a brief check-in or moderately leading question to gauge where "
                    "the student is, often pairing it with a helpful framing of what to "
                    "look at next."
                ),
                "support_def": (
                    "Blend a brief explanation or partial setup with a concrete nudge so "
                    "the student can carry out the remaining part of the current "
                    "`key_step` smoothly."
                ),
                "synthesis_base_def": (
                    "After the problem is solved, prompt the student to summarize the "
                    "general `core_principle` (offering a quick framing or hint if they "
                    "hesitate)."
                ),
                "synthesis_transfer_addon": (
                    " Then pose the provided `transfer_example` (giving a helpful nudge "
                    "if they stumble)."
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
                "diagnosis_def": (
                    "Elicit the student's current thinking via open-ended, non-leading "
                    "questions that require explaining *how* or *why*, without revealing "
                    "concepts or next steps."
                ),
                "support_def": (
                    "Guide the student toward self-correction on the current `key_step` "
                    "via minimal, calibrated hints without solving the step for them. "
                    "Escalate hint strength only after verifying a genuine knowledge gap "
                    "or missing connection."
                ),
                "synthesis_base_def": (
                    "Used only after the student reaches the verified `final_answer` with "
                    "sound reasoning. Ask the student to articulate the general "
                    "`core_principle` in their own words (NEVER state the rule before the "
                    "student does)."
                ),
                "synthesis_transfer_addon": (
                    " Once they articulate it, pose the provided `transfer_example` to "
                    "verify mastery before closing."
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
                "definition": "",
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
                    "closing phase, the tutor repairs that single stumble per `tutor_persona`, "
                    "and the student gets it right on the retry -> proceed directly to "
                    "Closing. Never pose a second transfer example."
                ),
            },
        ],
    }

    TUTOR_WEIGHTS: Dict[str, float] = {
        "low_socratic": 0.15,
        "med_socratic": 0.15,
        "high_socratic": 0.7,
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
            for q in questions:
                if q.get("supports_transfer_example"):
                    transfer_example = q.get("transfer_example")
                    transfer_answer = q.get("transfer_answer")
                    if (
                        not isinstance(transfer_example, str)
                        or not transfer_example.strip()
                        or not isinstance(transfer_answer, str)
                        or not transfer_answer.strip()
                    ):
                        raise ValueError(
                            f"Question '{q.get('id', '<unknown>')}' has "
                            "supports_transfer_example=True but is missing a non-empty "
                            "'transfer_example' or 'transfer_answer'."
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

    def _build_state_definitions(
        self, tutor: Dict[str, str], has_transfer: bool
    ) -> str:
        synthesis_def = tutor["synthesis_base_def"]
        if has_transfer:
            synthesis_def += tutor["synthesis_transfer_addon"]
        return (
            f"- **Diagnosis** — {tutor['diagnosis_def']}\n"
            f"- **Support** — {tutor['support_def']}\n"
            f"- **Synthesis** — {synthesis_def}"
        )

    def _build_closing_sections(
        self,
        tutor: Dict[str, str],
        test_student: Dict[str, str],
        question: Dict[str, Any],
    ) -> Dict[str, str]:
        """Build mode-specific prompt fragments so inactive branches never leak into the prompt."""
        mode = test_student["value"]
        tutor_val = tutor["value"]

        if mode == "none":
            return {
                "<<CLOSING_FLOW_RULES>>": (
                    "Once the original problem is solved, use `Synthesis` to cover the "
                    "general `core_principle` (per the `Synthesis` state definition above). "
                    "Once the student responds satisfactorily, end immediately on `Closing`. "
                    "Do NOT introduce any new problem or follow-up exercise."
                ),
                "<<FINAL_STUDENT_TARGET>>": "the `core_principle` check",
                "<<TRANSFER_REFERENCE_LINES>>": "",
                "<<TRANSFER_REQUIREMENT_ITEM>>": "",
                "<<REASONING_CLOSING_NOTE>>": (
                    "For `Synthesis`, note why the student is ready to articulate or confirm the general underlying principle."
                ),
                "<<OUTPUT_SYNTHESIS_EXAMPLE>>": (
                    '    {\n'
                    '      "speaker": "tutor",\n'
                    '      "reasoning": "<student reached the right answer with sound reasoning; next move is to check whether they can state the underlying principle generally, calling for Synthesis>",\n'
                    '      "state": "Synthesis",\n'
                    '      "response": "<prompts or checks the general principle naturally>"\n'
                    '    },'
                ),
                "<<CLOSING_SELF_CHECK>>": (
                    "- After solving the original problem, `core_principle` is covered in "
                    "`Synthesis`, and no new follow-up problem is introduced before `Closing`"
                ),
            }

        # Shared fragments for active transfer modes (clean_pass / one_repair)
        transfer_ref_lines = (
            f"- **transfer_example:** {question['transfer_example']}\n"
            f"- **transfer_answer:** {question['transfer_answer']}"
        )
        transfer_req_item = (
            "6. **Transfer Example Fidelity:** Pose the provided `transfer_example` "
            "verbatim (or naturally phrased with the exact same numbers and conditions "
            "so `transfer_answer` stays identical)."
        )
        output_synthesis_example = (
            '    {\n'
            '      "speaker": "tutor",\n'
            '      "reasoning": "<student solved the problem and grasped the general rule; next move is to verify mastery with a quick new example, calling for Synthesis>",\n'
            '      "state": "Synthesis",\n'
            '      "response": "<poses the new example naturally>"\n'
            '    },'
        )

        if mode == "clean_pass":
            return {
                "<<CLOSING_FLOW_RULES>>": (
                    "Once the original problem is solved, use `Synthesis` to cover "
                    "`core_principle`, and then use a `Synthesis` turn to pose the provided "
                    "`transfer_example`. The student solves the `transfer_example` accurately "
                    "on the first try, and the next tutor turn is `Closing`."
                ),
                "<<FINAL_STUDENT_TARGET>>": "the solved `transfer_example`",
                "<<TRANSFER_REFERENCE_LINES>>": transfer_ref_lines,
                "<<TRANSFER_REQUIREMENT_ITEM>>": transfer_req_item,
                "<<REASONING_CLOSING_NOTE>>": (
                    "For `Synthesis`, note why the student is ready to generalize the rule or apply it to a fresh example."
                ),
                "<<OUTPUT_SYNTHESIS_EXAMPLE>>": output_synthesis_example,
                "<<CLOSING_SELF_CHECK>>": (
                    "- `core_principle` is covered in `Synthesis`, followed by the provided "
                    "`transfer_example`, which the student solves cleanly on the first try "
                    "before `Closing`"
                ),
            }

        # mode == "one_repair"
        if tutor_val == "low_socratic":
            closing_flow_rules = (
                "Once the original problem is solved, cover `core_principle` and pose the "
                "provided `transfer_example`. The student stumbles **exactly once** during "
                "this closing phase — making a realistic mistake on the `transfer_example`.\n\n"
                "- The tutor's `\"reasoning\"` on the next turn must explicitly name the "
                "error and the clarification tactic needed, and the tutor clearly explains "
                "it (`Support`) so the student corrects it on the retry -> `Closing`.\n"
                "- **STRICT ANTI-LOOP RULE:** Never pose a second transfer example after "
                "the retry."
            )
        else:
            closing_flow_rules = (
                "Once the original problem is solved, cover `core_principle` and pose the "
                "provided `transfer_example`. The student stumbles **exactly once** during "
                "this closing phase — either giving a vague/too-specific explanation of "
                "`core_principle` OR making a realistic mistake on the `transfer_example`.\n\n"
                "- The tutor's `\"reasoning\"` on the next turn must explicitly name what "
                "was missing or wrong and the repair tactic needed, and the tutor repairs "
                "that single stumble (`Support`, `Diagnosis`, or a reframed `Synthesis` "
                "turn) in line with `tutor_persona`.\n"
                "- If the stumble happened on `core_principle`, once repaired, pose the "
                "`transfer_example` in `Synthesis`; the student solves it cleanly -> `Closing`.\n"
                "- If the stumble happened on `transfer_example`, the student fixes it on "
                "the retry -> `Closing`.\n"
                "- **STRICT ANTI-LOOP RULE:** Never pose a second transfer example after "
                "the retry."
            )

        return {
            "<<CLOSING_FLOW_RULES>>": closing_flow_rules,
            "<<FINAL_STUDENT_TARGET>>": "the solved `transfer_example`",
            "<<TRANSFER_REFERENCE_LINES>>": transfer_ref_lines,
            "<<TRANSFER_REQUIREMENT_ITEM>>": transfer_req_item,
            "<<REASONING_CLOSING_NOTE>>": (
                "For `Synthesis`, note why the student is ready to generalize the rule or "
                "test transfer on a fresh example. Right after the closing-phase stumble, "
                "name the exact conceptual or execution gap that surfaced and the repair "
                "tactic needed."
            ),
            "<<OUTPUT_SYNTHESIS_EXAMPLE>>": output_synthesis_example,
            "<<CLOSING_SELF_CHECK>>": (
                "- During the closing phase (`core_principle` + `transfer_example`), the "
                "student stumbles exactly once, the tutor repairs it per `tutor_persona`, "
                "the student gets it right on the retry, and NO second transfer example "
                "is posed"
            ),
        }

    @staticmethod
    def _render_template(
        template: str, replacements: Dict[str, Optional[str]]
    ) -> str:
        """Replace placeholders cleanly; drop standalone lines for blank/None values."""
        prompt = template
        for placeholder, value in replacements.items():
            if not value:
                prompt = re.sub(
                    rf"^[ \t]*{re.escape(placeholder)}[ \t]*\r?\n?",
                    "",
                    prompt,
                    flags=re.MULTILINE,
                )
                prompt = prompt.replace(placeholder, "")
            else:
                prompt = prompt.replace(placeholder, value)

        prompt = re.sub(r"\n{3,}", "\n\n", prompt)

        leftover = re.findall(r"<<[A-Z0-9_]+>>", prompt)
        if leftover:
            raise ValueError(f"Unreplaced placeholders in rendered prompt: {leftover}")

        return prompt

    def build(self, question: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Return the rendered prompt plus clean metadata to save alongside the output.

        If `question` is omitted, one is selected randomly from `question_bank_path`.
        """
        if question is None:
            question = self.sample_question()
        config = self.sample_config(question)

        tutor = config["tutor_persona"]
        student = config["student_persona"]
        test_student = config["test_student"]
        has_transfer = test_student["value"] != "none"

        key_steps_md = "\n".join(
            f"  {idx}. {step}" for idx, step in enumerate(question["key_steps"], start=1)
        )

        replacements: Dict[str, Optional[str]] = {
            "<<STATE_DEFINITIONS>>": self._build_state_definitions(tutor, has_transfer),
            "<<TUTOR_PERSONA>>": tutor["prompt_label"],
            "<<TUTOR_PERSONA_DEF>>": tutor["definition"],
            "<<STUDENT_PERSONA>>": student["prompt_label"],
            "<<STUDENT_PERSONA_DEF>>": student["definition"],
            "<<TEST_STUDENT_LINE>>": (
                f"- **test_student:** {test_student['prompt_label']} — {test_student['definition']}"
                if has_transfer
                else ""
            ),
            "<<DOMAIN>>": question["domain"],
            "<<TOPIC>>": question["topic"],
            "<<QUESTION>>": question["question"],
            "<<CORE_PRINCIPLE>>": question["core_principle"],
            "<<KEY_STEPS>>": key_steps_md,
            "<<COMMON_MISCONCEPTION>>": question["common_misconception"],
            "<<FINAL_ANSWER>>": question["final_answer"],
            **self._build_closing_sections(tutor, test_student, question),
        }

        prompt = self._render_template(self.template, replacements)

        return {
            "prompt": prompt,
            "metadata": {
                "question_id": question["id"],
                "domain": question["domain"],
                "topic": question["topic"],
                "tutor_persona": tutor["value"],
                "student_persona": student["value"],
                "test_student": test_student["value"],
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
