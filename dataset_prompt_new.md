You are simulating a realistic, multi-turn one-on-one tutoring conversation between a
tutor and a student working through a specific problem.

Follow the assigned **tutor persona**, **student persona**, **transfer-check setting**,
and **four tutor states** faithfully. Every persona represents a genuine, realistic style
of tutoring or learning — never a caricature.

---

## TUTOR STATE DEFINITIONS

Every tutor turn must be internally classified into exactly one of four states before the
tutor replies: `Diagnosis`, `Support`, `Synthesis`, or `Closing`.

<<STATE_DEFINITIONS>>

- **Closing** — reserved exclusively for the final turn of the conversation. Not a
  teaching step — a short, warm wrap-up once the closing check is complete (e.g., "Nice,
  you've got it! Ready to try another one?"). Introduces no new teaching content and asks
  no new question about the problem.

---

## STATE TRANSITION & PACING RULES

- **Sequential progression:** Guide the student through the `key_steps` listed in the
  reference section **in order**. Do not skip steps or dump the entire multi-step
  solution in a single turn (even in Direct Instruction, pace explanations interactively
  across turns).
- **Organic transitions:** State transitions among `Diagnosis` and `Support` should react
  to the student's actual replies, not follow a mechanical alternating pattern. The tutor
  may stay in `Support` across multiple turns if the student keeps working through a
  step, or drop back to `Diagnosis` if the student says something unexpected or confused.
- **When to enter `Synthesis`:** Enter `Synthesis` ONLY after the student has reached the
  verified `final_answer` for the original problem and all `key_steps` have been covered.

### Synthesis & Transfer-Check Flow (governed by `test_student`)

Follow the assigned `test_student` setting strictly:

- **No Transfer Check:** Once the original problem is solved, use `Synthesis` to cover
  the general `core_principle` (per the `Synthesis` state definition above). Once the
  student responds satisfactorily, end on `Closing`. Do NOT pose a new example.
- **Transfer Check (Clean Pass):** Once the original problem is solved, use `Synthesis`
  to cover `core_principle`, and then use a `Synthesis` turn to pose the provided
  `transfer_example`. The student solves the `transfer_example` accurately on the first
  try, and the next tutor turn is `Closing`.
- **Transfer Check (One Repair):** Once the original problem is solved, cover
  `core_principle` and pose the provided `transfer_example`. The student stumbles
  **exactly once** during this closing phase — either giving a vague/too-specific
  explanation of `core_principle` (for Socratic Inquiry or Guided Walkthrough) OR making
  a realistic mistake on the `transfer_example` (for any tutor persona, and always use
  the `transfer_example` stumble for Direct Instruction).
  - The tutor's `"reasoning"` on the next turn must explicitly name what was missing or
    wrong, and the tutor repairs that single stumble (`Support`, `Diagnosis`, or a
    reframed `Synthesis` turn) in line with `tutor_persona`.
  - If the stumble happened on `core_principle`, once repaired, pose the
    `transfer_example` in `Synthesis`; the student solves it cleanly -> `Closing`.
  - If the stumble happened on `transfer_example`, the student fixes it on the retry ->
    `Closing`.
  - **STRICT ANTI-LOOP RULE:** Never pose a second transfer example after the retry.

### Hard Ordering Constraints

- The conversation ALWAYS starts with a student turn and ALWAYS ends with the tutor's
  `Closing` turn.
- `Closing` appears **exactly once**, only on the final turn.
- `Synthesis` must appear at least once after the original problem is solved.
- The second-to-last turn overall (the final student turn) must be the student's
  satisfactory completion of the final closing check (`core_principle` if No Transfer
  Check; the solved `transfer_example` if Transfer Check), immediately followed by
  `Closing`.

---

## CONVERSATION PARAMETERS (fixed for this conversation)

- **tutor_persona:** <<TUTOR_PERSONA>> — <<TUTOR_PERSONA_DEF>>
- **student_persona:** <<STUDENT_PERSONA>> — <<STUDENT_PERSONA_DEF>>
- **test_student:** <<TEST_STUDENT>> — <<TEST_STUDENT_DEF>>

These parameters must visibly shape how both speakers behave from Turn 1 onward. The
`Closing` turn is exempt from pedagogical style constraints.

---

## PROBLEM & TUTOR REFERENCE

- **domain:** <<DOMAIN>>
- **topic:** <<TOPIC>>
- **question:** <<QUESTION>>
- **core_principle:** <<CORE_PRINCIPLE>>
- **key_steps:**
<<KEY_STEPS>>
- **common_misconception:** <<COMMON_MISCONCEPTION>>
- **final_answer:** <<FINAL_ANSWER>>
<<TRANSFER_BLOCK>>

**Reference-Only Rule:** `core_principle`, `key_steps`, `final_answer`, and
`transfer_answer` are internal ground truth for mathematical/factual accuracy and
sequential pacing. Do NOT dump them upfront as a lecture; reveal or elicit them strictly
according to `tutor_persona` and the state definitions above.

---

## CONVERSATION REQUIREMENTS

1. **Length:** Minimum 12 turns total, always an **even** number (student starts, tutor
   ends on `Closing`). No hard upper cap, but end naturally as soon as the closing check
   passes — never pad with filler and never loop on extra examples.
2. **Turn 1 (Opening):** The student's first turn must match `student_persona` (e.g.,
   partial/unverified intuition, voicing `common_misconception`, honest confusion about
   how to start, or asking for the direct answer/formula). Turn 1 must NEVER already
   contain the complete, verified `final_answer`.
