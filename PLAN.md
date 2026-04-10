# measure-anything: v2+ Roadmap

Features explicitly deferred from v1. Each item includes a rationale for deferral.

## Storage

- **Database storage:** Replace `.measure/` JSON files with SQLite or a proper database for multi-user, concurrent access, and better querying. *Deferred because JSON-on-filesystem is sufficient for single-user CLI usage and keeps the architecture simple.*

## Simulation Enhancements

- **Correlated variables in Monte Carlo:** Model tagged dependencies from decomposition as correlation matrices in simulation. Requires copula methods or Cholesky decomposition. *Deferred because independent-variable simulation is useful on its own, and correlation modeling adds significant complexity.*
- **Scenario branching:** Monte Carlo with discrete scenario switches (e.g., "if regulation passes, distribution shifts from X to Y"). *Deferred because it requires a scenario specification language that needs design iteration.*
- **Loss functions:** Move beyond simple threshold-based decisions to custom loss/utility functions. *Deferred because threshold-based framing covers the majority of real-world decisions.*
- **MCMC for non-conjugate Bayesian updates:** Replace grid approximation with proper MCMC sampling for complex posterior distributions. *Deferred because grid approximation works for 1-2 parameter problems, which covers v1 use cases.*

## User Experience

- **Calibration question bank expansion:** User-contributed question bank, difficulty scaling, domain-specific calibration sets. *Deferred because the shipped question bank is sufficient for initial calibration training.*
- **Web UI / visualization dashboard:** Interactive exploration of simulation results, calibration curves, and project status. *Deferred because CLI-first usage is the core use case.*
- **Export / reporting:** Generate PDF or slide reports summarizing a measurement project's full pipeline. *Deferred because the JSON output + agent interpretation covers the immediate need.*

## Integrations

- **Integration with external data sources:** Pull data from databases, APIs, spreadsheets to feed into priors or Bayesian updates automatically. *Deferred because manual data entry keeps the user engaged with their assumptions.*
- **Multi-user calibration:** Track calibration per-person in team settings. *Deferred because single-user is the v1 target.*

## Advanced Methods

- **Portfolio-level analysis:** Analyze multiple measurement projects simultaneously -- "given a fixed measurement budget, where should we allocate effort across these 5 decisions?" *Deferred because individual project analysis must work well first.*
- **Hubbard's advanced methods:** Lens models, signal detection theory, information theory metrics, Markov chain models. *Deferred because the core pipeline (calibration, decomposition, VoI, Monte Carlo, Bayesian update) covers the most valuable techniques.*
