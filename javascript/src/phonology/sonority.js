/** Ordinal sonority sequencing and syllable-contour violation analyzer. */

const LOW_VOWELS = new Set(Array.from('aɑɒæɐ'));
const MID_VOWELS = new Set(Array.from('eoɛɔəɘɵɤɜɞøœ'));
const HIGH_VOWELS = new Set(Array.from('iuyɪʏʊɨʉɯ'));
const GLIDES = new Set(Array.from('jwʋɰɥɹɻ'));
const LIQUIDS = new Set(Array.from('rɾɽʀlɭʎʟ'));
const NASALS = new Set(Array.from('mɱnɳɲŋɴ'));
const FRICATIVES = new Set(Array.from('ɸβfvθðszʃʒʂʐɕʑçʝxɣχʁħʕhɦɬɮ'));
const STOPS = new Set(Array.from('pbtdʈɖcɟkɡgqɢʔɓɗʄɠʛʧʤʦʣʨʥ'));

/** Return ordinal sonority rank (0=stop/affricate .. 7=low vowel) or null if unknown. */
export function sonorityRank(segment) {
    if (typeof segment !== 'string' || !segment) return null;
    if (segment.includes('͡') || segment.includes('͜')) return 0;
    const base = Array.from(segment)[0];
    if (LOW_VOWELS.has(base)) return 7;
    if (MID_VOWELS.has(base)) return 6;
    if (HIGH_VOWELS.has(base)) return 5;
    if (GLIDES.has(base)) return 4;
    if (LIQUIDS.has(base)) return 3;
    if (NASALS.has(base)) return 2;
    if (FRICATIVES.has(base)) return 1;
    if (STOPS.has(base)) return 0;
    return null;
}
export const sonority_rank = sonorityRank;

/** Evaluate ordinal sonority rises, falls, and SSP violations over IPA syllables. */
export function inspectSonority(syllables) {
    if (!Array.isArray(syllables)) {
        throw new TypeError(
            'Expected an array of syllables (each an array of IPA segment strings)',
        );
    }
    for (const syl of syllables) {
        if (!Array.isArray(syl) || syl.length === 0 || syl.some((s) => typeof s !== 'string')) {
            throw new RangeError('Each syllable must be a non-empty array of IPA segment strings');
        }
    }
    if (syllables.length === 0) {
        return {
            status: 'unavailable',
            reason: 'No syllables supplied',
            syllableCount: 0,
            totalRises: null,
            totalFalls: null,
            totalViolations: null,
            sspCompliantSyllableCount: null,
            syllables: [],
            provenance: 'Clements (1990) / Parker (2002) Ordinal Sonority Hierarchy',
        };
    }
    const analyzed = [];
    let totalRises = 0;
    let totalFalls = 0;
    let totalViolations = 0;
    let compliantCount = 0;
    let hasUncertain = false;
    for (const syl of syllables) {
        const ranks = syl.map((seg) => sonorityRank(seg));
        if (ranks.some((r) => r === null)) {
            hasUncertain = true;
            const unknown = syl.filter((_, idx) => ranks[idx] === null);
            analyzed.push({
                segments: [...syl],
                ranks,
                status: 'uncertain',
                reason: 'Contains unclassified IPA segment',
                unclassifiedSegments: unknown,
                peakIndex: null,
                rises: null,
                falls: null,
                onsetViolations: null,
                codaViolations: null,
                isSspCompliant: null,
            });
            continue;
        }
        const peakVal = Math.max(...ranks);
        const peakIdx = ranks.indexOf(peakVal);
        let rises = 0;
        let onsetViol = 0;
        for (let i = 0; i < peakIdx; i += 1) {
            if (ranks[i] < ranks[i + 1]) rises += 1;
            else onsetViol += 1;
        }
        let falls = 0;
        let codaViol = 0;
        for (let i = peakIdx; i < ranks.length - 1; i += 1) {
            if (ranks[i] > ranks[i + 1]) falls += 1;
            else codaViol += 1;
        }
        const compliant = onsetViol === 0 && codaViol === 0;
        totalRises += rises;
        totalFalls += falls;
        totalViolations += onsetViol + codaViol;
        if (compliant) compliantCount += 1;
        analyzed.push({
            segments: [...syl],
            ranks,
            status: 'observed',
            reason: null,
            unclassifiedSegments: [],
            peakIndex: peakIdx,
            rises,
            falls,
            onsetViolations: onsetViol,
            codaViolations: codaViol,
            isSspCompliant: compliant,
        });
    }
    return {
        status: hasUncertain ? 'uncertain' : 'observed',
        reason: hasUncertain ? 'At least one syllable contains an unclassified IPA segment' : null,
        syllableCount: syllables.length,
        totalRises: hasUncertain ? null : totalRises,
        totalFalls: hasUncertain ? null : totalFalls,
        totalViolations: hasUncertain ? null : totalViolations,
        sspCompliantSyllableCount: hasUncertain ? null : compliantCount,
        syllables: analyzed,
        provenance: 'Clements (1990) / Parker (2002) Ordinal Sonority Hierarchy',
    };
}
export const inspect_sonority = inspectSonority;
