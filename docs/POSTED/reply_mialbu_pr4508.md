# The reply to the maintainer's review on `x402-foundation/x402#4508` — posted 29.12.2026

**Where:** `#issuecomment-8188031224` (the reply) and `#issuecomment-8188083500` (a one-line correction
of the commit SHA named in the first one).

**To:** **`mialbu`, a maintainer of the x402 specification repository**, who put **`CHANGES_REQUESTED`**
on our pull request on **15.12.2026** asking for two changes.

**Why this had to be written at all, and it is the finding rather than the letter:** *the review sat
unread for fourteen days because every GitHub reader this project owns reads **comments**, and a review
is a different object.* The thread's last comment genuinely was ours (18.12), so the pull request looked
answered from every surface we had ever looked at. **And its first item had been announced as done in
that 18.12 comment and never committed** — the message quoted the exact wording "as added to item 5"
while the branch still carried only the original +12/−0. *A claim of a change is not the change.*

**What the two comments do:** *answer both review items by name and say which one was not actually done
when it was announced; state that the six red workflows are runs with no jobs and no log at all; and
correct the commit SHA after the first attempt went in unsigned through the contents API and had to be
replaced by the signed `e7312cbbea`.*

## Comment 8188031224

@mialbu — both changes are in, and the first one needs a correction on my side first.

**The dropped-field line was announced here on 18.12 and never committed.** I described the wording as
"added to item 5"; the branch still carried only the original patch, and `421c5705` is the commit that
claim was about. So the first item of your review was not answered by a rebase or by anything else — it
was answered in a comment while the file stayed untouched. That is what the two-week silence was, and it
is fixed in `0c0b65d8c6`, the head of this branch now.

**Both items, in `docs/extensions/bazaar.mdx` item 5:**

1. **Trimmed.** The "no seller-side update or delist call", "no guarantee of a scheduled re-crawl" and
   "ages in place" sentences are gone. What remains is what follows from the snapshot model: a change
   does not propagate until another call settles through that resource, the call may be any paying
   client's, and `lastUpdated` against your last settle is a comparison to make rather than an indexing
   defect to report.
2. **Added.** The dropped-field check, in the wording agreed with @axveritasprotocol: what the client
   echoed, whether the field sits in `resource` rather than in the `bazaar` extension, then the service
   metadata rules — with the per-field soft-drop named, because a value that passes the first two and
   still does not appear is usually a dropped field rather than an ignored one. A `serviceName` over 32
   characters is discarded while `tags` and the description in the same payload refresh.

**On the six workflows marked red against the previous commit:** each is a run with no jobs and no log at
all. A run that never started a job cannot have run tests, and this patch is one Markdown file. A run on
the new commit will need a maintainer to approve the fork workflows before it can report anything.

## Comment 8188083500

A correction to the line above, before anyone looks at the wrong object: the commit is **`e7312cbbea`**,
not `0c0b65d8c6`.

The first attempt went in through the contents API, which does not sign, and this repository requires
signed commits — so it was replaced rather than left standing. The branch is now the signed `e7312cbbea`
on top of the unchanged `421c5705`. The file content is exactly what I described above; only the SHA
changed.
