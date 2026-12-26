# Wording waiting for a lawyer

Legal texts in the app are templates until a lawyer clears them (`docs/COMPLIANCE.md`). A sentence listed here is
**not** shown to users. The wording that was approved before stays live.

## 1. Privacy notice: answers about past periods

**Where it would go:** the end of the privacy notice (`privacyBody` in `backend/i18n/strings.yaml`), after the
contact line.

| Language | Proposed sentence |
|---|---|
| Marathi | तुम्ही मागील काळाबद्दल दिलेली होय/नाही उत्तरेही साठवली जातात. |
| Hindi | बीते समय के बारे में आपके हाँ/नहीं उत्तर भी सहेजे जाते हैं। |
| English | Your yes/no answers about past periods are stored too. |

**Context:**

- PR #28 added the past-period check: the report lists periods of the person's past and asks "did this happen?".
- The yes/no answers are saved against the report, to rank possible birth times. They belong to that one report and
  are deleted with it (`docs/OPEN_QUESTIONS.md`, B320 to B322).
- The answers can reveal events of a person's life (for example marriage, children, work or health periods).
- The sentence was added to the live notice in PR #28 without legal review and was taken out again (change order 12, E).

**Questions for the lawyer:**

1. Is this sentence enough, or must the notice name the kinds of events the answers speak of and why they are kept?
2. Is a separate consent needed before the first answer is saved?
3. May the app collect these answers while the notice does not yet mention them, or must the feature be switched off
   until the sentence is cleared?
