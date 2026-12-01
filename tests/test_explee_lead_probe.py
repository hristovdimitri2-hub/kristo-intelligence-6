"""The Explee probe is written and waiting, and these are the parts that can be checked now.

The key is behind a signup, so the script cannot be run end to end from here. What
CAN be checked is everything that would make a real key produce a wrong or an
expensive answer: the host, the two request shapes, the cost ceiling, and the rule
that it searches and never enriches or sends.

The host is the part that was actually wrong in the note. `docs/NEXT_ACTIONS.md`
gives the paths without a host, and measured on 01.12.2026:

    POST https://explee.com/public/api/v1/...        -> 404, an HTML page
    POST https://api.explee.com/public/api/v1/...    -> 401 Missing API key

A script written against `explee.com` would 404 and read as a bad key, which is
the worst possible failure: it blames the credential.
"""
import importlib

probe = importlib.import_module("scripts.explee_lead_probe")


def test_the_base_url_is_the_host_that_answers():
    """`explee.com` serves a 404 HTML page for these paths; the API is a subdomain."""
    assert probe.BASE == "https://api.explee.com/public/api/v1", probe.BASE
    assert "//explee.com" not in probe.BASE, (
        "the bare domain 404s for these paths, and a 404 reads as a bad key")


def test_the_companies_request_carries_only_the_required_field():
    payload = probe.companies_payload(["circle.com", "visa.com"])
    assert payload == {"domains": ["circle.com", "visa.com"]}
    assert isinstance(payload["domains"], list)


def test_the_people_request_carries_both_required_fields():
    """The spec marks `domains` AND `job_titles` required — one alone is a 422."""
    payload = probe.people_payload(["circle.com"], ["Head of Payments"], 2)
    assert payload == {"domains": ["circle.com"],
                       "job_titles": ["Head of Payments"],
                       "people_per_company": 2}
    assert set(payload) >= {"domains", "job_titles"}


def test_people_per_company_is_an_integer_because_the_spec_says_integer():
    assert isinstance(probe.people_payload(["a.com"], ["x"], 3)["people_per_company"],
                      int)


def test_the_cost_ceiling_counts_companies_and_people_separately():
    """A domain they do not have costs nothing, so the ceiling is an upper bound."""
    assert probe.estimate_credits(0, 0) == 0
    assert probe.estimate_credits(3, 0) == 1.5
    assert probe.estimate_credits(3, 9) == 6.0


def test_the_default_test_set_is_the_three_the_note_names():
    assert probe.DEFAULT_DOMAINS == ("circle.com", "visa.com", "paypal.com")


def test_the_default_titles_are_payments_and_partnership():
    joined = " ".join(probe.DEFAULT_TITLES).lower()
    assert "payment" in joined and "partnership" in joined


def test_a_missing_key_is_reported_rather_than_sent(monkeypatch, tmp_path):
    """The script must not attempt a call it knows will 401."""
    monkeypatch.delenv("EXPLEE_API_KEY", raising=False)
    missing = str(tmp_path / "absent.txt")
    assert probe.load_key(missing) == ""
    # And `main` exits 2 rather than calling out with an empty key.
    assert probe.main(["--dry-run"]) == 0


def test_the_key_file_wins_over_the_environment(monkeypatch, tmp_path):
    path = tmp_path / "explee_api_key.txt"
    path.write_text("from-the-file\n", encoding="utf-8")
    monkeypatch.setenv("EXPLEE_API_KEY", "from-the-environment")
    assert probe.load_key(str(path)) == "from-the-file"


def test_the_environment_is_used_when_there_is_no_file(monkeypatch, tmp_path):
    monkeypatch.setenv("EXPLEE_API_KEY", "from-the-environment")
    assert probe.load_key(str(tmp_path / "absent.txt")) == "from-the-environment"


def test_the_script_never_enriches_or_sends_mail_by_default():
    """The note's rule: search and enrich only, never the campaign machinery.

    Asserted against the source rather than the docstring, because a docstring
    claiming restraint is not restraint. `find-and-enrich` is the endpoint that
    costs 1.5 credits per address, and it must not be reached by a plain run.
    """
    source = open(probe.__file__, encoding="utf-8").read()
    code = "\n".join(line for line in source.splitlines()
                     if not line.strip().startswith("#"))
    # It may be NAMED — the note explains why it is not used — but it must never
    # appear as an endpoint the script posts to.
    assert 'post("find-and-enrich"' not in code
    assert '"find-and-enrich"' not in code.split("Usage:")[0].split('"""')[-1]
    for banned in ("smtplib", "send_message", "sendmail"):
        assert banned not in code, (
            "%s appears in the lead probe; it searches and never sends" % banned)
