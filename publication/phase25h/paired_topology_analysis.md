# Phase 25H paired topology analysis

## Registered paired effects

| Contrast | Seed 13 | Seed 29 | Seed 42 | Seed 71 | Seed 101 | Mean | Sample SD | Interpretation |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| GCN real - no edge | -0.107020 | -0.139683 | -0.156348 | -0.136577 | -0.112159 | -0.130358 | 0.020475 | Negative in 5/5; development conclusion persists. |
| GCN real - shuffled | 0.253866 | 0.177690 | 0.210141 | 0.184960 | 0.243105 | 0.213953 | 0.033959 | Positive in 5/5; genuine connectivity remains better. |
| GraphSAGE real - no edge | 0.019194 | 0.013053 | 0.000123 | 0.028854 | 0.009116 | 0.014068 | 0.010781 | Positive in 5/5; development direction reverses. |
| GraphSAGE real - feature MLP | -0.016899 | -0.000051 | -0.013485 | -0.003362 | -0.010455 | -0.008850 | 0.007007 | Negative in 5/5; feature MLP remains slightly stronger. |

The GCN findings become more differentiated rather than contradictory: real topology is far better than the degree-and-time-controlled shuffled topology, yet neighbor aggregation remains worse than the literal no-edge architecture. GraphSAGE behaves differently in the assessment period: its real-edge gain is small but unanimous across the five registered seeds. Because both the architecture and temporal period matter, the supported research framing is variation in predictive message-passing value, not a universal benefit or penalty.
