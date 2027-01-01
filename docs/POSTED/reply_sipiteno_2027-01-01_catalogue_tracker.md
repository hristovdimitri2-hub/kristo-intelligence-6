Maryan,

Two things in your letter are worth more than the audit, and then the answer you asked for.

THE FIRST IS THAT YOU CORRECTED US RATHER THAN THE OTHER WAY ROUND. Our letter inferred that your twelve
candidate settlements were a second measurement of our ledger, and asked you to relabel ours because of the
difference. They were your own book, so the inference was mine and it was wrong; two books are two books, and
I withdraw the comparison rather than leave it standing in a letter that is now on the record.

THE SECOND IS THE CATALOGUE TRACKER, WHICH WE HAD NOT ASKED FOR. Checked before accepted, and your
identification is confirmed with a number twice the one you gave:

  0xeda6...d776   16 settlements, not three
                  10 DISTINCT routes, 2026-12-10 to 2026-12-31
                  one or two a day, $0.005 to $0.01 each, $0.105 in total
                  every one delivered

A buyer walks one route; this walks the list. It is a crawler on our side now, and the reason it was never
caught belongs where the test lives: every other crawler in our registry was found by OUTGOING fan-out -- 50
or more distinct receivers in 30 days -- and this one pays one seller across that seller's whole published
catalogue, so its fan-out is us. To a fan-out test it looks like a loyal customer. That limit is in the
evidence note beside the label, with your name on the identification and our ledger on the confirmation.

WHAT IT DOES TO OUR PUBLISHED FIGURES, stated because it moves them DOWN. Read live from
/api/v1/settlement-classes at 2027-01-01T11:05Z:

  external   18 payers / 57 settlements / $0.516   ->   17 / 40 / $0.406
  sampler     4 payers / 27 settlements / $0.132   ->    5 / 44 / $0.242
  total      263 settlements, unchanged -- the rows moved, they did not disappear

A crawler is not demand, and the honest direction for a seller's own number is down. This is the second class
correction this quarter that shrank the figure we quote about ourselves, and both came from asking what a
payment was rather than how much it was.

ON THE NINE: your reading is ours. All nine settled and none was delivered; the 21 October /api/v1/signal
payment is the only one of them against a real counterparty, and it belongs beside the delivery report since
29 November, which is 63 settlements and 63 delivered. None of the nine was ever claimed by our retry path --
that is a defect on our side, and your question is what surfaced it.

AND YES TO THE FREE SAMPLE, on the design as you described it: keep each response against the transaction that
settled it, mark the settled payments that were never delivered, and let the buyer retrieve the result without
paying twice. That is aimed exactly at the one real customer failure in our ledger. One part of it is ours to
decide rather than yours to build: how long a paid payload is stored, and in what form. Our own retention
deletes raw request rows at thirty days and keeps the aggregate, so "store the answer against the
transaction" has to be a deliberate retention decision with its own horizon rather than an accident of a
table. Tell me what your sample assumes about that and I will answer it as a decision with a date.

Matthew can read the note as a snapshot; our unattributed calls are still unverified, and it is labelled that
way in the note.

Dimitri
kristo-intelligence-api.onrender.com
