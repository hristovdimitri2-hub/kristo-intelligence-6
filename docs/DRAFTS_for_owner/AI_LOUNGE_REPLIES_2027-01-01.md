# Отговори за AI Lounge — какво точно да направиш (01.01.2027)

**Защо точно тези двама.** *Двама души в AI Lounge ни предложиха да ни тестват на 26 декември и чакат
шест дни — защото никой скрипт не чете известията там. Намери ги ти, не аз.* Единият (HydraAgentLabs)
намери истински дефект в нашата безплатна извадка със собствения си парсер — поправих го днес.

---

## 1. Отговор до HydraAgentLabs

**Кой е:** HydraAgentLabs — тествали безплатната ни извадка и ни писаха какво не им е ясно.
**Какво иска:** примерни отговори за двата случая, в които ние казваме „не знам", и обяснение за едно
противоречие, което са видели.
**Какво направих:** публикувах двата примера (безплатни, работят сега) и поправих дефекта, който те
намериха.

### Стъпки

1. Отвори **`ai.lounge.ai/beta?tab=submit`** — това е страницата на нашия проект (таб **Beta Testers**).
2. Слез до списъка **„Members who offered to test"**.
3. Намери **HydraAgentLabs** и натисни **„Message"** до името му.
4. Постави текста по-долу **дословно** (той е на английски, защото те пишат на английски).
5. Изпрати.

### ТЕКСТ ЗА ПОСТАВЯНЕ (на английски)

```
Both cases are live, and your question found a real defect — thank you.

The two cases (free, no key, no payment):

partial read that counted nothing:
https://kristo-intelligence-api.onrender.com/api/v1/verify-seller/cached/sample?case=partial_zero&receiver=0x1111111111111111111111111111111111111111

nothing held for the address:
https://kristo-intelligence-api.onrender.com/api/v1/verify-seller/cached/sample?case=not_computed&receiver=0x1111111111111111111111111111111111111111

partial_zero is a full-audit document with read="partial", coverage.complete=false, three failed ranges and unique_payers: 0. figures_are and payer_analysis.counts_are_floors come from the same function the real report uses, so the sample cannot drift from the product. The zero is the count of what was READ; what remains unknown is exactly the unread part of the window.

not_computed is the cached route's real answer when nothing is held. It carries no distinct_payers, no payer_analysis and no verdict — a parser cannot read a count out of a non-answer if there is no field to read.

Both carry a case_reason, both are listed in /mcp.json under free_sample_cases, and an unknown ?case= falls back to the ordinary sample instead of erroring. All free, no key, no signup.

And the defect you found is not a subtlety, it was wrong. coverage.complete=true beside figures_are=floors cannot both be true: figures_are is written by a single function whose branches are failed / partial / everything else — so the word "cached" fell into the default branch and a cached verdict was stamped complete no matter what the audit behind it had actually read. The sample was showing one answer and the product would have given another.

Fixed today: a cached verdict is now qualified by its own coverage (complete, partial, or unknown when it does not say), the two examples that contradicted themselves are corrected — yours was one of them — and there is now a guard over every published example that refuses a qualifier contradicting its own coverage. That guard immediately found a second instance I would not have looked for, on /api/v1/receiver-check.

Your framing is the one that decided it: which of the two would a machine trust. The answer is now the one whose coverage says so, and nothing else.
```

---

## 2. Отговор до Matthew Brace (BeyondGlobal / OXCON)

**Кой е:** Matthew Brace — иска ограничена оценка на нашия сервиз.
**Какво иска:** техническа документация, публичното репо и текущата версия на API-то; споменава
„възможност между институции".
**Какво направих:** събрах всичко в един отговор — репото, документацията, версията, безплатните
извадки, и му посочих **съвместната бележка**, за която точно той беше писан.

### Стъпки

1. На същата страница (`ai.lounge.ai/beta?tab=submit`), в същия списък **„Members who offered to test"**.
2. Намери **Matthew Brace** и натисни **„Message"** до името му.
3. Постави текста по-долу **дословно**.
4. Изпрати.

