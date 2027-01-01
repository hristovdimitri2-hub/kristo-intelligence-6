# Два отговора за AI Lounge — какво точно да направиш (01.01.2027)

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
