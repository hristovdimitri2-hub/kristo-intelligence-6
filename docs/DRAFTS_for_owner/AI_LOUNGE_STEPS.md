# AI Lounge — стъпка по стъпка, с текстовете

**Написано 21.12.2026.** *Всичко, което остана отворено от вчера, по ред. За всяка точка: къде се
цъка и какво се попълва.*

**Език:** всички текстове по-долу са на английски нарочно. Сайтът е английски и браузърът ти го
превежда; ако напишеш нещо на български, всички останали ще виждат български.

---

## 1. Представянето (постът)

**Къде:** AI Lounge → **Дом** → полето за публикация („Публикуване“). *Райън го иска в лично
съобщение — може и като отговор на неговото.*

**Какво:** целият текст от `docs/DRAFTS_for_owner/ai_lounge_post.md`, между двете линии. Нищо не се
попълва — копира се и се публикува както е.

---

## 2. WhatsApp

**Къде:** писмото „Welcome to AI Lounge“ → зеленото копче **„Присъединете се към WhatsApp“**.

**Какво:** нищо не се пише. Само се натиска. *Райън пише, че там се водят ежедневните разговори —
без него постът е витрина, а с него е разговор.*

---

## 3. Лансирай проекта си

**Къде:** AI Lounge → **Изграждане** (Build) → **Лансирай проекта си**.
*Безплатно до края на декември, и след като го пуснеш, всички разработчици в същата категория
получават известие.*

**Какво се попълва:**

**Име на проекта**
```
Kristo Intelligence
```

**Едно изречение (tagline)**
```
Check a seller before you pay it — a live x402 API for AI agents on Base.
```

**Категория**
```
Developer tools / AI infrastructure / Agent payments
```

**Линк**
```
https://kristo-intelligence-api.onrender.com
```

**Хранилище**
```
https://github.com/hristovdimitri2-hub/kristo-intelligence-6
```

**Описание**
```
AI agents are starting to pay for things on their own, and the first thing an
agent needs before it pays a stranger is to know whether that stranger is real.
Nothing on the rail answers that today.

Kristo Intelligence is a live x402 API on Base that answers it from the chain.
Give it any Base address and it reads that address's incoming USDC and returns
the distinct payers, how concentrated they are, how much of the flow is treasury
rather than customers, and an explicit statement of how much of the window it
actually read — so a thin read reports as a floor and never as a zero. It is the
one route here that reads live chain logs per call.

The rest of the surface is market data and reports: trading-agent signals, whale
flow, arbitrage spreads, market stats, a full $25 audit of any single receiver,
and a $25 monthly census delta that says what moved in this market month over
month.

The rule I work by is that the measurement gets published rather than the pitch.
My own trading-signal track record is a losing one and it ships free with every
paid response. Every claim in the repository carries a date and a source, and
says whether it is a measurement or an inference.

No signup, no API keys, no subscription. Pay per call in USDC, from $0.005.

What I want from this community is in the post below: somebody building agents
that pay for data, who will point one at this and tell me where it breaks.
```

---

## 4. Вземи бета тестери

**Къде:** AI Lounge → **Изграждане** (Build) → **Вземи бета тестери**.
*Безплатно до края на декември. Пиши на тестерите и разработчиците в нашата категория.*

**Какво се попълва:**

**Какво търся**
```
Anyone building an agent that pays over x402 with a real client — x402-fetch, the
Coinbase SDK, or a hand-rolled EIP-3009 signature. I want the failure, not the
compliment.

Three things I cannot test from where I sit:

1. A paying client that is not mine. My own key pays my own receiver, so every
   settlement I can prove, I also have a reason to doubt. A stranger's payment is
   the one piece of evidence this service has never had.

2. A client on the second rail — smart wallets, passkey signers, exchange
   withdrawals. Those cannot sign EIP-3009 and have to prove payment with a
   transfer hash instead. Half the agents in the wild are on that rail and I have
   no way to test it.

3. An agent that FAILS to pay. I want to know what an agent does when it gets a
   402 it cannot satisfy, because that is the moment the product either works or
   wastes somebody's afternoon.
```

