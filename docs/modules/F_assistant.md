# F. AI assistant

Milestone: M7. Flags: flag `assistant`.

## API

- `POST /profiles/{id}/ask {text, topic?} -> {topic, choices, answer}  (rules composer; LLM only rewords)`
- `GET /profiles/{id}/ask`

## Tables

assistant_questions (daily limit per plan)

## Screens

ask screen, labelled automated, link to astrologers

## Notes

Built (M7): `GET|POST|DELETE /api/v1/profiles/{id}/ask` (openapi/F.json), tables `assistant_questions`,
`assistant_spend`; `backend/app/assistant.py`. The model is used only with a key, a monthly cap above zero and the
`ai_assistant` consent.
