# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""The check of premium reports by Claude: what is sent, which edits are used, what it may cost, and that the buyer gets
the report whatever happens. No test reaches the network."""

import json
import stat
from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from backend.app import db
from backend.app.ai_review import apply as rules
from backend.app.ai_review import providers, service
from backend.app.ai_review.digest import digest
from backend.app.ai_review.models import AiReviewSpend
from backend.app.config import get_settings
from backend.app.money import models as m
from backend.app.money import reports
from backend.app.schemas import ProfileData
from backend.app.security import decrypt
from backend.narrator.redact import Private
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    captured,
    client,
    order,
    profile,
    sign_in,
    user,
)

API = "/api/v1"
URL = f"{API}/admin/ai-review"
ON = {"mode": "api", "model": "claude-haiku-5-5", "effort": "medium", "reports": ["career"], "monthly_cap_inr": 500,
      "report_cap_inr": 25, "max_wait_minutes": 60, "use_edits": True}  # fmt: skip
SCORES = {"language": 4, "clarity": 4, "consistency": 5}


def message(edits, model="claude-haiku-5-5", stop="end_turn"):
    usage = SimpleNamespace(input_tokens=10_000, output_tokens=1_000, cache_read_input_tokens=0,
                            cache_creation_input_tokens=0)  # fmt: skip
    text = json.dumps({"edits": edits, "scores": SCORES}, ensure_ascii=False)
    return SimpleNamespace(model=model, stop_reason=stop, usage=usage,
                           content=[SimpleNamespace(type="text", text=text)])  # fmt: skip


class Fake:
    """Stands in for the Anthropic client; `answer(user text)` gives the edits."""

    def __init__(self, answer, stop="end_turn"):
        self.answer, self.stop, self.sent, self.ended, self.kept = answer, stop, [], False, []
        self.messages = self
        self.batches = SimpleNamespace(
            create=self._create, results=self._results,
            retrieve=lambda i: SimpleNamespace(processing_status="ended" if self.ended else "in_progress"))  # fmt: skip

    def stream(self, **params):
        self.sent.append(params)
        reply = message(self.answer(params["messages"][0]["content"]), stop=self.stop)
        fake = SimpleNamespace(get_final_message=lambda: reply)
        return type("S", (), {"__enter__": lambda s: fake, "__exit__": lambda s, *a: False})()

    def _create(self, requests):
        self.kept = requests
        self.sent += [r["params"] for r in requests]
        return SimpleNamespace(id="batch_1")

    def _results(self, batch_id):
        return [SimpleNamespace(custom_id=r["custom_id"], result=SimpleNamespace(
            type="succeeded", message=message(self.answer(r["params"]["messages"][0]["content"]))))
            for r in reversed(self.kept)]  # fmt: skip


@pytest.fixture
def keyed(monkeypatch):
    monkeypatch.setattr(get_settings(), "anthropic_api_key", "test-key")


def use(monkeypatch, fake) -> Fake:
    monkeypatch.setattr(providers, "_client", lambda: fake)
    return fake


def switch(client, admin, **changes):
    reply = client.put(f"{URL}/settings", json=ON | changes, headers=admin)
    assert reply.status_code == 200, reply.text
    return reply.json()


def bought(client, user, lang="en"):
    made = order(client, user, profile(client, user), lang=lang)
    captured(client, made["payment"])
    with db.session() as s:
        while reports.run_one(s, db.now() + timedelta(minutes=1)):
            pass
    return made["order"]["id"]


def work(minutes=1):
    with db.session() as s:
        return service.run_one(s, db.now() + timedelta(minutes=minutes))


def row(order_id):
    with db.session() as s:
        found = s.get(m.ReportOrder, order_id)
        s.expunge(found)
        return found


def spent():
    with db.session() as s:
        return sum(x.cost_inr for x in s.query(AiReviewSpend))


def lines(text):
    body = text.split("<text>")[1]
    return {int(n): t for n, _, t in (r.partition("|") for r in body.splitlines()) if n.isdigit()}


def longer(user_text):
    """A harmless repair of the first sentence that ends in a full stop."""
    number, text = next((n, t) for n, t in lines(user_text).items() if t.endswith("."))
    return [{"line": number, "kind": "grammar", "severity": "low", "text": text[:-1] + "!", "reason": "Mark."}]


# -- the switch and who is never sent --------------------------------------------------------------------------


def test_off_by_default_and_free_kundlis_never_reach_it(client, admin, user, keyed, monkeypatch):
    fake = use(monkeypatch, Fake(longer))
    assert not client.get(URL, headers=admin).json()["running"]
    first = row(bought(client, user))
    assert first.status == "ready" and first.review_state == ""
    switch(client, admin, reports=["complete"])
    second = row(bought(client, user))
    assert second.status == "ready" and second.review_state == "" and not fake.sent
    source = (service.PROMPTS.parents[1] / "service.py").read_text(encoding="utf-8")  # writes the free kundli
    assert "ai_review" not in source


def test_settings_need_the_key_the_role_and_known_values(client, admin, user, monkeypatch):
    assert client.get(URL, headers=user).status_code == 403
    assert client.put(f"{URL}/settings", json=ON, headers=user).status_code == 403
    assert client.put(f"{URL}/settings", json=ON, headers=admin).json()["detail"] == "aiKeyNeeded"
    monkeypatch.setattr(get_settings(), "anthropic_api_key", "test-key")
    for bad in ({"model": "other"}, {"reports": ["vastu"]}, {"monthly_cap_inr": -1}, {"extra": 1}):
        assert client.put(f"{URL}/settings", json=ON | bad, headers=admin).status_code == 422
    monkeypatch.setattr(get_settings(), "claude_cli_path", "/nowhere/claude")
    assert client.put(f"{URL}/settings", json=ON | {"mode": "cli"}, headers=admin).json()["detail"] == "aiCliNeeded"
    assert not switch(client, admin, monthly_cap_inr=0)["running"]  # without a cap nothing is sent
    assert "test-key" not in client.get(URL, headers=admin).text


def test_a_childs_report_is_never_sent(client, admin, user, keyed, monkeypatch):
    fake = use(monkeypatch, Fake(longer))
    switch(client, admin)
    monkeypatch.setattr(service, "years_on", lambda born, day: 17)
    order_id = bought(client, user)
    assert row(order_id).status == "ready" and row(order_id).review_state == "" and not fake.sent


# -- the ways -------------------------------------------------------------------------------------------------


def test_a_repair_reaches_the_buyer_and_the_cost_is_counted(client, admin, user, keyed, monkeypatch):
    fake = use(monkeypatch, Fake(longer))
    switch(client, admin)
    order_id = bought(client, user)
    waiting = row(order_id)
    assert waiting.status == "queued" and waiting.review_state == "queued" and waiting.document_enc is None
    assert work() and not work()
    done = row(order_id)
    assert done.status == "ready" and done.review_state == "used"
    before, after = lines(fake.sent[0]["messages"][0]["content"]), json.dumps(decrypt(done.document_enc))
    assert next(t for t in before.values() if t.endswith("."))[:-1] + "!" in after
    expected = (10_000 * 0.10 + 1_000 * 0.50) / 1e6 * get_settings().usd_inr
    assert done.review_cost_inr == pytest.approx(expected, abs=1e-3) and spent() == pytest.approx(expected, abs=1e-3)
    page = client.get(URL, headers=admin).json()
    assert page["items"][0]["used"] == 1 and "items" not in page["items"][0]
    one = client.get(f"{URL}/{order_id}", headers=admin).json()
    assert one["items"][0]["outcome"] == "used" and one["scores"] == [SCORES]


def test_batches_cost_half_and_wait_for_their_answer(client, admin, user, keyed, monkeypatch):
    fake = use(monkeypatch, Fake(longer))
    switch(client, admin, mode="batch")
    order_id = bought(client, user)
    assert work() and row(order_id).review_state == "sent"
    assert work(5) and row(order_id).status == "queued"  # still being worked on
    fake.ended = True
    assert work(10)
    done = row(order_id)
    assert done.status == "ready" and done.review_state == "used" and len(fake.sent) == 1
    assert spent() == pytest.approx((10_000 * 0.10 + 1_000 * 0.50) / 1e6 * get_settings().usd_inr / 2, abs=1e-3)


def test_claude_code_gets_no_tools_and_no_secrets_but_the_key(client, admin, user, keyed, monkeypatch, tmp_path):
    script = tmp_path / "claude"
    answer = {"structured_output": {"edits": [], "scores": SCORES}, "total_cost_usd": 0.002, "is_error": False,
              "usage": {"input_tokens": 5, "output_tokens": 7}}  # fmt: skip
    seen = str(tmp_path / "seen")
    script.write_text("#!/usr/bin/env python3\nimport json, os, sys\n"
                      f"json.dump([sys.argv, dict(os.environ), sys.stdin.read()], open({seen!r}, 'w'))\n"
                      f"print({json.dumps(answer)!r})\n")  # fmt: skip
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("DATA_ENCRYPTION_KEY", "secret-value")
    monkeypatch.setattr(get_settings(), "claude_cli_path", str(script))
    switch(client, admin, mode="cli")
    order_id = bought(client, user)
    assert work()
    done = row(order_id)
    assert done.status == "ready" and done.review_state == "clean"
    assert done.review_cost_inr == pytest.approx(0.002 * get_settings().usd_inr)
    argv, env, stdin = json.loads((tmp_path / "seen").read_text())
    assert argv[argv.index("--tools") + 1] == "" and "--bare" in argv and "<text>" in stdin
    assert env["ANTHROPIC_API_KEY"] == "test-key" and "secret-value" not in env.values()


# -- whatever happens, the buyer gets the report ----------------------------------------------------------------


@pytest.mark.parametrize("fake", [
    Fake(lambda t: [], stop="refusal"), Fake(lambda t: [], stop="max_tokens"),
    Fake(lambda t: [{"line": "x"}]), Fake(lambda t: 1 / 0),
])  # fmt: skip
def test_a_failed_check_delivers_the_codes_report(client, admin, user, keyed, monkeypatch, fake):
    use(monkeypatch, fake)
    switch(client, admin)
    order_id = bought(client, user)
    draft = decrypt(row(order_id).review_enc)["draft"]
    assert work()
    done = row(order_id)
    assert done.status == "ready" and done.review_state == "failed" and decrypt(done.document_enc) == draft


def test_caps_and_the_time_limit(client, admin, user, keyed, monkeypatch):
    fake = use(monkeypatch, Fake(longer))
    switch(client, admin, model="claude-opus-5-6", report_cap_inr=1)
    order_id = bought(client, user)
    assert work() and row(order_id).review_state == "capped" and row(order_id).status == "ready"
    switch(client, admin, model="claude-opus-5-6", report_cap_inr=1000, monthly_cap_inr=1)
    order_id = bought(client, user)
    assert work() and row(order_id).review_state == "capped" and not fake.sent and spent() == 0
    switch(client, admin, mode="batch")
    order_id = bought(client, user)
    assert work() and row(order_id).review_state == "sent"
    assert work(90)
    assert row(order_id).review_state == "late" and row(order_id).status == "ready"
    assert spent() > 0  # the batch may still be billed: what was set aside stays


def test_erased_or_refunded_meanwhile(client, admin, user, keyed, monkeypatch):
    use(monkeypatch, Fake(longer))
    switch(client, admin)
    order_id = bought(client, user)
    with db.session() as s:
        from backend.app.money.core import drop_report_orders

        drop_report_orders(s, m.ReportOrder.id == order_id)
        s.commit()
    gone = row(order_id)
    assert gone.status == "cancelled" and gone.review_enc is None
    assert not work()


def test_findings_only(client, admin, user, keyed, monkeypatch):
    use(monkeypatch, Fake(longer))
    switch(client, admin, use_edits=False)
    order_id = bought(client, user)
    draft = decrypt(row(order_id).review_enc)["draft"]
    assert work()
    done = row(order_id)
    assert decrypt(done.document_enc) == draft and decrypt(done.review_enc)["items"][0]["outcome"] == "noted"


# -- what is sent ---------------------------------------------------------------------------------------------


def test_nothing_that_identifies_the_reader_is_sent():
    person = ProfileData(name="Sneha Patil", gender="female",
                         birth={"birth_date": "1989-03-23", "birth_time": "07:45", "place_name": "Pune",
                                "latitude": 18.52, "longitude": 73.85},
                         complete={"marital_status": "married", "children_count": 1,
                                   "questions": ["Will Ramesh return on 01-02-2027?"]})  # fmt: skip
    text = "Between 05-06-2027 and 07-08-2028, Sneha, stay patient with work."
    document = {"kind": "detailed", "once": True, "sections": [{"id": "x", "title": "Career", "blocks": [
        {"type": "claim", "title": "Work (05-06-2027 - 07-08-2028)", "status": "partly", "net": text,
         "source": "A long line naming a book, which costs money to send."},
        {"type": "note", "text": "You were born on 23-03-1989 at 07:45 in Pune, says the chart."},
        {"type": "note", "text": "You asked: Will Ramesh return on 01-02-2027?"},
    ]}]}  # fmt: skip
    given, (sent,) = service.prepare(document, person, date(2026, 12, 22))
    for private in ("Sneha", "Patil", "23-03-1989", "07:45", "Pune", "01-02-2027", "naming a book"):
        assert private not in sent, private
    assert "05-06-2027" in sent and "[partly]" in sent and "age: 37" in sent
    assert not any(x.editable for x in given.lines)  # what was hidden can't be put back, so it is not reworded


def test_a_sentence_printed_twice_is_sent_once_and_repaired_in_both_places():
    text = "Keep a steady pace and results will follow."
    document = {"sections": [{"title": "A", "blocks": [{"text": text}]}, {"title": "B", "blocks": [{"text": text}]}]}
    given = digest(document, Private())
    assert len(given.lines) == 1 and "".join(given.chunks).count(text) == 1
    answer = rules.Answer(edits=[rules.Edit(line=1, kind="unnatural", severity="low", reason="-",
                                            text="Keep a steady pace and results follow.")], scores=SCORES)  # fmt: skip
    fixed, items = rules.apply(document, given, [answer], "en")
    assert items[0]["outcome"] == "used" and json.dumps(fixed).count("results follow.") == 2
    assert document["sections"][0]["blocks"][0]["text"] == text


def test_an_edit_of_what_is_read_reaches_the_stored_report():
    """The reader's copy leaves out a sentence said before, so its text may be a part of the stored one."""
    known, other, bad = "Saturn asks for a steady pace.", "Keep one evening free.", "Your work grow slowly now."
    stored = {"blocks": [{"text": f"{known} {bad} {other}"}, {"text": f"{other} {bad}"}, {"source": bad}]}
    assert rules.replace(stored, f"{bad} {other}", f"Your work grows slowly now. {other}") == 2
    assert stored["blocks"][0]["text"] == f"{known} Your work grows slowly now. {other}"
    assert stored["blocks"][2]["source"] == bad
    assert rules.replace(stored, "Nothing like this is in it.", "Nothing.") == 0