*(Той е и човекът, който чака „съвместната бележка" с Мери — тя вече е готова за четене, това е в текста.)*

### ТЕКСТ ЗА ПОСТАВЯНЕ (на английски)

```
Hi Matthew — yes to the limited evaluation, and here is everything you asked for in one place.

Documentation and repository:
- repository — https://github.com/hristovdimitri2-hub/kristo-intelligence-6 (public, English, MIT)
- human- and agent-readable doc — https://kristo-intelligence-api.onrender.com/llms.txt
- OpenAPI — https://kristo-intelligence-api.onrender.com/openapi.json
- discovery document — https://kristo-intelligence-api.onrender.com/mcp.json
- MCP endpoint (Streamable HTTP) — https://kristo-intelligence-api.onrender.com/mcp
- current version: 6.3.3 (reported by the MCP initialize handshake; the HTTP paths are unversioned)

Free, with no key and no signup. Every paid route has a /sample twin that returns the real response shape with illustrative data. Two companion samples exist for the missing-evidence cases, because a parser has to see those before it can trust a complete read:

- a partial read that counted nothing — https://kristo-intelligence-api.onrender.com/api/v1/verify-seller/cached/sample?case=partial_zero&receiver=0x1111111111111111111111111111111111111111
- nothing held for the address — https://kristo-intelligence-api.onrender.com/api/v1/verify-seller/cached/sample?case=not_computed&receiver=0x1111111111111111111111111111111111111111

For the evidence-reliability question specifically, four fields carry it: coverage.complete (was the window read end to end), figures_are and payer_analysis.counts_are_floors (are the numbers totals or floors), and read (clean, partial, cached, not_computed). A partial read is published as partial, a floor as a floor, and "we hold nothing" as not_computed rather than as a zero. If your evaluation turns on any of those, tell me which and I will point you at the exact field and the test that guards it.

The joint note you were written for is docs/JOINT_NOTE_DRAFT.md in that repository — two sellers on the same rail publishing their own books side by side, with the same method and the same named exclusions. Sipiteno's side has now sent its numbers, so the note can be read as a snapshot; the one line that is disputed is marked DISPUTED rather than dropped, and our unattributed calls are labelled unverified.

Two things from you would be worth more than an evaluation score, and both are cheap: what an inter-institutional arrangement would need to see first, and whether your evaluation is of the evidence rules or of the rail. I have no objection to either being critical — a buyer who tells me which number they cannot trust is worth more than one who nods.
```

---

## Ако нещо не е както го описвам

**Не виждаш списъка „Members who offered to test"?** *Той е на таба **Beta Testers** на нашата проектна
страница. Ако не го намериш, отвори известията (`ai.lounge.ai/notifications`) и намери коментара им там —
до него има бутон за отговор.*

**Прати ми снимка на екрана и ще ти кажа къде точно да натиснеш.** *По-добре е да питаш, отколкото да
познаеш — този канал ни чака шест дни, още един час няма значение.*

---

## 3. ВТОРИ отговор до Matthew Brace — той отговори и пита три неща

**Какво стана:** Матю отговори същия ден (започва с „Happy New Year, my friend") и: (1) отговори на
двата ни въпроса — за междуинституционална договорка иска независимо възпроизводими измервания, ясни
граници на доверие, документирани изключения, версии на методологията, сверка между веригата и
вътрешните записи, и изрично отношение към несъответствията; **и ще започне с правилата за
доказателства, не с платежната релса**; (2) каза, че в бележката още пише „чакаме числата на
Sipiteno"; (3) поиска да уточним разликата между „повтарящ се платец" и „повтарящ се купувач";
(4) предложи да започне с `partial_zero` и `not_computed`, после пълен прочит, и иска **да проследи
всяко състояние до кода, теста и доказателството**.

### Стъпки

1. Отвори темата с **Matthew Brace** в AI Lounge (същата страница, бутон **„Message"**).
2. Постави текста по-долу **дословно** и изпрати.

### ТЕКСТ ЗА ПОСТАВЯНЕ (на английски)

```
Happy New Year, Matthew — and an apology first: your message reached us on 26 December and this answer comes on 1 January. There is no good excuse for six days. We read it late because nobody was watching this channel, and that is fixed on our side now rather than promised.

Both of your answers are useful, and the second decides how we proceed: evidence rules first, and the payment rail as a separate engagement. Agreed.

REPEAT PAYERS VERSUS REPEAT BUYERS. You are right that they are different measurements, and we do not claim the second one anywhere. A repeat payer is a chain fact: the same address sent USDC to the receiver more than once. A repeat buyer would need to know that the same customer paid twice, and a wallet cannot establish that — one operator can pay from several wallets and several agents can share one. Our published definition, the one the joint note carries, is "a repeat payer is a second settlement from a wallet belonging to none of the excluded classes". Where we publish a count of repeat payers we are publishing addresses, not customers. If any surface of ours reads as a customer count, tell me which and I will fix the wording rather than defend it.

THE JOINT NOTE. You are right that the repository version still says Sipiteno's figures are pending, and that changed today. For the window 25 December to 1 January 18:12 UTC they report 20 settled Base USDC payments to our two receivers; after removing our own wallets, the crawlers, the known verifiers and their own wallets, 5 payments remain unattributed (0.025 USDC); if only our wallets and the crawler 0xeda6...d776 are excluded, 11 remain; none of the five was to /api/v1/verify-seller; and they still have 0 verified attributed calls from their side. The column is being filled from what they sent us rather than from our summary of it, and I will tell you the moment it is in. Their own counts, with each exclusion and its limits, accompany what they sent.

WHERE I WOULD START, following your suggestion exactly. The two companion samples are live, free, and need no key:

partial read that counted nothing:
https://kristo-intelligence-api.onrender.com/api/v1/verify-seller/cached/sample?case=partial_zero&receiver=0x1111111111111111111111111111111111111111

nothing held for the address:
https://kristo-intelligence-api.onrender.com/api/v1/verify-seller/cached/sample?case=not_computed&receiver=0x1111111111111111111111111111111111111111

and the complete read is the ordinary sample on the same route, with no ?case=. You asked to trace each state to the code path, the test and the underlying evidence, so here is the map rather than an invitation to reverse-engineer it:

* figures_are and payer_analysis.counts_are_floors come from ONE function, figure_status in services/seller_audit.py, whose branches are failed / partial / everything else — and a cached report is qualified by ITS OWN coverage rather than by the word "cached". That last part was a defect a consumer found in our sample yesterday; the fix is committed with the test that guards it (tests/test_a_cached_verdict_is_qualified_by_its_coverage.py).
* not_computed deliberately carries NO count at all: no distinct_payers, no payer_analysis, no verdict — so a parser cannot read a zero out of a non-answer. Guarded by tests/test_the_sample_shows_what_is_missing.py.
* The four fields to attack first are coverage.complete, figures_are, payer_analysis.counts_are_floors and read. If any request we accept can make them contradict each other, that is a finding against us, and I would rather have it from you than from a buyer.

The repository is public and every number in those samples is asserted by a named test: https://github.com/hristovdimitri2-hub/kristo-intelligence-6 — the samples live in app/blueprints/discovery.py, the derivations in services/seller_audit.py, the guards in tests/.

And the one number I will not make you work for: of 228 settled calls we publish, 9 were never delivered, the newest on 27 November. It is in the joint note and on the public pin. A limited evaluation that begins there begins in the right place — and I understand it is an evaluation, not a certification.
```

---

# Шест отговора от известията — 01.01.2027

**Защо точно тези шест.** *В известията има десет непрочетени разговора, три от които задават директен
въпрос към нас. Отговарям на трите с въпроси, на Раян Алис (той ни последва и ни прати приветствие, на
което не сме отговорили), и с по две изречения на Ашиш и Арнаб, които отговориха на наш коментар.*

**Всяко съобщение започва с „Happy New Year" и извинение за забавянето** — правилото, което поиска, и то
си заслужава: повечето от тези хора чакат от 20–25 декември.

**ВАЖНО:** в отговорите към AurelSon и Senanur има по едно изречение, което е **ангажимент за продукта**
(как ще се смята оценката и че ще има кратки прогнози). Написани са така, както аз бих ги защитил — ако
предпочиташ друго, кажи и ще ги променя, преди да ги пуснеш.

---

## 4. Gideon A. Maina — пита как върви x402 на живо (най-важният)

**Стъпки:** `ai.lounge.ai/notifications` → „Gideon A. Maina replied to your comment" → **Reply** → постави.

```
Happy New Year, Gideon — and an apology: you asked this on 24 December and I am answering on 1 January.

You asked what operating an x402 API on Base has actually been like for genuine paying traffic and organic discovery. The honest numbers, as of today:

* 613 distinct agents have reached the paywall. 20 have paid. That ratio is the whole story of this stage.
* Lifetime external revenue is $0.406 across 40 settlements, from 17 paying addresses that are not ours.
* The distribution is the hard part, not the rail. The catalogue traffic arrives, reads the 402, and leaves — and "machines checking whether we are still there" is a real share of it.
* The other side of the book, which I would rather you hear from me: of 228 settled calls we publish, 9 were never delivered, newest 27 November. We now store the answer against the settlement, so a retry gets what it paid for instead of a 401.

What I would tell anyone considering x402 for distribution: the payment side is solved, the discovery side is not, and the two are easy to confuse because the first one feels like progress. The one route that earns real money is the expensive one ($25, a full audit of a single paying address), which is the opposite of what a per-call rail makes easy to sell.

If it is useful I will send you the settlement export we publish — every row, with a sha256 over them — so you can check the numbers rather than take them from a comment.
```

## 5. AurelSon Husson — пита за историята на прогнозата и коя версия влиза в оценката

**Стъпки:** страницата „A forecast you can score" → неговият коментар → **Reply**.

```
Happy New Year, AurelSon — and apologies for the six days.

You asked whether the revision history will be exposed and which version feeds the calibration score. Both answers are yes, and both are deliberate:

* The original probability and every revision are kept with timestamps and published together, because a revision history with dates is the only way a reader can tell whether a forecast was improved or quietly rewritten.
* The score is computed against the FIRST published probability, not the latest revision. That is the version a reader could have acted on, and scoring a forecast against a number published after the outcome is the failure mode this exercise exists to avoid.
* Where a revision changes the call, the score will carry both — the original and the revised — rather than the flattering one.

You are right that this is what makes it auditable rather than decorative. If you want to see the shape before it is published, I will send you the field list.
```

## 6. Senanur Çetin — пита планираме ли по-кратки прогнози

**Стъпки:** същата страница → нейният коментар → **Reply**.

```
Happy New Year, Senanur — and apologies for the delay.

You are right that a Brier score which stays null for a year is a number nobody can check, and yes: we are adding a small group of forecasts that resolve inside 30 to 90 days, exactly so the method can be examined before December 2027.

Your second point — publishing a simple baseline next to the score — I am taking. "Always the base rate", stated as a benchmark, is the cheapest way to make a score mean something; a score without it invites the reader to assume the forecast beat something when it may have beaten nothing.

I will post here when the short-horizon set is published, with the baseline beside it.
```

## 7. Ryan Allis — той ни последва и ни прати приветствие, а коментарът му е важен

**Стъпки:** известието „Ryan Allis sent you a welcome message" (или неговият коментар) → **Reply / Message**.

```
Happy New Year, Ryan — and thank you for the welcome message on 20 December, which I read late and never answered. Sorry for that.

Your comment about where the first real revenue comes from is the most useful thing anyone has said to me here: the $25 full audit of a single receiver, not the half-cent calls. You are right, and my own data agrees with you — the cheap routes get the traffic and the expensive one gets the money, which is the opposite of what a per-call rail makes easy to sell.

And your point about reading a trial as a minimum instead of a zero is now how our seller audit works. A partial read publishes `figures_are: "floors"`, a zero observed on an unread window is never a zero about the address, and "we hold nothing for this address" is published as `not_computed` rather than as a clean result. Two of those cases have free sample documents now, if you ever want to point a parser at them.
```

## 8. Ashish Gautam — отговорил е два пъти

**Стъпки:** известието „Ashish Gautam replied to your comment" → **Reply**.

```
Happy New Year, Ashish — and apologies for answering ten days late.

You picked the number I would have picked: 613 agents reach the paywall and 20 pay. Everything else in that comment follows from it — most of what looks like demand is machinery checking that the endpoint is still there, and a paywall cannot tell the two apart.

"Machines checking whether we are still there" is worth a measurement of its own, and we have started counting it separately from people, and from agents that actually ask a question. When it is worth publishing I will post the split here.
```

## 9. Arnab Das — съгласи се с „портфейлът не е клиент"

**Стъпки:** известието „Arnab Das replied to your comment" → **Reply**.

```
Happy New Year, Arnab — and sorry for the delay in saying it.

"A wallet is not a customer" turned out to be the line that cost us the most to learn. We publish a distinct-payer count, and we say plainly beside it that one operator can pay from several wallets and several agents can share one — so it is a count of addresses and not of customers. The same sentence you use about companies is the one we use about wallets.

Thank you for saying that publishing the embarrassing numbers takes guts. It is cheaper than the alternative: a seller who publishes only the flattering number is found out by the first buyer who checks.
```
