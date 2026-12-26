# Condition guidance library (change order 12, item A)

Files: `content/guidance/<family>.yaml`, a list of records.

```yaml
- key: bl.01.01            # condition key, see below
  rule_ids: [bl.01.01]     # sourced rule(s) this wording rests on; [] only where no rule exists (transit, yoga)
  topic: self              # one theme word
  meaning_en: "..."        # plain English meaning (review column)
  alt:     {mr: [a, b, c], hi: [a, b, c], en: [a, b, c]}   # 3+ alternative phrasings, i-th is the same idea in all 3
  actions: {mr: [x], hi: [x], en: [x]}                     # 1 to 3, specific to this condition
```

Keys: the rule id for rule-backed families (`bl.* ad.* pd.* nk.* av.* jm.*`); where several rules carry the same
English text (OR-split rules, B280) one record with the first id as key and all ids in `rule_ids`.
`tr.<planet>.h<1-12>`: a planet transiting that house from the lagna. `yg.<yoga key in engine>.<strong|mild>`.

Writing rules
- Lead with the meaning for the reader ("you ..."). No phrasing or action starts with, or contains, the chart condition
  (no planet, sign, house number or house name, dasha name): the narrator adds the reason after it in brackets.
- Specific to the condition: what this combination means in daily life. A line that would fit another condition is wrong.
  The repetition test treats planet, house, sign and number words as identical, so templates fail.
- Plain spoken Marathi and Hindi (not translated English). Full sentence, one idea, 8 to 25 words.
- No fear, cure, death, disease or guarantee language; hard results are care points with something to do.
- Stay within what the source rule says.

Check: `python tools/check_guidance.py [files]`.

Narrator (owner of loader and selection): the choice is deterministic, seeded by the chart and the key; the printed
sentence is "<phrasing> (<reason>)".
