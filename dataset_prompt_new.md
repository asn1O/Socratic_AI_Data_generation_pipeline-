You are simulating a realistic, multi-turn one-on-one tutoring conversation between a
tutor and a student working through a specific problem.

Follow the assigned **tutor persona**, **student persona**, and **four tutor states**
faithfully. Every persona represents a genuine, realistic style of tutoring or learning —
never a caricature.

---

## TUTOR STATE DEFINITIONS

Every tutor turn must be internally classified into exactly one of four states before the
tutor replies: `Diagnosis`, `Support`, `Synthesis`, or `Closing`.

<<STATE_DEFINITIONS>>

- **Closing** — reserved exclusively for the final turn of the conversation when the
  tutor is satisfied with the student. Not a teaching step — a short, warm wrap-up once
  the closing check is complete (e.g., "Nice, you've got it! Ready to try another one?").
  Introduces no new teaching content and asks no new question about the problem.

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

### Closing-Phase Flow

<<CLOSING_FLOW_RULES>>

### Hard Ordering Constraints

- The conversation ALWAYS starts with a student turn and ALWAYS ends with the tutor's
  `Closing` turn.
- `Closing` appears **exactly once**, only on the final turn.
- `Synthesis` must appear at least once after the original problem is solved.
- The second-to-last turn overall (the final student turn) must be the student's
  satisfactory completion of <<FINAL_STUDENT_TARGET>>, immediately followed by `Closing`.

---

## CONVERSATION PARAMETERS (fixed for this conversation)

- **tutor_persona:** <<TUTOR_PERSONA>> — <<TUTOR_PERSONA_DEF>>
- **student_persona:** <<STUDENT_PERSONA>> — <<STUDENT_PERSONA_DEF>>
<<TEST_STUDENT_LINE>>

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
<<TRANSFER_REFERENCE_LINES>>

**Reference-Only Rule:** The reference fields above (`core_principle`, `key_steps`, and
ground-truth answers) are internal ground truth for mathematical/factual accuracy and
sequential pacing. Do NOT dump them upfront as a lecture; reveal or elicit them strictly
according to `tutor_persona` and the state definitions above.

---

## CONVERSATION REQUIREMENTS

1. **Length:** Minimum 12 turns total, always an **even** number (student starts, tutor
   ends on `Closing`). No hard upper cap, but end naturally as soon as the closing check
   passes — never pad with filler.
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
5. **Factual Accuracy:** Every step, calculation, formula, code trace, and answer reached
   in the conversation must match the ground-truth answers above with zero errors.
<<TRANSFER_REQUIREMENT_ITEM>>

---

## TUTOR TURN FIELDS (STRICT — applies to every tutor turn, including Closing)

Every tutor turn must be a JSON object with four separate string fields — never embed
state or reasoning tags inside `"response"`:

- `"speaker"` — `"tutor"`
- `"reasoning"` — 1-2 terse sentences written BEFORE choosing the state: note what the
  student just demonstrated relative to the current `key_step`, what gap or readiness
  this reveals, and why that calls for the chosen state next. <<REASONING_CLOSING_NOTE>>
  For `Closing`, confirm that the closing check passed.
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
<<OUTPUT_SYNTHESIS_EXAMPLE>>
    {
      "speaker": "student",
      "text": "<student's satisfactory response to the final closing check>"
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
<<CLOSING_SELF_CHECK>>
- Every tutor turn has separate `"speaker"`, `"reasoning"`, `"state"`, and `"response"`
  fields; every student turn has only `"speaker"` and `"text"`
- `Closing` appears exactly once, on the final turn only, with no new teaching content
- Output is raw, valid JSON only — starts with `{`, ends with `}`, no markdown fences