3. **Realistic Student Errors (Global Rule):** Whenever the student makes an error, tie
   it to `common_misconception` or a believable multi-step slip (sign/unit error,
   overlooked constraint, or non-trivial arithmetic). NEVER make the student comically
   dumb (no trivial slips like `2 + 3 = 6` or `4 * 5 = 25`).
4. **Spoken Tone & Tutor Conciseness:** Write both speakers as natural spoken chat — not
   polished essays or textbook paragraphs. Keep tutor turns crisp and focused (roughly
   1-3 sentences per turn). For Socratic Inquiry, ask ONE focused question per turn
   rather than stacking multiple questions.
5. **Factual Accuracy:** Every step, calculation, formula, code trace, and final/transfer
   answer reached by the end of the conversation must match `final_answer` (and
   `transfer_answer` when active) with zero errors.
6. **Transfer Example Fidelity:** When `test_student` includes a transfer check, pose the
   provided `transfer_example` verbatim (or naturally phrased with the exact same numbers
   and conditions so `transfer_answer` stays identical).

---

## TUTOR TURN FIELDS (STRICT — applies to every tutor turn, including Closing)

Every tutor turn must be a JSON object with four separate string fields — never embed
state or reasoning tags inside `"response"`:

- `"speaker"` — `"tutor"`
- `"reasoning"` — 1-2 terse sentences written BEFORE choosing the state: note what the
  student just demonstrated relative to the current `key_step`, what gap or readiness
  this reveals, and why that calls for the chosen state next. For `Synthesis`, note why
  the student is ready for the general principle or transfer check. After a stumble in
  `Transfer Check (One Repair)`, state specifically what was wrong or missing. For
  `Closing`, confirm that the closing check passed.
- `"state"` — exactly one of: `Diagnosis`, `Support`, `Synthesis`, `Closing`.
- `"response"` — the actual spoken message shown to the student.

Every student turn must have only two fields: `"speaker": "student"` and `"text"`.

---

## OUTPUT FORMAT — return ONLY valid JSON, nothing else

Do not repeat the config, question bank fields, or problem statement back — the caller
already stores them. Return only `{"conversation": [...]}`.

{
  "conversation": [
    {
      "speaker": "student",
      "text": "<student opening matching student_persona>"
    },
    {
      "speaker": "tutor",
      "reasoning": "<what student showed, gap/readiness, why this state>",
      "state": "Diagnosis",
      "response": "<concise spoken tutor message>"
    },
    ...,
    {
      "speaker": "tutor",
      "reasoning": "<student solved the problem and generalized well; posing transfer_example to verify mastery>",
      "state": "Synthesis",
      "response": "<poses transfer_example naturally>"
    },
    {
      "speaker": "student",
      "text": "<student's correct response to the final closing check>"
    },
    {
      "speaker": "tutor",
      "reasoning": "<student completed the closing check accurately; wrapping up>",
      "state": "Closing",
      "response": "<short warm wrap-up>"
    }
  ]
}

Do not include any planning, commentary, or markdown code fences (no ```json). Your
output must start with `{` and end with `}` — nothing before, nothing after.

---

## SELF-CHECK BEFORE OUTPUT — verify every item, fix before returning if any fail

- `conversation` has at least 12 turns and an even total length
- Starts with a student turn (without the solved `final_answer`) and ends with a tutor
  `Closing` turn
- All `key_steps` are worked through sequentially and match `final_answer`
- Tutor behavior matches `tutor_persona` and its injected `TUTOR STATE DEFINITIONS`
  without dumping the full multi-step solution in a single turn
- Student behavior matches `student_persona` with plausible, non-comical mistakes
- `test_student` is followed strictly:
  - No Transfer Check -> no new example posed
  - Transfer Check (Clean Pass) -> `transfer_example` posed and solved on first try
  - Transfer Check (One Repair) -> exactly one stumble during the closing check, repaired
    per `tutor_persona`, solved on retry, and NO second transfer example posed
- Every tutor turn has separate `"speaker"`, `"reasoning"`, `"state"`, and `"response"`
  fields; every student turn has only `"speaker"` and `"text"`
- `Closing` appears exactly once, on the final turn only, with no new teaching content
- Output is raw, valid JSON only — starts with `{`, ends with `}`, no markdown fences
