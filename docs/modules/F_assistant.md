# F. AI assistant

Milestone: M7. Flags: flag `assistant`.

## API

- `POST /profiles/{id}/ask {text, topic?} -> {topic, choices, answer}  (rules composer; the LLM only picks and orders its sentences)`
- `GET /profiles/{id}/ask`

## Tables

assistant_questions (daily limit per plan)

## Screens

ask screen, labelled automated, link to astrologers

## Notes

Built (M7): `GET|POST|DELETE /api/v1/profiles/{id}/ask` (openapi/F.json), tables `assistant_questions`,
`assistant_spend`; `backend/app/assistant.py`. The model is used only with a key, a monthly cap above zero and the
`ai_assistant` consent.
The model returns sentence numbers only. Distress phrases get a fixed caring message (source `care`), before
anything else; `ASSISTANT_HELPLINE` is the number shown; production needs it to switch the assistant on.
