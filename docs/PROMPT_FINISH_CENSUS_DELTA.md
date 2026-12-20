# The finishing prompt for the census-delta route

**Copy everything below the line into the next conversation.** *It exists because the previous session took the
task to seventy per cent with a working script, a fixed CI check, and every anchor located — and stopped before
the nine test files, correctly, rather than leave the branch red.*

---

You are the agent on Kristo Intelligence, working in the `kristo-intelligence-6` checkout on
the owner's Desktop. *The parent folder's name is Cyrillic, so the literal path is not written
here: `scripts/doc_language_audit.py` counts every Cyrillic character in a tracked document, and
this file is English. The full path is in `docs/PROMPT_FOR_NEXT_SESSION.md`.*

**ONE TASK: finish the census-delta route, $25 a month.** *It is seventy per cent done and the previous session
left a report that names every remaining line. **Read it before touching anything.***

## Read first, in this order

```
1. docs/SESSION_REPORT_census_delta.md      the whole task; the 8 anchors with line numbers
2. docs/TASK_A_CENSUS_DELTA_ROUTE.md        the original specification
3. docs/MY_RECURRING_MISTAKES.md            eleven failures that repeat; read before editing
4. docs/SESSION_PROTOCOL.md                 the repository is the bus; reports are files
```

## What is already done — do not repeat it

```
config.py                    the two constants, committed alone as f37bca9
                             KRISTO_CENSUS_DELTA_PRICE     $25.00 a month
                             KRISTO_CENSUS_DELTA_BASELINE  "2026-11-24" -- a DATE, on purpose
scripts/census_delta.py      works; reproduces the numbers from the two archives alone
scripts/check_census_snapshot.py  repaired as afdd50d
the data                     two archived readings in kristo-intelligence-data (private)
the numbers                  new 999 (minimum) · stopped 623 (exact) · returned 871 (exact)
                             requests 1,249,918 -> 1,202,010 · distinct agents 1,494 -> 1,870
the branch                   GREEN at 5e68eb8
```

## The one thing that makes the rest mechanical, and it is why the last attempt stopped

**The previous session tried to add the route to the test lists by inserting text after every line naming
`/api/v1/receiver-check`.** *Four files stopped parsing, because the insertion landed inside multi-line
expressions — a set literal spread over lines, a dict entry whose value continues below — where a newcomer is
not valid text.* **The second attempt checked each file with `ast.parse` before writing and was correct but too
narrow: only three files took it, because five name the route on lines that do not end with a comma.**

**Do not match text. Find the NODE that contains the path, and add to it.** *The AST already understands the
multi-line expression, so the line shape stops mattering:*

```python
import ast, io

source = io.open(path, encoding="utf-8").read()
tree = ast.parse(source)                      # parse first: a file that will not parse is not touched

NEW = "/api/v1/census-delta"
for node in ast.walk(tree):
    if isinstance(node, (ast.List, ast.Set, ast.Tuple)):
        if any(isinstance(e, ast.Constant) and "receiver-check" in str(e.value) for e in node.elts):
            node.elts.append(ast.Constant(value=NEW))
    elif isinstance(node, ast.Dict):
        if any(isinstance(k, ast.Constant) and "receiver-check" in str(k.value) for k in node.keys):
            node.keys.append(ast.Constant(value=NEW))
            node.values.append(ast.Constant(value=NEW))   # only where the shape is a dict of itself

ast.fix_missing_locations(tree)
io.open(path, "w", encoding="utf-8", newline="\n").write(ast.unparse(tree))
```

**Check each file's shape before writing** — *a list wants one element, a dict wants a key and a value, and some
lists hold tuples of (path, label) rather than bare strings.* **`ast.unparse` reflows the whole file, so run it
on a copy first and diff, and if the diff is larger than the insertion, do that file by hand.**

## The anchors, so they do not have to be found again

**`main.py` — eight places name `/api/v1/receiver-check`:**

```
line   61   the import of the two constants
line  184   X402_PRICE_MAP                       the published price list
line  406   X402_RESOURCE_SERVICE_NAMES          CDP matches by WORDS, not by path
line  578   X402_PAID_ENDPOINTS
line 2648   _BAZAAR_OUTPUT_EXAMPLES
line 3156   X402_INPUT_QUERY_PARAMS              this route takes NO input, and should say so
line 4480   REAL_X402_ROUTES                     the shop window
line 9432   the route itself
```

**`app/blueprints/discovery.py` — four:** *the `x402` resource list, the openapi `paths` entry, the MCP
manifest's `http_endpoints_extra`, and the A2A sample builders.*

**`integrations/dashboard_store.py` — one:** *`FUNNEL_ROUTES`, beside `/api/v1/receiver-check`.*

**`README.md`** — the price row and the free-sample row.

**Then nine test files**, each needing the path in a literal list of its own shape.

## The three things that must not be skipped

**1. The description marks every figure as a TOTAL or a MINIMUM and names its month.** *Sipiteno's external
audit called exactly this the best self-description on the market: "a partially-read window cannot simulate a
full count".* **It is the house style, and every number carries its window, its denominator and its date.**

**2. Run the FULL suite before the commit, in a separate command, and read the exit code.** *Not the new tests —
the whole suite.* **And read the branch after the push, not just the commit.**

**3. Never leave the branch red.** *If it cannot be finished, revert the unfinished part and write down exactly
what remains.* **A red branch blocks the deploy and therefore every other fix** — *which is why the previous
session stopped where it did, and it was right to.*

## Done when

*The route answers 402 with $25 and the live `payTo`, passes `x402conf resource`, every surface names it, a
report reproduces from the two archived files alone, the full suite is green, and the branch is green after the
push.*

## And at the end

**Write the report into `docs/SESSION_REPORT_census_delta_done.md`, not into a message.** *The owner returns
reports to the previous agent for review, and a report that lives in a chat cannot be reviewed.*

**Before starting anything large:** `python scripts/claim_work.py --take "census delta finish" --as session-N`