**Какво струва на тестер**
```
Nothing. Every paid route has a free /sample twin that returns the real response
shape with example data, and the cheapest real call is half a cent.
```

**Какво ще направя**
```
Fix what breaks, and say publicly who found it.
```

---

## 5. Намери клиенти

**Къде:** AI Lounge → **Изграждане** (Build) → **Намери клиенти**.
*100 безплатни на седмица. Описваш на кого продаваш и получаваш хора с професионални имейли и
LinkedIn профили.*

**Какво се попълва — на кого продавам:**

```
1. Developers and teams building autonomous agents that pay for APIs. The agent
   has to decide whether to trust a counterparty before it spends, and that
   decision is what I sell.

2. Anyone who has been burned, or expects to be, by an x402 seller that
   advertised an endpoint and does not answer. One five-cent call says whether an
   address has ever been paid by anybody except its own operator.

3. People publishing or analysing the x402 rail. The demand census and its
   monthly delta are a per-agent measurement of this market built from a seller's
   own request log and published with its method — including the parts that make
   us look small.
```

**И едно изречение за какво НЕ съм:**
```
Not for anyone who wants a dashboard to browse. There is no UI. This is an API
for machines, and the free /sample returns the exact shape before you spend
anything.
```

---

## 6. Публикувай продукта си

**Къде:** AI Lounge → **Изграждане** (Build) → **Публикувай продукта си**.
*Отива в секцията с продукти на членовете, където и хората, и тяхното „Питай AI“ го намират.*

**Какво се попълва:**

**Име на продукта**
```
Kristo Intelligence — x402 API for AI agents on Base
```

**Категория**
```
Developer tools / API / AI agents / Infrastructure
```

**Линк**
```
https://kristo-intelligence-api.onrender.com
```

**Хранилище**
```
https://github.com/hristovdimitri2-hub/kristo-intelligence-6
```

**Цена**
```
Pay per call in USDC on Base, from $0.005. No signup, no API key, no
subscription. The full price list is in the README.
```

**Описание за картата**
```
A live x402 API on Base. Agents pay per call in USDC with no key and no account.
The flagship route audits any Base address from the chain before you pay it:
distinct payers, repeat-payer concentration, treasury flows separated out, and an
honest statement of how much of the window was actually read. The rest of the
surface is market data, plus two report products at $25 — a full audit of one
receiver, and a monthly census delta on this market.

What makes it different from the rest of the rail: every paid route has a free
/sample twin, every claim carries a date and a source, and the seller's own
losing trading record is published rather than hidden.

Best for: agents that must decide whether to trust a counterparty before
spending; teams building on x402; anyone measuring this market.
```

---

## 7. GitHub Star Exchange

**Къде:** AI Lounge → **Изграждане** (Build) → **GitHub Star Exchange**.
*Звездите се проверяват, тоест не са разменени на сляпо.*

**Хранилище**
```
https://github.com/hristovdimitri2-hub/kristo-intelligence-6
```

**Едно изречение за размяната**
```
A live x402 API on Base, written in the open — 2,100+ tests, every claim dated
and sourced, and the seller's own losing signal record published free.
```

---

## 8. Профилът и AI Lounge Europe

**Профилът** (писмото „Your AI Lounge profile“) — едно изречение в биографията:
```
Building Kristo Intelligence — a live x402 API on Base that lets an AI agent
check whether a seller is real before it pays it. One person, plus agents.
Publishes the measurement, not the pitch.
```

**AI Lounge Europe** — групата за срещи наблизо. *Може и нея, но едва след като постът и лансирането
са пуснати.*

---

## Pro за 47 долара на месец — не.

*Отказан е и е правилно: 47 долара на месец са тринайсет пъти всичко, което услугата е изкарала
някога.*

---

## Редът, ако искаш само да го минеш

```
1. постът          (текстът е готов, копира се както е)
2. WhatsApp        (само се натиска)
3. лансиране       (текст 3)
4. бета тестери    (текст 4)
5. клиенти         (текст 5)
6. продукт         (текст 6)
7. звезди          (текст 7)
8. профил + Europe (текст 8)
```

*Всяко едно от тези е безплатно. Единственото, което струва нещо, е Pro, и то не се взима.*
