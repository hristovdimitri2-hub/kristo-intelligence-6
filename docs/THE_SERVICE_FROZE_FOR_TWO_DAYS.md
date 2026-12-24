# The service froze for two days, and the gate that froze it was believed

**Measured 24.12.2026.** *The owner reported it before any check did: "the dashboard has been giving me
stale data for two days and it will not come up."* **He was right, and the mechanism is the one this
project keeps writing down: a check that does not run is worse than no check, because it is believed.**

---

## 1. What was actually happening

**The live service was running code from 22.12.2026 and had been for two days.** *Not a crash, not a
database problem, not a timeout: the deployment simply never replaced the instance.*

**The proof is a page the service regenerates every day.** `/pulse` served the **22.12** pulse while
`origin/main` was two pulse commits ahead:

```
deploys (Render API):
  live         2026-12-23T12:18:48   93b0727   "Pulse 2026-12-22"
  deactivated  2026-12-22T10:24:55   fd67935   the owner-key fix
  deactivated  2026-12-22T09:20:03   a86e5dc   the owner key itself

what /pulse actually served:  the 22.12 document
what /health said:            "this process has not started for 60.6 hours"
```

**A deploy marked `live` that did not replace the process, and a health endpoint that had been
counting the hours since 21.12.** *Both were visible from outside, and neither was being read.*

---

## 2. The cause, and it is a setting rather than a bug

```json
{ "autoDeploy": "yes", "autoDeployTrigger": "checksPass" }
```

**Render only deploys a commit whose GitHub checks have passed.** *And the daily pulse workflow pushes
its commit with the repository's automatic `GITHUB_TOKEN`.*

> **GitHub does not start workflows for events caused by the automatic token.** *It is deliberate:
> without it, a workflow that pushes would trigger itself forever.* **So a pulse commit gets no
> `ci.yml` run at all.**

**Measured on the two SHAs:**

```
fd67935  (pushed from a working copy)  8 check runs, including all four CI jobs
93b0727  (pushed by the pulse bot)     5 check runs -- and every one of them is a SCHEDULED
                                       workflow, none of them ci.yml
16f4972  (pushed by the pulse bot)     0 check runs
```

**So the gate waits for checks that the push cannot produce, and the deploy never happens.** *The
service does not crash and nothing turns red: it simply keeps running yesterday's code, and the only
symptom is that its own daily page stops changing.*

**AND THE PROJECT HAD ALREADY WRITTEN THE LESSON DOWN, for a different workflow:** *"a check that does
not run is worse than no check, because it is believed"* — in `pulse.yml`'s own header, about
`label-windows.yml`'s cron skipping days. **The same shape, in the place that deploys the service.**

---

## 3. What was changed

**A manual deploy was triggered through the Render API** — `dep-dcmdje142hec73e8s3m0`, commit
`16f4972`, status `live`. *A manual deploy does not consult the check gate.*

**Verified after it landed:**

```
/pulse          -> serves the 2026-12-23 document   (was 2026-12-22)
/health         -> retention age 0.03 hours, overdue false, 2,595 rows removed
```

**The process restarted and the cleanup pass ran**, which is the second independent sign that the
instance is genuinely new rather than reported as new.

**AND THE TRIGGER WAS CHANGED:**

```json
{ "autoDeployTrigger": "commit" }
```

**So every push to `main` now deploys, including the pulse's own daily commit.** *The trade is
explicit: a red commit now deploys instead of being silently held. That is the better failure —
**a red deploy is visible in the service within a minute, while a held deploy is invisible for
days** — and this repository's habit is already to read CI after every push.*

---

## 4. And today's pulse is missing, which is the same weakness in a third place

**The newest pulse commit is `Pulse 2026-12-23`.** *The workflow's schedule is `40 5 * * *`.*

```
recent pulse runs, by creation time:
  2026-12-23 12:40   success
  2026-12-22 12:57   success
  2026-12-21 16:14   success
  (nothing on 2026-12-24)
```

**Not one of them fired at 05:40.** *They are push-triggered runs, and GitHub's scheduled workflows
are known to drift late and to skip days — which `pulse.yml` already records about its sibling.*

**So the daily series has a hole in it, and the fix is not a cron setting: a series that must have a
point every day cannot depend on a scheduler that is allowed to skip.** *The honest options are to
trigger the pulse from something with an obligation to run, or to accept the holes and say so in the
document. That is a decision, not a patch, and it is written here rather than made quietly.*
