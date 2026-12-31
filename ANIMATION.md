# Motion decisions

Use motion to explain changes of state or focus. The following are starting points, adjustable per task.

| Event | Default | Reduced motion |
| --- | --- | --- |
| Button press | Scale to 0.98 over 100 ms, reverse on release | Immediate color change |
| Panel opens | Translate 8 px to rest and fade in over 200 ms, ease out | Show immediately |
| Panel closes | Reverse from the current position over 140 ms | Hide immediately |
| Landing page reveal | One 240 ms entrance with 40 ms stagger for up to three items | All content visible immediately |
| Frequent data refresh | Keep rows stable and preserve focus | Same |

Keep content accessible when scripts fail. Respect prefers-reduced-motion. Support fast repeated clicks, Escape and keyboard focus restoration. Avoid scroll hijacking, blocking transitions and repeated animation of routine tasks. Record task ID, trigger, target, timing, interruption, fallback and verification evidence below.
