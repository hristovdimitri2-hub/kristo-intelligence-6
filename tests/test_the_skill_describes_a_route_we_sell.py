"""The skill we ship must describe a route we actually sell.

An Agent Skill is installed INSIDE an agent, so a wrong URL in it is a wrong URL that travels with every
installation. This pins three things: the frontmatter a skill needs to be discovered at all, the plugin
manifest beside it, and the one fact that must never drift — **the endpoint the skill tells an agent to
call has to exist in the price map.**
"""

import io
import json
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "verify-x402-seller", "SKILL.md")
PLUGIN = os.path.join(ROOT, ".claude-plugin", "plugin.json")
HOST = "https://kristo-intelligence-api.onrender.com"


def _frontmatter(text):
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert match, "SKILL.md must open with YAML frontmatter"
    block = match.group(1)
    fields = {}
    for line in block.splitlines():
        if ":" in line and not line.startswith(" "):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    return fields, block


def test_the_skill_has_the_frontmatter_that_makes_it_discoverable():
    """`name` and `description` are what a client matches against; a skill without them is never loaded.

    The description is checked for the *trigger* shape rather than for length: it has to name the
    situations an agent would be in, **including the words a user would not say** — which is how the
    7,278-star skill this format was copied from writes its own.
    """
    fields, block = _frontmatter(io.open(SKILL, encoding="utf-8").read())
    assert fields.get("name") == "verify-x402-seller"
    description = fields.get("description", "")
    assert len(description) > 200, "the description must carry the triggers, not a slogan"
    for trigger in ("about to pay", "trustworthy", "who its payers are", "even if they never say"):
        assert trigger in description, "the description is missing the trigger %r" % trigger
    assert "tags:" in block, "the metadata block with tags is part of the format we copied"


def test_the_skill_points_at_a_route_we_actually_sell():
    """The endpoint in the skill must exist in the price map, or the skill installs a dead link."""
    text = io.open(SKILL, encoding="utf-8").read()
    urls = re.findall(re.escape(HOST) + r"(/api/[A-Za-z0-9_\-/]+)", text)
    assert urls, "the skill names no endpoint"

    import main  # noqa: E402  (imported here so the module-level app is built once)

    for path in set(urls):
        assert path in main.X402_PRICE_MAP, (
            "the skill tells an agent to call %s, which is not in the price map: %s"
            % (path, sorted(main.X402_PRICE_MAP)[:6]))


def test_the_plugin_manifest_matches_the_skill_that_sits_beside_it():
    """A manifest whose keywords or entry point do not match the skill is a package that routes nowhere."""
    manifest = json.loads(io.open(PLUGIN, encoding="utf-8").read())
    for key in ("name", "description", "version", "repository", "skills"):
        assert manifest.get(key), "plugin.json is missing %r" % key
    assert manifest["skills"] == ["./skills/"], (
        "the entry point must be the directory the skill is in: %r" % manifest["skills"])
    assert os.path.isdir(os.path.join(ROOT, "skills")), "the declared skills directory does not exist"
    assert "x402" in manifest["keywords"] and "verification" in manifest["keywords"]
    description = manifest["description"]
    assert "even if they never say" in description, (
        "the plugin description carries the same trigger obligation as the skill's")


def test_the_skill_states_what_it_cannot_say():
    """The honest half is not optional: a verification skill that implies more than it measures is the
    defect this project exists to remove, and it would travel inside every installation."""
    text = io.open(SKILL, encoding="utf-8").read().lower()
    assert "cannot say" in text or "cannot see" in text
    for limit in ("honest", "lost sale"):
        assert limit in text, "the skill does not state the limit: %r" % limit
    assert "floor" in text, "the floor-versus-value distinction must travel with the skill"


def test_every_parameter_the_skill_names_is_one_the_route_declares():
    """THE GUARD FOR A DEFECT THIS PROJECT SHIPPED.

    The skill told agents to call `?address=` while `/api/v1/verify-seller` reads `receiver`, and the
    route answers **400 after the payment settles** when it is called with a name it does not know. So a
    buyer following the skill paid and got nothing — *which is precisely what the skill is for.* The
    challenge had it right the whole time; the prose was wrong.

    A skill is installed INSIDE an agent, so a wrong parameter name in it travels with every installation.
    This compares the names the skill uses against the names the challenge declares, which is the same
    source a careful buyer would read.
    """
    text = io.open(SKILL, encoding="utf-8").read()

    import main  # noqa: E402

    checked = 0
    for path, query in re.findall(re.escape(HOST) + r"(/api/[A-Za-z0-9_\-/]+)\?([a-z_]+)=", text):
        declared = main.X402_INPUT_QUERY_PARAMS.get(path)
        assert declared, "the skill names %s, which declares no inputs at all" % path
        names = set(declared.get("example") or {}) | set((declared.get("properties") or {}))
        assert query in names, (
            "the skill tells an agent to send %r to %s, but the challenge declares %s — a buyer "
            "following the skill would pay and then be refused"
            % (query, path, sorted(names)))
        checked += 1
    assert checked >= 1, "no parameterised call found in the skill; this guard is not testing anything"
