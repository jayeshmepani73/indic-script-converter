# Cross-Port Conversion Parity and Declared-Loss Report

Reproducible per-direction and per-port verification summary generated across Python, JavaScript, Dart, and PHP.

> **Methodological boundary:** Cross-port agreement measures implementation parity across the four runtimes on repository-owned MIT verification datasets. It does **not** establish independent linguistic ground-truth accuracy, which is explicitly reported as `unavailable` until an independently annotated, separately licensed held-out evaluation corpus is supplied.

## Summary by Conversion Direction

| Direction ID                    | Dataset                                                   | Options / Profile                                                           | Denominator | 4-Port Agreement | Oracle Parity (Py / JS / Dart / PHP)  | Lossless Without Metadata | External Ground-Truth Accuracy |
| ------------------------------- | --------------------------------------------------------- | --------------------------------------------------------------------------- | ----------: | ---------------: | ------------------------------------- | ------------------------- | ------------------------------ |
| `latn_iast_to_deva`             | `javascript/tests/oracle-data.json`                       | extendedIndic; punctuation=INDIC_DANDA; digits=CONVERT_TO_SCRIPT            |         497 | 497/497 (100.0%) | 497/497 / 497/497 / 497/497 / 497/497 | Yes                       | `unavailable`                  |
| `latn_iast_to_gujr`             | `javascript/tests/oracle-data.json`                       | extendedIndic; punctuation=INDIC_DANDA; digits=CONVERT_TO_SCRIPT            |         497 | 497/497 (100.0%) | 497/497 / 497/497 / 497/497 / 497/497 | Yes                       | `unavailable`                  |
| `latn_iast_to_plain_english`    | `javascript/tests/oracle-data.json`                       | extendedIndic plain English defaults                                        |         497 | 497/497 (100.0%) | 497/497 / 497/497 / 497/497 / 497/497 | No                        | `unavailable`                  |
| `deva_to_latn_iast`             | `javascript/tests/oracle-data.json`                       | canonical IAST; NFD input -> NFC output                                     |         497 | 497/497 (100.0%) | 497/497 / 497/497 / 497/497 / 497/497 | No                        | `unavailable`                  |
| `gujr_to_latn_iast`             | `javascript/tests/oracle-data.json`                       | canonical IAST; NFD input -> NFC output                                     |         497 | 497/497 (100.0%) | 497/497 / 497/497 / 497/497 / 497/497 | No                        | `unavailable`                  |
| `latn_iast_to_deva_vedic`       | `javascript/tests/oracle-data.json (vedicRoundTripCases)` | extendedIndic; Vedic accent marks preserved; INDIC_DANDA; CONVERT_TO_SCRIPT |          22 |   22/22 (100.0%) | 22/22 / 22/22 / 22/22 / 22/22         | Yes                       | `unavailable`                  |
| `deva_to_gujr`                  | `php/tests/direct-oracle.json`                            | canonical direct Devanagari -> Gujarati                                     |         497 | 497/497 (100.0%) | 497/497 / 497/497 / 497/497 / 497/497 | No                        | `unavailable`                  |
| `gujr_to_deva`                  | `php/tests/direct-oracle.json`                            | canonical direct Gujarati -> Devanagari                                     |         497 | 497/497 (100.0%) | 497/497 / 497/497 / 497/497 / 497/497 | Yes                       | `unavailable`                  |
| `deva_to_plain_english_natural` | `javascript/tests/oracle-data.json (devaSource)`          | BrahmicLanguage.AUTO, readableStyle=NATURAL, vowelLength=SMART              |         497 | 497/497 (100.0%) | N/A (parity-only)                     | No                        | `unavailable`                  |
| `gujr_to_plain_english_natural` | `javascript/tests/oracle-data.json (gujrSource)`          | BrahmicLanguage.AUTO, readableStyle=NATURAL, vowelLength=SMART              |         497 | 497/497 (100.0%) | N/A (parity-only)                     | No                        | `unavailable`                  |

## Declared Conversion Loss, Differing Conventions, and Pragmatic Fallbacks

### `latn_iast_to_deva`

- **Dataset provenance & license:** `javascript/tests/oracle-data.json` (`sha256:37e0f1df58f72a8b...`), MIT (repository-owned verification oracle).
- **Disagreements across 4 ports:** 0/497.
- **Collapsed distinctions without metadata:** None on standard canonical sample; see pragmatic fallback notes for rare repertoire overlaps.
- **Pragmatic fallback / convention:** Non-script Latin punctuation/digits governed by explicit policies.
- **Pragmatic fallback / convention:** Case and Latin diacritic aliases are not visibly preserved without LIT1 metadata.
- **Independent held-out ground-truth accuracy:** `unavailable` — No independently annotated external held-out ground-truth corpus is bundled in this repository.

### `latn_iast_to_gujr`

- **Dataset provenance & license:** `javascript/tests/oracle-data.json` (`sha256:37e0f1df58f72a8b...`), MIT (repository-owned verification oracle).
- **Disagreements across 4 ports:** 0/497.
- **Collapsed distinctions without metadata:** None on standard canonical sample; see pragmatic fallback notes for rare repertoire overlaps.
- **Pragmatic fallback / convention:** Devanagari-only extensions map to closest Gujarati base/nukta forms where distinct glyphs do not exist.
- **Pragmatic fallback / convention:** Case and alias choices require LIT1 source metadata for exact recovery.
- **Independent held-out ground-truth accuracy:** `unavailable` — No independently annotated external held-out ground-truth corpus is bundled in this repository.

### `latn_iast_to_plain_english`

