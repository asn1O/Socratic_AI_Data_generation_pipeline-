import json
import re
import tempfile
import unittest
from pathlib import Path

from src.prompt_generator import DatasetPromptGenerator


SAMPLE_QUESTION_WITH_TRANSFER = {
    "id": "math_b01_01",
    "domain": "mathematics",
    "topic": "CBSE 9-12 - Quadratic equations and nature of roots",
    "supports_transfer_example": True,
    "question": "For what values of k does x^2 + kx + 9 = 0 have equal roots?",
    "core_principle": "A quadratic ax^2 + bx + c = 0 has equal real roots when its discriminant b^2 - 4ac equals zero.",
    "key_steps": [
        "Identify a = 1, b = k, c = 9.",
        "Set the discriminant b^2 - 4ac = 0.",
        "Solve k^2 - 36 = 0 to get k = 6 or k = -6.",
    ],
    "common_misconception": "Forgetting the negative root and reporting only k = 6.",
    "final_answer": "k = 6 or k = -6",
    "transfer_example": "For what values of k does x^2 + kx + 16 = 0 have equal roots?",
    "transfer_answer": "k = 8 or k = -8",
}

SAMPLE_QUESTION_NO_TRANSFER = {
    "id": "hist_b01_01",
    "domain": "history",
    "topic": "CBSE 9-10 - The French Revolution (causes, Estates system, aftermath)",
    "supports_transfer_example": False,
    "question": "Why did the Third Estate break away to form the National Assembly?",
    "core_principle": "Structural inequality in representation drives marginalized majorities to reject existing institutions.",
    "key_steps": [
        "Explain voting by Estate rather than by head.",
        "Connect the tax burden on the Third Estate to lack of political voice.",
        "Link the deadlock at the Estates-General to forming the National Assembly.",
    ],
    "common_misconception": "Assuming the Third Estate was made up exclusively of poor peasants.",
    "final_answer": "They outnumbered the other estates yet could always be outvoted 2-to-1 under voting by Estate.",
    "transfer_example": None,
    "transfer_answer": None,
}


