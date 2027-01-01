Maryan,

You asked us to name the six settled calls that never delivered, one at a time, with a tx hash where one
exists, so you can put usable or not usable beside each. That was the right request, and it changed the
number rather than only the presentation.

THE COUNT IS NINE, AND THE SPLIT MATTERS MORE THAN THE COUNT.

/api/v1/settlements/export, read at 2027-01-01T08:29:05Z:

  228 rows, 228 settled, 219 delivered, 9 not delivered
  rows_sha256     4c443a4d1a6eeb5af287521c0276b9667d005e5af69b1de577e902143d1b1e6f
  document_sha256 622dfd9e6800762896ad207b5c545511666179d10d287f0701f240be0a0e7aa1

Here are all nine, with the class each is in, and the hash, so your column needs nothing from us:

  settled (UTC)        route                    amount   class     tx hash
  2026-09-16 17:29:40  /api/v1/signal           $0.003   sampler   0x08bc09390d0a9c5563338a6a5eefdd9d44677ea3237f387da34c686a450eeb0f
  2026-09-21 08:44:30  /api/v1/whaleflow        $0.003   canary    0x5d6c407a2518fb9e4271c9fa88147bbc08a9f8658525dd02b1444e2e43485e1c
  2026-10-21 17:51:44  /api/v1/signal           $0.003   external  0x2b8f8c5bf714e94b3cf34a20301b51dd732fcdcad08455ffd66f7e6efcf8531c
  2026-11-09 07:09:36  /api/v1/whaleflow        $0.003   own_key   0xece3b03b4b6ce37fdd7ca07b0a31f5c4db2b378a3d252558ed901beb6563278f
  2026-11-09 07:10:55  /api/v1/verify-seller    $0.100   own_key   0x4b2559b5ae5e581d821b7161a5748b6f7b0d22869a4245b92e0012a66b2f2210
  2026-11-10 07:17:41  /api/v1/verify-seller    $0.100   own_key   0xd2c9ffd9fd140d0059d83ef965c24b81b5b0058a7d62ebfe0bd3b94e77935239
  2026-11-10 14:59:52  /api/v1/seller-check    $0.100   own_key   0x021f8ebc7c1f3d7970373d691cba56908fd91e021b9ccd7ba3b1d93db4c02c62
  2026-11-11 06:03:39  /api/v1/verify-seller    $0.010   own_key   0xcf6fcdb8cac704a4e11c34992d663ae913a9cbcabebd9eacb9930fd7a187a5f9
  2026-11-27 18:10:50  /api/v1/verify-seller    $0.050   own_key   0xe3ffa8f9bbde77e11c3586abed035d71a361d8af3290c3bde15ec2e43d2aa7d7

  own_key   6   us, paying ourselves to exercise the rail and to trigger catalogue indexing.
  external  1   a real counterparty. This is the only one that is a delivery failure against a buyer.
  canary    1   a third party verifying us with a real payment; the payment is the probe.
  sampler   1   crawl infrastructure; a heartbeat, not a buyer.

So when I wrote on 28.12 that six settled calls never delivered "one of them a real customer", the second
half was right and the first half was not: six of the nine are our own key, and the buyer-visible failure is
ONE — 21.10, /api/v1/signal, $0.003, the external hash above. My number overstated the buyer-facing gap
rather than understated it, which is the direction a seller's error is least likely to run; you should still
hold the other direction against me, because I quoted a figure I had not itemised.

FOUR MORE THINGS, EACH CHECKABLE.

1. The failures are historical. The newest is 2026-11-27 18:10Z. Since 29.11: 63 settlements, 63 delivered,
   0 not.

2. None of the nine was ever claimed by the retry path — retry_claimed_at is null on all nine. They were
   written, never delivered and never retried. That is a defect on our side, it is now named in our open
   list, and your question is what surfaced it.

3. What you cannot check, stated rather than implied: the export carries no payer address by rule, so it
   carries no class either. You can re-derive the counts above from the document; you cannot re-derive which
   row is which. The class comes from the payer's on-chain behaviour, by the taxonomy in
   scripts/competitor_recon.py, applied by us. If a row-level class is what your method needs, say so and I
   will make the export self-describing.

4. Your window, read on our side. Base, 19-27 December, our guarded ledger:

     settlements  ours 9    yours 12
     USDC         ours 0.060  yours 0.075
     payers       ours 5    yours 7
     delivered    ours 9 of 9
     crawler-classed  ours 3    yours 5

   Our nine, with hashes for your column:

     2026-12-19 03:20:42  /api/v1/whaleflow                 $0.010  0x368ef5e482d8d56e3f6a14b14078fa578cc16810f584156eb40ce8faa783cc86
     2026-12-19 11:01:03  /api/bot-status                   $0.005  0xd1facbcab76cccdc8b496544bc1395888c18457ec80667f135a3153087d07b29
     2026-12-20 13:52:20  /api/bot-status                   $0.005  0x710ca70bacdc43740aa0864560daca75fc75228b3f3ed7cd2cf83d87cf8826f1
     2026-12-20 13:52:32  /api/stats                        $0.005  0xa926ec11c2cbe821c706440963339ddf244f09df04c195ca64ec143c7f8d2e50
     2026-12-23 00:04:42  /api/bot-status                   $0.005  0xc86353a1a8959e2779b6ac2d68ee18a6a64a711316b2a0f779ded7241d6be398
     2026-12-23 03:15:52  /api/v1/signal                    $0.010  0xb7f9dcc7746ff3afeb6d18befa17681f1d48112f5108617d39284c0d70738320
     2026-12-25 08:22:19  /api/sales                         $0.005  0x097373fc84f02ca08c4080e2de9b83a7ef8858ebb0e3d16532188345b9cc61b4
     2026-12-27 13:10:45  /api/v1/whale-alerts               $0.010  0x5ff9f4683a0c98b37d8075a6059aa72b5deb980c957721ec34aa38e04dee628c
     2026-12-27 23:20:40  /api/v1/arbitrage-opportunities    $0.005  0x04c581495fc177061d7fe54371b049f9d4105e44cc3dc5b71d9fcb74f2adbeae

   You see three more settlements than we do, and you classify five as catalogue crawlers where our own
   fingerprint calls only three of ours crawlers. Both cannot be right, and the likelier reading is that two
   of the six we call external in that window are catalogue traffic you can see and we cannot. That is a
   measurement neither of us can make alone, and I would rather your label correct ours than have our
   external number stand as demand.

ON YOUR SIDE, TWO THINGS I WANT TO SAY PLAINLY.

"Attributed calls from our side to your routes: 0" is the right way to state a limit: you cannot separate
Kristo-route calls without a marker plus a settled tx hash, and calling that zero by proof would be an
assertion you have not earned. Recorded as such, and it is not a disagreement.

And your exclusions are the same rule we hold ourselves to: five of your twelve are catalogue test crawlers
by our own published policy, so they are neither demand nor a finding about delivery. That asymmetry — you
can see catalogue traffic that our on-chain fingerprint cannot — is the first concrete thing this exchange has
produced beyond the audit itself.

TERMS. Unchanged and agreed: free sample first, paid only after proof, nothing charged if the report shows no
verified deficiency. Nothing to buy here until the statement shows a gap worth fixing.

AND THE JOINT NOTE. If the numbers in your letter are final, Matthew can read the note now — evidence first,
timeline second, which is what he asked for.

Dimitri
kristo-intelligence-api.onrender.com
