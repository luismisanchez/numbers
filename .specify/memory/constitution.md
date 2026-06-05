<!--
Sync Impact Report
Version change: 1.0.0 → 1.1.0
Modified principles:
- III. The Realistic Zone → III. The Realistic Zone & Overfitting Prevention (expanded with bias-variance tradeoff, train/test awareness, parameter justification)
- V. Data-Driven Validation → V. Formal Validation & Metrics (upgraded: MAE, distribution distance, train/test splits, baseline comparison)
Added sections:
- VI. Data Integrity (new principle: provenance, data types, missing values, reproducibility)
Removed sections: None
Templates requiring updates:
- .specify/templates/plan-template.md (⚠ pending)
- .specify/templates/spec-template.md (⚠ pending)
- .specify/templates/tasks-template.md (⚠ pending)
Follow-up TODOs: None
-->

# Generador Estadístico EuroDreams Constitution

## Core Principles

### I. Statistical Foundations
All generation logic MUST be grounded in established statistical laws,
specifically the Law of Large Numbers, the Central Limit Theorem, and
Regression to the Mean. The project is an exercise in analysis, not a
gambling predictor.

### II. Historical Calibration
Generation rules MUST be weighted based on empirical frequency in historical
draws. Frequent events (e.g., those appearing in >90% of draws) carry a x3
weight, while infrequent ones (<75%) carry a x1 weight.

### III. The Realistic Zone & Overfitting Prevention
The algorithm MUST target the "realistic zone" (25-35/42 points) where ~60%
of historical draws reside. Overfitting (maximizing score at the expense of
generalization) is explicitly prohibited. The bias-variance tradeoff MUST be
considered: prefer simpler rules that generalize over complex ones that
chase historical noise. Any addition of parameters or rules MUST be justified
with evidence of improved generalization, not just improved historical fit.

### IV. Responsible Disclosure
Every user-facing interaction MUST include a disclaimer stating that the tool
is for educational/fun purposes and does not increase winning odds. Promoting
responsible gaming is non-negotiable.

### V. Formal Validation & Metrics
All modifications to the "Frankenstein" engine MUST be validated against
historical data using proper ML validation practices:
- Use a **train/test split** (e.g., 80/20 temporal) to evaluate generalization
  on unseen data.
- Report **MAE** (mean absolute error) between generated and historical score
  distributions.
- Measure **distribution distance** (Kolmogorov-Smirnov or histogram overlap)
  against the test set.
- Compare the modified engine's score distribution **against the baseline**
  (current version) before merging — improvements must hold on test data.
- Performance against the historical distribution is the primary success
  metric; cherry-picked examples are not sufficient.

### VI. Data Integrity
Data is the foundation of every conclusion in this project. Therefore:
- All datasets MUST have documented provenance (source URL, retrieval date,
  parsing method).
- Missing or anomalous values MUST be explicitly handled, never silently
  dropped.
- Data transformations (grouping, filtering, aggregation) MUST be reproducible
  — prefer scripted pipelines over manual spreadsheet operations.
- Data types MUST be validated at load time (e.g., numeric columns are truly
  numeric, dates parse correctly).

## Development Workflow

### Technical Integrity
- Use TypeScript for type safety in numerical calculations.
- Maintain `analyze_history.js` as the source of truth for rule calibration.
- Next.js is the chosen framework for the interactive dashboard.
- Python (Pandas, NumPy, SciPy) is the recommended stack for data analysis
  and validation scripts, complementing the JS engine.

### Quality Gates
- Algorithm changes require a "Validation Report" including train/test
  metrics, distribution comparison, and overfitting analysis.
- UI changes must maintain accessibility and the primary disclaimer's
  visibility.
- Data pipeline changes must include a schema validation step and provenance
  log.
- All scripts used for analysis or validation MUST be committed to the
  repository.

## Governance
This constitution supersedes all other documentation. Amendments require a
version bump and a Sync Impact Report.

### Versioning Policy
- **MAJOR**: Removal or redefinition of core principles (e.g., shifting from
  statistical to predictive).
- **MINOR**: Addition of new principles or materially expanded guidance
  (e.g., new validation methodology).
- **PATCH**: Wording clarifications or typo fixes.

**Version**: 1.1.0 | **Ratified**: 2026-05-15 | **Last Amended**: 2026-06-05
