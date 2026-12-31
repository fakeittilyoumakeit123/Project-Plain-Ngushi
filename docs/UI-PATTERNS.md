# Interaction patterns for web projects

Choose by user need. Every row is conditional. Skip a pattern if the platform handles it well or if it would add friction. Keep the original screenshot numbers for handoffs. For a small change, search only matching rows.

| ID | Pattern | When and how | Acceptance check |
| --- | --- | --- | --- |
| UI-01 | Skeleton loaders | Reserve final geometry for a slow first load. Hide decorative placeholders from assistive technology and announce loading once. | Throttle the request, then fail it. Show a retry action, no endless shimmer or layout jump. |
| UI-02 | Optimistic updates | Use for reversible changes such as a favorite. Track pending state and reconcile against the latest intent. Never imply an order, reservation or payment succeeded before confirmation. | Reject the request and reorder two responses. Restore the correct value, explain the failure and preserve later edits. |
| UI-03 | Command menu | Offer frequent actions in complex apps through a searchable palette. Keep a visible entry point and enforce permissions on the server. | Open by button and shortcut, navigate by keyboard, dismiss with Escape and restore focus. |
| UI-04 | Shortcut hints | Show platform-appropriate hints beside frequent actions. Avoid browser shortcuts, text entry and scanner input. | Type into search and scan a barcode. Neither should trigger unrelated commands. |
| UI-05 | Undo toasts | Offer undo only for genuinely reversible operations. Provide a persistent alternative for important recovery actions. | Use keyboard undo, expire the message, then simulate a failed restore. Show the true final state. |
| UI-06 | Stale-while-revalidate | Use for permitted, cacheable reads. Bound staleness and separate accounts. Recheck stock, price and permissions server-side before committing. | Change accounts, lose connectivity and refresh. No cross-account data or stale confirmation appears. |
| UI-07 | Pre-rendering | Consider speculative loading for a likely, safe public destination after measuring benefit. Delay side effects until activation. | An abandoned preview must never submit a form, consume a token or generate a purchase event. |
| UI-08 | BlurHash placeholders | For image-heavy catalogs with available hashes, reserve aspect ratio and show a preview. Prefer a plain color when sufficient. | Test missing hashes, failed images, alt text and slow loading. Content stays readable. |
| UI-09 | View transitions | Preserve spatial context between list and detail. Use progressive enhancement. | Test unsupported browsers, rapid back navigation, focus, scroll restoration and reduced motion. |
| UI-10 | Swipe-to-dismiss sheets | Add a gesture only as an alternative to a visible close control. Respect nested scrolling and protect unsaved edits. | Dismiss by keyboard, touch and button. Cancel mid-drag without losing input. |
| UI-11 | Interruptible animations | Reverse from the current position. Keep logical state independent of animation completion. | Toggle five times quickly. Last intent wins with no stranded overlay, focus trap or duplicate action. |
| UI-12 | Predictive back | Leave Android predictive back to supported platform navigation. For ordinary websites preserve browser history and avoid edge-swipe interception. | Open detail from a filtered list. Back restores filters and position. Test gesture cancellation where supported. |
| UI-13 | Hit slop | Enlarge the actual interactive area with padding. Aim for 44 CSS px touch targets where practical and prevent overlap. | Tap edges of adjacent controls at phone width. Only the intended control activates. |
| UI-14 | Safe area insets | Protect fixed headers and bottom actions from cutouts using safe-area CSS environment values plus baseline spacing. | Check both orientations and an open software keyboard. The submit action stays reachable. |
| UI-15 | One-time code autofill | Use autocomplete="one-time-code" on a labeled field. Preserve leading zeros, paste and manual entry. Keep codes out of logs and analytics. | Verify invalid, expired and reused codes are rejected on the server. Test paste without autofill. |
| UI-16 | Tabular numbers | Use font-variant-numeric: tabular-nums for changing counts, weights and amounts. Align columns and preserve locale formatting. | Compare equal-length values such as 11.11 and 88.88. Adjacent labels stay still. |
| UI-17 | Balanced headlines | Try text-wrap: balance for short headings. Let body text wrap naturally. | Test long translations and zoom without clipping or forced line breaks. |
| UI-18 | Continuous corners | Match the design system. Use ordinary border radius as fallback for enhanced corner shapes. | Inspect nested surfaces, focus rings and image clipping with enhancements disabled. |
| UI-19 | Idempotency keys | For retryable writes reuse one key per logical action. Scope by authenticated actor and operation. Atomically deduplicate on the server, bind the payload, define expiry and reject conflicting reuse. | Send concurrent duplicates and retry after a lost response. Require one business effect. Recheck authorization and reject altered payloads under the same key. |
| UI-20 | Amazon safe triangle | For pointer-driven nested menus, preserve a submenu while the pointer travels diagonally toward it. Avoid delays for keyboard and touch. | Move diagonally, change direction, then use arrows and Escape. No accidental switch or stuck menu. |

## Example handoff for a trader order request

Use UI-19 for retrying a submission. Show a pending state until the server confirms receipt. A retry returns the same submission ID. Display “Submitted, awaiting trader confirmation” and leave stock unreserved. Skip optimistic confirmation under UI-02. QA simulates a timeout after the server saves the request and verifies a single order record.

## Reading
- [Android predictive back](https://developer.android.com/design/ui/mobile/guides/patterns/predictive-back)
- [MDN on prerendering](https://developer.mozilla.org/en-US/docs/Glossary/Prerender)
- [Idempotent requests example](https://docs.stripe.com/api/idempotent_requests)
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