- **Dataset provenance & license:** `javascript/tests/oracle-data.json` (`sha256:37e0f1df58f72a8b...`), MIT (repository-owned verification oracle).
- **Disagreements across 4 ports:** 0/497.
- **Collapsed distinctions without metadata:** vowel-length-neutralization, diacritic-place-collapse, schwa-deletion.
- **Pragmatic fallback / convention:** Intentionally lossy readable English: merges retroflex/dental and palatal/retroflex sibilant contrasts.
- **Independent held-out ground-truth accuracy:** `unavailable` — No independently annotated external held-out ground-truth corpus is bundled in this repository.

### `deva_to_latn_iast`

- **Dataset provenance & license:** `javascript/tests/oracle-data.json` (`sha256:37e0f1df58f72a8b...`), MIT (repository-owned verification oracle).
- **Disagreements across 4 ports:** 0/497.
- **Collapsed distinctions without metadata:** vocalic-liquid-retroflex-overlap-unless-iso15919, shared-iast-token-overlap.
- **Pragmatic fallback / convention:** Repertoire-level overlaps (e.g., ऀ/ँ, ꣽ/ॐ, ॓/॒, ॔/॑, ॎ/े, ऋ/ड़्) share canonical IAST tokens unless LIT1 metadata is embedded.
- **Independent held-out ground-truth accuracy:** `unavailable` — No independently annotated external held-out ground-truth corpus is bundled in this repository.

### `gujr_to_latn_iast`

- **Dataset provenance & license:** `javascript/tests/oracle-data.json` (`sha256:37e0f1df58f72a8b...`), MIT (repository-owned verification oracle).
- **Disagreements across 4 ports:** 0/497.
- **Collapsed distinctions without metadata:** shared-iast-token-overlap.
- **Pragmatic fallback / convention:** Gujarati Candra ઍ/ઑ align with ê/ô; Khoja U+0AFA..0AFF signs follow L2/15-103 conventions.
- **Independent held-out ground-truth accuracy:** `unavailable` — No independently annotated external held-out ground-truth corpus is bundled in this repository.

### `latn_iast_to_deva_vedic`

- **Dataset provenance & license:** `javascript/tests/oracle-data.json (vedicRoundTripCases)` (`sha256:37e0f1df58f72a8b...`), MIT (repository-owned verification oracle).
- **Disagreements across 4 ports:** 0/22.
- **Collapsed distinctions without metadata:** None on standard canonical sample; see pragmatic fallback notes for rare repertoire overlaps.
- **Pragmatic fallback / convention:** Vedic svara marks reattach from Latin vowel to Brahmic akṣara cluster.
- **Independent held-out ground-truth accuracy:** `unavailable` — No independently annotated external held-out ground-truth corpus is bundled in this repository.

### `deva_to_gujr`

- **Dataset provenance & license:** `php/tests/direct-oracle.json` (`sha256:d99b2fa3cc6efe73...`), MIT (repository-owned verification oracle).
- **Disagreements across 4 ports:** 0/497.
- **Collapsed distinctions without metadata:** awadhi-short-a-fallback, glottal-stop-to-avagraha-fallback, marwari-dda-fallback.
- **Pragmatic fallback / convention:** Devanagari-specific code points without 1:1 Gujarati counterparts (e.g., ॽ -> ઽ, ॸ -> ડ, ॎ sequences, ऄ -> અ, ꣾ -> ઐ) use declared pragmatic fallbacks unless ISC:D metadata is embedded.
- **Independent held-out ground-truth accuracy:** `unavailable` — No independently annotated external held-out ground-truth corpus is bundled in this repository.

### `gujr_to_deva`

- **Dataset provenance & license:** `php/tests/direct-oracle.json` (`sha256:d99b2fa3cc6efe73...`), MIT (repository-owned verification oracle).
- **Disagreements across 4 ports:** 0/497.
- **Collapsed distinctions without metadata:** None on standard canonical sample; see pragmatic fallback notes for rare repertoire overlaps.
- **Pragmatic fallback / convention:** Gujarati Candra ઍ/ઑ map to Devanagari ऍ/ऑ; Khoja signs without Devanagari equivalents are preserved or mapped via sukun -> virama unless ISC:G metadata is embedded.
- **Independent held-out ground-truth accuracy:** `unavailable` — No independently annotated external held-out ground-truth corpus is bundled in this repository.

### `deva_to_plain_english_natural`

- **Dataset provenance & license:** `javascript/tests/oracle-data.json (devaSource)` (`sha256:37e0f1df58f72a8b...`), MIT (repository-owned verification oracle).
- **Disagreements across 4 ports:** 0/497.
- **Collapsed distinctions without metadata:** vowel-length-neutralization, diacritic-place-collapse, schwa-deletion, shared-iast-token-overlap.
- **Pragmatic fallback / convention:** Intentionally lossy readable transcription with modern Hindi schwa deletion and smart vowel length folding.
- **Independent held-out ground-truth accuracy:** `unavailable` — No independently annotated external held-out ground-truth corpus is bundled in this repository.

### `gujr_to_plain_english_natural`

- **Dataset provenance & license:** `javascript/tests/oracle-data.json (gujrSource)` (`sha256:37e0f1df58f72a8b...`), MIT (repository-owned verification oracle).
- **Disagreements across 4 ports:** 0/497.
- **Collapsed distinctions without metadata:** vowel-length-neutralization, diacritic-place-collapse, schwa-deletion, shared-iast-token-overlap.
- **Pragmatic fallback / convention:** Intentionally lossy readable transcription with Gujarati schwa deletion and smart vowel length folding.
- **Independent held-out ground-truth accuracy:** `unavailable` — No independently annotated external held-out ground-truth corpus is bundled in this repository.