def test_long_reports_are_cut_between_sections():
    document = {"sections": [{"title": f"Part {n}", "blocks": [{"text": f"Sentence {n} " + "word " * 100}]}
                             for n in range(9)]}  # fmt: skip
    given = digest(document, Private(), chunk_chars=2000)
    assert len(given.chunks) > 2 and all(c.startswith("# Part") for c in given.chunks)


# -- which edits are used -------------------------------------------------------------------------------------


@pytest.mark.parametrize(("lang", "before", "after", "why"), [
    ("mr", "शनीच्या काळात तुमची कामे हळूहळू पुर्ण होतील.", "शनीच्या काळात तुमची कामे हळूहळू पूर्ण होतील.", ""),
    ("mr", "शनीच्या काळात तुमची कामे पूर्ण होतील.", "गुरूच्या काळात तुमची कामे पूर्ण होतील.", "chart facts"),
    ("mr", "दहाव्या स्थानात बळ आहे असे दिसते.", "सातव्या स्थानात बळ आहे असे दिसते.", "chart facts"),
    ("mr", "या काळात नवीन कर्ज घेऊ नका असे सुचते.", "या काळात नवीन कर्ज घ्या असे सुचते बरे.", "negation"),
    ("mr", "मार्च 2027 पर्यंत धीर धरा आणि काम करा.", "मार्च 2028 पर्यंत धीर धरा आणि काम करा.", "numbers"),
    ("mr", "या काळात कामात थोडा धीर धरा बरे.", "या काळात कामात थोडा patience धरा.", "script"),
    ("hi", "आपका काम धीरे धीरे पूरा होगी।", "आपका काम धीरे-धीरे पूरा होगा।", ""),
    ("en", "Work grow slowly in this period.", "Work grows slowly in this period.", ""),
    ("en", "Work grows slowly in this period.", "Work grows slowly in this period <b>now</b>.", "marks"),
    ("en", "Work grows slowly.", "Work grows slowly, and you will become rich and famous everywhere.", "length"),
    ("en", "Work grows slowly.", "Work grows slowly.", "no change"),
])  # fmt: skip
def test_which_rewordings_are_refused(lang, before, after, why):
    assert rules.refusal(before, after, lang) == why


def test_the_answer_schema_and_the_model_agree():
    schema = rules.answer_schema()
    edit = schema["properties"]["edits"]["items"]["properties"]
    assert set(edit) == set(rules.Edit.model_fields) and tuple(edit["kind"]["enum"]) == rules.KINDS
    for lang in ("mr", "hi", "en"):
        assert "{max_edits}" not in service.system_prompt(lang)
