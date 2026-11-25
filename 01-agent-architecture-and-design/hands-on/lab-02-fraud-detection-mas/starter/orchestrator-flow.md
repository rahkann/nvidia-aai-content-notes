                    Incoming transaction
                             │
                             ▼
                  1. Feature Extractor
                   Enrich with customer
                   profile + past lessons ◄─────────────┐
                             │                          │
                      PARALLEL FAN-OUT                  │
                  ┌──────────┴───────────┐              │
                  ▼                      ▼              │
         2a. Pattern Divergence   2b. Graph Detective   │
          • Unusual amount         • Two-hop traversal  │
          • Country mismatch       • Shared devices     │
          • Transaction bursts     • Fraud-ring links   │
                  │                      │              │
                  └──────────┬───────────┘              │
                          FAN-IN                        │
                             ▼                          │
                   3. Risk Synthesizer                  │
                    • Weighted risk score               │
                    • Deep-model narrative              │
                             │                          │
                             ▼                          │
                 4. Explanation Generator               │
                    Fast model: Bolt E4B                │
                    Analyst-friendly rationale          │
                             │                          │
                             ▼                          │
                  5. Decision Recommender               │
                   Deterministic policy rules           │
                             │                          │
                 ┌───────────┴────────────┐             │
                 ▼                        ▼             │
          No review needed        Review required       │
                 │                        │             │
                 │                        ▼             │
                 │             6. Feedback Integration  │
                 │                Persist feedback ─────┘
                 │                 to SQLite memory
                 ▼                        │
                 └───────────┬────────────┘
                             ▼
                  Investigation result