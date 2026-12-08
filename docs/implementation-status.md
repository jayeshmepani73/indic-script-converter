# Implementation and scope status

**Snapshot:** 8 December 2026, monorepo `1ff9a54`, PHP submodule `a89d143`. This is the current status index for the [implementation plan](implementation-plan.md) and [scientific roadmap](future-roadmap.md). The detailed plan records API contracts, fixture names, limitations and historical evidence; where its older progress notes conflict with this index, this index describes the current scope and status.

## Reading the status

Scope and implementation are independent. **IN** means included in this version; **OUT** means excluded unless explicitly re-scoped. **DONE** means the stated, bounded deliverable exists and has tests; **PARTIAL** means some named capabilities exist and others do not or have not been verified; **NOT IMPLEMENTED** means no dedicated implementation was identified; **UNKNOWN** means the evidence is insufficient to classify it. An OUT item can have existing code: the badge describes the feature's current scope, not whether the repository contains related functionality.

Percentages apply only to the explicitly named checklist in that row. A partial component is not counted as complete. They are not estimates of effort, accuracy, coverage, or overall roadmap completion. Where a defensible denominator has not been established, the percentage is **not measured**, rather than guessed. An individual API can be 100% for caller-supplied inputs while the larger end-to-end feature is partial. No overall completion percentage has been established.

## In scope — implemented bounded deliverables

