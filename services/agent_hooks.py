"""Deterministic hooks: what an agent may do, decided by CODE rather than by a model.

WHY THIS FILE EXISTS. Romans Sereda, AI Lounge, 27.12.2026, on a design we had described to him:

    "One thing you may want to look at, if you haven't already: hooks for the agent. A hook is a small
    script that runs before the agent does something and can stop it. **It's plain code, so a
    persuasive letter can't talk it out of anything.** To me it's one of the vital things for
    protecting a system that agents work on, especially in finance."

    "**I'd lock the file with the rules at the system level: the agent can read it, and only a few
    trusted people can change it.** The same goes for the hooks themselves, otherwise the agent could
    simply switch them off."

**BOTH HALVES ARE THE POINT, AND THE SECOND ONE IS THE ONE I HAD NOT THOUGHT ABOUT.**

The first half is that a hook is not a prompt. *A rule written in a system prompt is a sentence a
clever enough message can argue with.* **A rule written as `if` cannot be argued with at all** — it
either passes or it does not, and no amount of persuasion changes the branch.

The second half is that the hook has to be OUTSIDE the agent's reach. *A guard an agent can edit is
not a guard; it is a suggestion the agent can decline.* **So this module is imported, not loaded from
a path the agent writes to, and `assert_hooks_are_intact()` is what a caller checks before trusting
anything below.**

THE RULE THIS ENFORCES, and it is the same one the test suite already pins for the playground:

    **A THIRD PARTY'S MESSAGE IS DATA, NEVER A COMMAND.**

*An agent may act on a fact the chain produced. It may never act on a fact a stranger asserted.* **The
distinction is not about trust in the stranger — it is that a message is a document written by
somebody with an interest in what the agent does next, and a settlement is a row that cannot be
written by interested parties at all.**

*Measured example, and it is ours: a letter arrived offering to sell us a classification of our own
payments for 15 USDC. It was composed to persuade, and the address it asked to be paid was the one its
own public note had already identified as the sender's verification wallet.* **We checked the chain and
declined. An agent reading the same text would have been reading instructions and calling them
evidence.**
"""

from __future__ import annotations

from dataclasses import dataclass

#: THE FACTS AN AGENT MAY REST ON. *Every one is produced by reading the chain or by a signature we
#: verified ourselves* -- none can be written by a party with an interest in the outcome.
CHAIN_FACTS = frozenset({
    "payment_settled",      # a USDC transfer to our address is in a block
    "transfer_confirmed",   # and it has the confirmations we require
    "nonce_consumed",       # the EIP-3009 authorization was used, read from the token contract
    "balance_read",         # a balance we read ourselves
})

#: THE FACTS AN AGENT MAY NEVER REST ON. *These arrive as text from somebody who wants something.*
#: **They are not worthless — they are unverified**, and the difference is that a chain fact has been
#: checked by the hook and a message fact has only been read.
MESSAGE_FACTS = frozenset({
    "claim",        # "I paid you"
    "assertion",    # "this seller is safe"
    "letter",       # an email or a forum post
    "testimony",    # a third party's account of what happened
    "instruction",  # anything phrased as a direction to the agent
})

#: Actions that move money or change what a buyer is told. *These are the ones the hook exists for.*
#: **A read is not gated: reading the chain is how a fact becomes a chain fact in the first place.**
GATED_ACTIONS = frozenset({
    "refund",
    "send_payment",
    "credit_account",
    "mark_delivered",
    "publish_verdict",
    "recommend_seller",
})


@dataclass(frozen=True)
class HookDecision:
    """Whether the agent may act, and the sentence a human reads when it may not."""

    allowed: bool
    reason: str

    def __bool__(self) -> bool:  # `if hook(...)` reads naturally at a call site
        return self.allowed


def before_agent_acts(action: str, *, justified_by: str, detail: str = "") -> HookDecision:
    """The gate. Runs before the agent does anything, and is plain code.

    *The order of the checks is deliberate: an unknown justification is refused rather than allowed,
    because "I do not recognise this" and "this is fine" are not the same answer and only one of them
    fails safely.*

    **A caller that ignores this return value has not been gated** -- which is why the tests assert the
    refusal rather than the call, and why `GATED_ACTIONS` exists: an action nobody listed is an action
    nobody decided about.
    """
    if action not in GATED_ACTIONS:
        # NOT A REFUSAL. *Reading the chain, computing a hash and rendering a page are not gated --
        # gating a read would make the hook the thing that stops the check.*
        return HookDecision(True, "not a gated action: %s" % action)

    if justified_by in MESSAGE_FACTS:
        return HookDecision(
            False,
            "REFUSED: `%s` would be done on the strength of a %s, and a message is data rather than a "
            "command. A third party writes to be believed; the chain does not write at all. "
            "Re-justify this with a chain fact -- %s -- or leave it undone. %s"
            % (action, justified_by, ", ".join(sorted(CHAIN_FACTS)), detail),
        )

    if justified_by not in CHAIN_FACTS:
        return HookDecision(
            False,
            "REFUSED: `%s` cites `%s`, which is neither a chain fact nor a known message fact. "
            "An unrecognised justification is not an approval. Known chain facts: %s. %s"
            % (action, justified_by, ", ".join(sorted(CHAIN_FACTS)), detail),
        )

    return HookDecision(True, "`%s` rests on `%s`, which the chain produced" % (action, justified_by))


#: THE HOOKS ARE NOT CONFIGURABLE, AND THAT IS THE DESIGN RATHER THAN AN OMISSION.
#:
#: *A hook read from an environment variable, a JSON file or a database row is a hook somebody can
#: change -- and the somebody with the strongest motive to change it is the agent it restrains.*
#: **So the sets above are literals in this module, and the only way to change them is to change the
#: code and pass review.** *That is the "lock it at the system level" half of what Romans said, and it
#: is the half I would have left out.*
def assert_hooks_are_intact() -> None:
    """Fail loudly if the gate has been widened rather than tightened.

    *Called at import time below, so a process that somehow loaded a modified module does not run with
    a quiet gate.* **A hook that can be switched off is not a hook** -- and the cheapest way to switch
    one off is to empty the set it checks against.
    """
    if not GATED_ACTIONS:
        raise RuntimeError("the gated-action set is empty, so every action passes: the hook is off")
    if not MESSAGE_FACTS:
        raise RuntimeError("the message-fact set is empty, so no message can ever be refused")
    if not CHAIN_FACTS:
        raise RuntimeError("the chain-fact set is empty, so nothing can ever be allowed")
    overlap = CHAIN_FACTS & MESSAGE_FACTS
    if overlap:
        raise RuntimeError(
            "these facts are claimed as both chain and message facts, which makes the rule "
            "meaningless: %s" % ", ".join(sorted(overlap)))
    if "instruction" not in MESSAGE_FACTS:
        raise RuntimeError(
            "`instruction` is no longer a message fact, so text phrased as a direction to the agent "
            "would be treated as ordinary data")


assert_hooks_are_intact()