class DatasetPromptGeneratorTests(unittest.TestCase):
    def test_build_renders_all_placeholders_and_metadata(self):
        generator = DatasetPromptGenerator(seed=42)
        result = generator.build(SAMPLE_QUESTION_WITH_TRANSFER)

        prompt = result["prompt"]
        metadata = result["metadata"]

        # No template placeholders should remain unreplaced.
        self.assertIsNone(re.search(r"<<[A-Z_]+>>", prompt))

        self.assertEqual(metadata["question_id"], SAMPLE_QUESTION_WITH_TRANSFER["id"])
        self.assertEqual(metadata["domain"], SAMPLE_QUESTION_WITH_TRANSFER["domain"])
        self.assertEqual(metadata["topic"], SAMPLE_QUESTION_WITH_TRANSFER["topic"])
        self.assertIn(metadata["tutor_persona"], {"low_socratic", "med_socratic", "high_socratic"})
        self.assertIn(
            metadata["student_persona"],
            {
                "quick_learner",
                "misconception_holder",
                "careless_executor",
                "struggling_learner",
                "shortcut_seeker",
            },
        )
        self.assertIn(metadata["test_student"], {"none", "clean_pass", "one_repair"})

        self.assertIn(SAMPLE_QUESTION_WITH_TRANSFER["question"], prompt)
        self.assertIn(SAMPLE_QUESTION_WITH_TRANSFER["core_principle"], prompt)
        self.assertIn(SAMPLE_QUESTION_WITH_TRANSFER["common_misconception"], prompt)
        self.assertIn(SAMPLE_QUESTION_WITH_TRANSFER["final_answer"], prompt)
        for idx, step in enumerate(SAMPLE_QUESTION_WITH_TRANSFER["key_steps"], start=1):
            self.assertIn(f"  {idx}. {step}", prompt)

    def _assert_clean_none_mode_prompt(self, prompt: str):
        self.assertIsNone(re.search(r"<<[A-Z0-9_]+>>", prompt))
        self.assertNotIn("test_student:", prompt)
        self.assertNotIn("transfer_example:", prompt)
        self.assertNotIn("transfer_answer:", prompt)
        self.assertNotIn("Transfer Example Fidelity", prompt)
        self.assertNotRegex(prompt, r"final_answer:.*-\s*\*\*transfer_example:")
        self.assertNotRegex(prompt, r"zero errors\.6\.")

    def test_forces_test_student_none_when_no_transfer_example(self):
        generator = DatasetPromptGenerator(seed=0)
        for _ in range(30):
            result = generator.build(SAMPLE_QUESTION_NO_TRANSFER)
            self.assertEqual(result["metadata"]["test_student"], "none")
            self._assert_clean_none_mode_prompt(result["prompt"])

    def test_high_socratic_never_gets_none_when_transfer_supported(self):
        generator = DatasetPromptGenerator(seed=123)
        seen_high = False
        for _ in range(60):
            result = generator.build(SAMPLE_QUESTION_WITH_TRANSFER)
            if result["metadata"]["tutor_persona"] == "high_socratic":
                seen_high = True
                prompt = result["prompt"]
                self.assertNotEqual(result["metadata"]["test_student"], "none")
                self.assertIsNone(re.search(r"<<[A-Z0-9_]+>>", prompt))
                self.assertIn(SAMPLE_QUESTION_WITH_TRANSFER["transfer_example"], prompt)
                self.assertIn(SAMPLE_QUESTION_WITH_TRANSFER["transfer_answer"], prompt)
                self.assertIn(
                    f"- **final_answer:** {SAMPLE_QUESTION_WITH_TRANSFER['final_answer']}\n"
                    f"- **transfer_example:** {SAMPLE_QUESTION_WITH_TRANSFER['transfer_example']}",
                    prompt,
                )
                self.assertIn("zero errors.\n6. **Transfer Example Fidelity:**", prompt)
        self.assertTrue(seen_high)

    def test_forces_none_when_transfer_answer_missing(self):
        question = dict(SAMPLE_QUESTION_WITH_TRANSFER, transfer_answer=None)
        generator = DatasetPromptGenerator(seed=7)
        result = generator.build(question)
        self.assertEqual(result["metadata"]["test_student"], "none")
        self._assert_clean_none_mode_prompt(result["prompt"])

    def test_question_bank_missing_transfer_answer_raises_value_error(self):
        invalid_question = dict(SAMPLE_QUESTION_WITH_TRANSFER)
        del invalid_question["transfer_answer"]
        with tempfile.TemporaryDirectory() as tmpdir:
            bank_path = Path(tmpdir) / "question_bank.json"
            bank_path.write_text(json.dumps([invalid_question]), encoding="utf-8")
            with self.assertRaises(ValueError):
                DatasetPromptGenerator(question_bank_path=str(bank_path)).build()

    def test_seed_produces_reproducible_output(self):
        first = DatasetPromptGenerator(seed=99).build(SAMPLE_QUESTION_WITH_TRANSFER)
        second = DatasetPromptGenerator(seed=99).build(SAMPLE_QUESTION_WITH_TRANSFER)
        self.assertEqual(first, second)

    def test_high_socratic_is_sampled_much_more_often(self):
        generator = DatasetPromptGenerator(seed=2026)
        counts = {"low_socratic": 0, "med_socratic": 0, "high_socratic": 0}
        for _ in range(500):
            tutor = generator.build(SAMPLE_QUESTION_WITH_TRANSFER)["metadata"]["tutor_persona"]
            counts[tutor] += 1
        self.assertGreater(counts["high_socratic"], counts["low_socratic"] * 2)
        self.assertGreater(counts["high_socratic"], counts["med_socratic"] * 2)

    def test_build_randomly_selects_from_question_bank(self):
        bank = [SAMPLE_QUESTION_WITH_TRANSFER, SAMPLE_QUESTION_NO_TRANSFER]
        with tempfile.TemporaryDirectory() as tmpdir:
            bank_path = Path(tmpdir) / "question_bank.json"
            bank_path.write_text(json.dumps(bank), encoding="utf-8")

            seen_ids = set()
            gen = DatasetPromptGenerator(question_bank_path=str(bank_path), seed=42)
            for _ in range(20):
                result = gen.build()
                seen_ids.add(result["metadata"]["question_id"])
            self.assertEqual(seen_ids, {"math_b01_01", "hist_b01_01"})

            first = DatasetPromptGenerator(question_bank_path=str(bank_path), seed=7).build()
            second = DatasetPromptGenerator(question_bank_path=str(bank_path), seed=7).build()
            self.assertEqual(first, second)

    def test_empty_question_bank_raises_value_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            bank_path = Path(tmpdir) / "question_bank.json"
            bank_path.write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                DatasetPromptGenerator(question_bank_path=str(bank_path)).build()

    def test_all_modes_include_no_meta_leakage_and_no_unreplaced_placeholders(self):
        generator = DatasetPromptGenerator(seed=1)
        forbidden_in_output_examples = [
            "key_step",
            "core_principle",
            "final_answer",
            "transfer_example",
            "common_misconception",
            "tutor_persona",
            "student_persona",
            "Socratic Inquiry",
            "Guided Walkthrough",
            "Direct Instruction",
            "Quick Learner",
            "Misconception Holder",
            "Careless Executor",
            "Struggling Learner",
            "Shortcut Seeker",
        ]
        seen_modes = set()
        for _ in range(100):
            result = generator.build(SAMPLE_QUESTION_WITH_TRANSFER)
            mode = result["metadata"]["test_student"]
            prompt = result["prompt"]
            seen_modes.add(mode)
            self.assertIn("**No meta-leakage:**", prompt)
            self.assertIsNone(re.search(r"<<[A-Z0-9_]+>>", prompt))
            output_match = re.search(
                r"## OUTPUT FORMAT.*?(?=\n---\n\n## SELF-CHECK)",
                prompt,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(output_match)
            output_section = output_match.group(0)
            tutor_lines = [
                line
                for line in output_section.splitlines()
                if '"reasoning":' in line or '"response":' in line
            ]
            self.assertGreaterEqual(len(tutor_lines), 6)
            for line in tutor_lines:
                for forbidden in forbidden_in_output_examples:
                    self.assertNotIn(forbidden, line)
        self.assertEqual(seen_modes, {"none", "clean_pass", "one_repair"})


if __name__ == "__main__":
    unittest.main()
