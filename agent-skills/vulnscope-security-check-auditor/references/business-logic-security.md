# Business logic security

Write each workflow as states, allowed transitions, actors and invariants ("balance never negative", "one coupon per order", "refund never exceeds payment"). Then try to break each invariant on paper.

- Price, total, discount, currency, plan or credit taken from the client.
- Quantities negative, zero, fractional or overflowing; money in floating point.
- Steps skipped, repeated or reordered; status set directly by request.
- Payments: provider webhook signature verified; amount, currency and order matched; success redirect not trusted as proof.
- Idempotency keys and unique constraints for charges, grants, transfers and webhook redelivery.
- Races: two parallel requests between read and write (spend, redeem, book, stock). Look for transactions, locks, atomic conditional updates.
- Subscriptions: downgrade, cancel, refund and trial reuse leave access in place.
- Coupons and referrals: self-referral, reuse, stacking.
- Approvals: self-approval, content changed after approval.
- Client-computed values accepted by the server.

State the invariant, the request sequence that breaks it and the business loss. If intended behaviour is unclear, ask or mark it as a question, not a vulnerability.

CWE: 840, 841, 362, 367, 20, 472, 799.
