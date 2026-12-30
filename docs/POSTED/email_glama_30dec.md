# Email to Glama support — the removal they are waiting on was withdrawn on 17 November

**Sent:** 30.12.2026 17:29:24Z from `hristovdimitri2@gmail.com` to `support@glama.ai`, cc `frank@glama.ai`.
**Subject:** `Re: Your MCP server "kristo-intelligence" has an existing listing that needs review`
**Draft:** §DE in `docs/OUTREACH_DRAFTS.md`. **Read back:** present in `[Gmail]/Enviados`; no new bounce
(the only mailer-daemon message in the window is the Pharos deferral of 29.12).

## What the mailbox showed, and it was not what our own records said

The six-month history is in Gmail, in dated messages, and it changes the question from *"Glama will not list
us"* to *"Glama is waiting for one reply"*:

| date (2026) | what happened |
|---|---|
| 05.09 | first `servers` submission **not approved** — *"The README does not describe an MCP server"*, with that reason named |
| 17.09 08:15–08:20 | connector `kristo-intelligence` submitted, then **approved** — with a claim link |
| 21.09 22:01–22:05 | server `kristo-intelligence` submitted, then **approved** |
| 21.09 23:30 – 22.09 07:17 | **Build failed ×4**, each failure carrying a log URL that needs a session to open |
| 22.09 | Frank Fiegel writes personally: *"I saw you ran into an error… I will try to fix it"* |
| **09.10 20:54** | **"You now manage Kristo Intelligence on Glama"** and **"You now manage kristo-intelligence"** — ownership granted on both |
| 01.11–03.11 | we ask, three times, to either unstick the stale record **or remove it** so we can resubmit |
| **17.11 08:32** | we withdraw the removal in writing: *"I will not resubmit or remove anything. Please review and activate the existing listing so I can claim it."* |
| **25.11** | Frank: *"Regarding the removed server, it looks like someone in your team has requested the server to be removed."* |
| 26.11 | we send the dated record back to him, ticket `#160212386` |
| **01.12 12:25** | Glama, again: *"matches an existing listing that is currently unavailable… **Please reply to this email so we can review the existing listing. Do not resubmit or remove anything.**"* |
| 28.12 | our reply in that thread (ticket `#175400017`) |

**So the record was deleted on a request we had already withdrawn six days earlier, and Glama's own
instruction — sent twice — has been to reply rather than resubmit.** Three replies have gone; the page has not
moved.

## What the letter adds that the earlier ones did not

1. **The one ask, in one sentence**, taken from their own instruction.
2. **The withdrawal, quoted from our own sent mail with dates**, and an explicit statement that the removal
   request was ours and legitimate when it was made — *no argument about who asked what, only about what is
   superseded.*
3. **The measurement that makes it a review rather than a build:** the badge URL resolves against a real
   record — *"rated B" in early November, "This MCP server is not listed on Glama" on 30.12* — and a URL that
   answers with a score and later answers "not listed" is a record whose **visibility** changed.
4. **What is already in place**, so the action is small: `glama.json` and `Dockerfile.glama` in the repository
   root; the connector approved, ownership verified, Healthy, TDQS A 4.4/5.0 over 7 tools; and the official
   registry entry carrying `remotes: [{"type":"streamable-http", …}]`.
5. **Where a "no" goes:** *punkpeye/awesome-mcp-servers#13219*, open since 30 August and waiting on exactly
   this question — so a refusal is an answer we can carry somewhere rather than a dead end.