These entries identify implemented APIs and their stated input contracts; the detailed historical inventory in the [plan](implementation-plan.md#complete-for-the-narrowly-named-api-checklists) contains individual API names, edge cases and fixture references. Four-port test coverage applies to the listed implementations, not every possible input.

| Deliverable and checklist | Status | Boundary and evidence |
| --- | --- | --- |
| Five unit APIs: scalar, grapheme, akṣara, syllable, mātrā | **IN · DONE · 5/5 (100%)** | Unicode and profile-based inspection; syllable and mātrā results are rule-based, not independently validated pronunciation. `shared/tests/fixtures/units/indic-inspection.json` and `indic-prosody-readability.json`. |
| IPA inspection, sonority, rule-based Brahmic G2P | **IN · DONE · 3/3 (100%)** | `inspect_ipa`, `inspect_sonority`, `brahmic_to_ipa`; no claim of pronunciation accuracy for all varieties. `phonology-and-catalog.json`. |
| Profile catalog, script traps, scheme collision resolution | **IN · DONE · 3/3 (100%)** | Catalog reports uncertainty for unsupported varieties; catalog presence is not a complete pronunciation rule set. `phonology-and-catalog.json`. |
| Structural sandhi hypotheses and morphology cues | **IN · DONE · 2/2 (100%)** | `split_sanskrit_sandhi`, `inspect_morphology_markers`; candidate generation is not lexicon-verified parsing. `phonology-and-catalog.json`. |
| Scalar span partition validation, projection, composition | **IN · DONE · 3/3 (100%)** | `validate_scalar_span_partition`, `project_scalar_span`, `compose_scalar_spans`; projections can be uncertain. |
| Normalization layers and atomic groups | **IN · DONE · 2/2 (100%)** | `inspect_normalization_layers`, `inspect_atomic_groups` preserve and identify stated layers/groups. |
| Script spans and caller-tagged code-switch rate | **IN · DONE · 2/2 (100%)** | `inspect_script_spans`, `code_switch_rate`; script is not language identification. |
| Protected span parsing and conversion | **IN · DONE · 2/2 (100%)** | `parse_protected_spans`, `convert_with_protected_spans`; caller supplies protection rules. |
| Accessibility metadata and conjunct inspection | **IN · DONE · 2/2 (100%)** | `inspect_accessibility_metadata`, `inspect_conjuncts`; no bidi reordering claim. |
| Latin readability formulas | **IN · DONE · 6/6 (100%)** | Flesch–Kincaid grade, Flesch reading ease, Gunning fog, Coleman–Liau, automated readability index, SMOG; caller supplies counts. `latin-readability.json`. |
| Selected lexical APIs | **IN · DONE · 15/15 (100%)** | TTR, MATTR, hapax/dislegomena, Yule, Simpson, Herdan, Maas, Honoré, HD-D, MTLD, voc-D, Zipf, Heaps, sophistication and diction; caller provides tokens, reference data or annotations as required. Lexical density is separately implemented. |
| Hindi HRS entry points | **IN · DONE · 2/2 (100%)** | `hindi_hrs`, `hindi_hrs_from_counts`; Hindi-only and calibrated on the cited limited sample. `hindi-hrs.json`. |
| Sequence metric variants requested in this work | **IN · DONE · 5/5 (100%)** | ROUGE-L best, pooled recall, jackknife; BLEU/Self-BLEU and chrF smoothing options. Tokenization and reference provenance remain caller responsibilities. `pure-code-closures.json`. |
| Other requested metric additions | **IN · DONE · 4/4 (100%)** | Probability-vector Jensen–Shannon; Louvain resolution; seeded null comparisons; boundary arrangement and matrix evaluation. Null-model and optimization assumptions matter. `pure-code-closures.json`. |
| Reliability and inference arithmetic | **IN · DONE · 8/8 (100%)** for the named estimators | Cohen κ, weighted κ, Fleiss κ, Krippendorff α, Spearman ρ, Kendall τ-b, ICC and Bland–Altman. Human-annotation evidence is separate and OUT. See `shared/tests/fixtures/metrics/`. |
| Four-state evidence builder and adapter | **IN · DONE · 2/2 (100%)** | `build_analysis_evidence`, `to_analysis_evidence` exist; this does not establish that every metric emits every applicable field automatically. |
| Fixture drift and parity report generators | **IN · DONE · 2/2 (100%)** | `tools/verify_shared_fixtures.py`, `tools/generate_parity_accuracy_report.py`; agreement is not independent linguistic accuracy. See [parity report](parity-and-accuracy-report.md). |

Other implemented count-based statistics, graph metrics, ranking, validation and inference APIs are individually listed in the [detailed API inventory](implementation-plan.md#complete-for-the-narrowly-named-api-checklists). Their checklist percentages apply only to their described inputs and policies.

## In scope — partial or not yet established

| Deliverable | Status | Implemented | Remaining / how to close |
| --- | --- | --- | --- |
| Auditable evidence on each readability and lexical result | **IN · PARTIAL · not measured** | Evidence constructors and adapters exist; some metrics return raw counts, units and other metadata. | Inventory each applicable API in each port against actual counts, numerator/denominator or constituent terms, units, normalization, profile, coverage, formula version and undefined cases. Implement and test missing applicable fields. No per-API denominator or reliable overall percentage has yet been established. |
| Fine-grained reversible conversion alignment | **IN · PARTIAL · not measured** | Legacy result constructors emit monotonic scalar partitions; protected conversion, validation, projection and composition APIs exist. Exact-source metadata separately supports recovery. | Current partitions may be whitespace-delimited or whole-text fallback. Verify and implement finer source-to-output alignment and reversible mapping where the roadmap requires it, including normalization, insertions, deletions and metadata; do not treat coarse spans as proof of character-level correspondence. |
| Hosted integration and PHP extension coverage | **IN · PARTIAL · 2/4 (50%)** for this operational checklist | Local four-port quality suites passed; `php -n` tests passed and the CI step was added. | (3) Push PHP and monorepo commits, in that order; (4) confirm hosted CI, including the new PHP step. `php -n` cannot disable compiled-in extensions; it does not prove every extension combination. GitHub returned HTTP 403 for the PHP push. |
| Complete roadmap-to-code audit | **IN · NOT YET ESTABLISHED · not measured** | This index and the detailed plan identify many bounded APIs and known gaps. | Review every applicable roadmap requirement against code, per-port tests and contracts; resolve stale or conflicting historical claims. A complete audit is needed before an overall completion claim. |

## Out of scope — code exists, but the wider deliverable is incomplete

The code listed here remains available to callers. The excluded component is the data-dependent or empirical extension, not the already implemented API.

| Wider deliverable | Status | Existing implementation | Excluded work / condition for re-scoping |
| --- | --- | --- | --- |
| Weighted phonological distance and sourced candidates | **OUT · PARTIAL · 2/3 (66.7%)** for the historical three-item checklist | Explicit-cost pairwise DP/traceback; minimum across caller-supplied candidates/templates. | Source and license costs and templates, generate candidates and validate empirically. The 2/3 figure counts components, not effort. |
| Sanskrit sandhi with lexicon and validation | **OUT · PARTIAL · 1/2 (50%)** for generator plus sourced lexical layer | Rule-based candidate generator and morphology cues. | Suitable stem/word lexicons, rights review and independent gold evaluation. |
| Regional pronunciation and schwa rules | **OUT · PARTIAL · not measured** | Rule pipelines for six named profiles; catalog has 13 curated entries and 17 uncertain placeholders. These are different sets and must not be combined into a completion percentage. | Source-backed rules for uncurated varieties, pronunciation and exception resources, and validation. |
| Reference normalization and target calibration | **OUT · PARTIAL · 5/6 (83.3%)** for the plan's six-item checklist | Five supplied-input normalization/aggregation functions exist. | Matched, sourced reference statistics and empirical calibration; 5/6 is not the proportion of all calibration work. |
| Reliability on human annotations | **OUT · PARTIAL · 8/9 (88.9%)** for eight estimators plus verification | Eight mathematical estimators run on caller data. | Independently annotated, multi-rater datasets and verification. |
| Lexical sophistication and diction using real reference data | **OUT · PARTIAL · not measured** | Both APIs accept caller-supplied frequency, AoA and lexical annotations. | Suitable frequency/AoA norms and etymology, register, era and concreteness resources; rights and domain validation. |
| Corpus-based language models, density and retrieval evaluation | **OUT · PARTIAL · not measured** | Surprisal, transition entropy, smoothing, lexical density, ranking, co-occurrence and corpus-statistics functions accept caller-supplied inputs. | Real-corpus probability models, POS/content-word evidence, language-specific calibration, long-range entropy evaluation and graded held-out retrieval collections. |
| Conversion and linguistic accuracy on independent data | **OUT · PARTIAL · not measured** | Conversion loss, offset divergence, fixture parity and accuracy metric APIs exist. | Independent held-out annotated ground truth and measured linguistic accuracy; cross-port agreement does not substitute for it. |

## Out of scope — not implemented as dedicated subsystems

| Deliverable | Status | Missing inputs or boundary |
| --- | --- | --- |
| Acoustic measures | **OUT · NOT IMPLEMENTED · 0/1 (0%)** | Audio/alignment and, for calibrated intensity, recording calibration; speaking rate, pauses, F0 and breath-group measurement require signal-processing implementation and suitable observations. |
| Bundled reference corpora, frequency norms and empirical baselines | **OUT · NOT IMPLEMENTED · 0/1 (0%)** | Matched, provenance-tracked and rights-cleared resources, processing and validation. Caller-supplied reference functions exist. |
| Independent gold corpora and split hygiene | **OUT · NOT IMPLEMENTED · 0/1 (0%)** | Independent annotations, work/author-level held-out partitions and leakage audits. Metric and resampling functions already exist. |
| Automatic non-poetry language/dialect identification and corpus-derived diction tagging | **OUT · NOT IMPLEMENTED · 0/1 (0%)** | Dedicated reliable identification/classification subsystem and evaluation; script spans and caller-provided labels are implemented. |
| Automatic corpus-standardized feature-vector construction | **OUT · NOT IMPLEMENTED · 0/1 (0%)** | Defined feature selection and matched reference statistics; cosine and Burrows' Delta accept caller-supplied vectors. |
| Poetry and literary-form analysis; neural models; full dependency parsing; new pan-Indic and Perso-Arabic transliteration profiles; UAX #9 bidi reordering; Bangla and Gujarati readability calibration | **OUT · NOT IMPLEMENTED AS DEDICATED DELIVERABLES · not measured** | General Unicode handling, linguistic units or existing Hindi scores do not imply these wider subsystems exist. See [scope](implementation-plan.md#out-of-scope-for-this-extension). |

The 0/1 rows mean a dedicated end-to-end subsystem was not identified; they do not assert that no reusable code or alternative rule-based approach could exist. Data need not be proprietary: suitable open data may be available, but availability, license, representativeness and evaluation have not been established here.

## Re-scoping and verification

A data-dependent component can be reconsidered when a free, permissively licensed source (MIT or a domain-appropriate equivalent) is suitable, rights and redistribution are clear, and processing, storage and evaluation fit modest hardware and time budgets. Record provenance and version, inspect data quality, evaluate independently where appropriate, and explicitly change scope before adopting it. This does not automatically change the separate exclusions for neural models, poetry or additional scripts.

At the snapshot, local Python, JavaScript, Dart and PHP quality suites passed; `php -n tests/run.php`, shared fixture verification and parity report checks passed. The PHP and monorepo commits are local and the hosted CI run for them is pending. The previous hosted checkpoint is `48b3b72` / PHP `caf3f72` ([run 48025702068](https://github.com/jayeshmepani/indic-script-converter/actions/runs/48025702068)). See the [generated report](parity-and-accuracy-report.md) for the exact parity denominators and the explicit absence of independent ground truth.
