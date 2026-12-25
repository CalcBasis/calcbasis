/**
 * What a query means, for the search box: known terms and their synonyms, Chinese typed with wrong
 * characters that sound right (焊逢 for 焊缝), and pinyin (luoshuan). The same rules as the engine's
 * search (packages/calcbasis/src/calcbasis/search.py and spelling_zh.py), on the same lists, which
 * come from /search-terms.json. English spelling is left to MiniSearch.
 */
export interface Terms { synonyms: string[][]; pinyin: string }
/** One part of the query: any of `options` matches it. The first is what was typed or meant. */
export interface Part { options: string[] }
/** `text` is the query with the corrections made. */
export interface Reading { text: string; parts: Part[]; corrections: [from: string, to: string][] }

export const CJK = /[㐀-鿿豈-﫿]/;
const CJK_RUN = /[㐀-鿿豈-﫿]+/g;
const MIN_TERM = 2, MAX_TERM = 5, COMMON = 10, MIN_LATIN = 5, MAX_READINGS = 16;

const fold = (s: string) => s.replace(/^zh/, 'z').replace(/^ch/, 'c').replace(/^sh/, 's').replace(/([aei])ng$/, '$1n');
const singular = (w: string) => (w.length > 3 && /[^sui]s$/.test(w) ? w.slice(0, -1) : w);
const wordsOf = (text: string) => text.toLowerCase().replace(CJK_RUN, ' ').split(/\s+/).filter(Boolean);
export const grams = (run: string) => (run.length === 1 ? [run] : Array.from({ length: run.length - 1 }, (_, i) => run.slice(i, i + 2)));

export class QueryReader {
  private known = new Set<string>();
  private groupOf = new Map<string, string[]>();
  private phrases: { words: string[]; group: string[] }[] = [];
  private sounds = new Map<string, string[]>();
  private bySound = new Map<string, string[]>();
  private byPinyin = new Map<string, string>();
  private count = new Map<string, number>();
  private vocabulary = new Set<string>();

  /** `texts` holds, for each calculation, its names, keywords and group: the terms of the catalog. */
  constructor(terms: Terms, texts: string[]) {
    for (const text of texts) {
      const seen = new Set<string>();
      for (const [run] of text.matchAll(CJK_RUN)) {
        this.known.add(run);
        for (const g of grams(run)) seen.add(g);
      }
      for (const g of seen) this.count.set(g, (this.count.get(g) ?? 0) + 1);
      for (const w of text.toLowerCase().match(/[a-z]+/g) ?? []) this.vocabulary.add(w).add(singular(w));
    }
    for (const group of terms.synonyms) {
      for (const phrase of group) {
        if (CJK.test(phrase)) {
          this.known.add(phrase);
          if (!this.groupOf.has(phrase)) this.groupOf.set(phrase, group);
        } else {
          const words = wordsOf(phrase).map(singular);
          for (const w of words) this.vocabulary.add(w);
          this.phrases.push({ words, group });
        }
      }
    }
    this.phrases.sort((a, b) => b.words.length - a.words.length);
    for (const line of terms.pinyin.trim().split('\n')) {
      const [sound, chars = ''] = line.split(' ');
      for (const char of chars) this.sounds.set(char, [...(this.sounds.get(char) ?? []), sound]);
    }
    const common = [...this.known].filter((t) => t.length >= MIN_TERM && t.length <= MAX_TERM && this.frequency(t) > 0)
      .sort((a, b) => this.frequency(b) - this.frequency(a) || (a < b ? -1 : 1));
    for (const term of common) {
      const readings = this.readings(term);
      for (const r of readings) if (!this.byPinyin.has(r.join(''))) this.byPinyin.set(r.join(''), term);
      for (const key of new Set(readings.map((r) => r.map(fold).join(' ')))) this.bySound.set(key, [...(this.bySound.get(key) ?? []), term]);
    }
  }

  read(query: string): Reading {
    const corrections: Reading['corrections'] = [];
    let words = wordsOf(query);
    const runs = [...query.matchAll(CJK_RUN)].map(([run]) => run);
    const unknown = words.filter((w) => /^[a-z]+$/.test(w) && !this.vocabulary.has(singular(w)));
    const all = unknown.length && words.length > 1 ? this.fromPinyin(words.join('')) : null;
    for (const [shown, found] of all ? [[words.join(' '), all] as const] : unknown.map((w) => [w, this.fromPinyin(w)] as const)) {
      if (!found) continue;
      corrections.push([shown, found.join(' ')]);
      runs.push(...found);
      words = all ? [] : words.filter((w) => w !== shown);
    }

    const parts: Part[] = [];
    const used = new Set<string[]>();
    const addGroup = (group: string[], typed: string) => {
      if (!used.has(group)) parts.push({ options: [typed, ...group.filter((p) => p !== typed)] });
      used.add(group);
    };
    const stems = words.map(singular);
    const taken = words.map(() => false);
    for (const { words: phrase, group } of this.phrases) {
      for (let i = 0; i + phrase.length <= stems.length; i++) {
        if (used.has(group) || !phrase.every((w, k) => stems[i + k] === w && !taken[i + k])) continue;
        taken.fill(true, i, i + phrase.length);
        addGroup(group, words.slice(i, i + phrase.length).join(' '));
      }
    }
    words.forEach((w, i) => { if (!taken[i]) parts.push({ options: [w] }); });
    const text = [...words];
    for (const written of runs) {
      const [run, changes] = this.correct(written);
      corrections.push(...changes);
      text.push(run);
      for (const piece of this.groupOf.has(run) ? [run] : this.segment(run)) {
        const group = this.groupOf.get(piece);
        if (group) addGroup(group, piece);
        else parts.push({ options: [piece] });
      }
    }
    return { text: corrections.length ? text.join(' ') : query, parts, corrections };
  }

  /** In how many calculations a Chinese string can be at most: those of its rarest two characters. */
  private frequency(text: string): number {
    return Math.min(...grams(text).map((g) => this.count.get(g) ?? 0));
  }

  private readings(text: string): string[][] {
    let out: string[][] = [[]];
    for (const char of text) out = out.flatMap((r) => (this.sounds.get(char) ?? []).map((s) => [...r, s])).slice(0, MAX_READINGS);
    return out;
  }

  /** Splits a run into known terms, covering as many characters as possible with few pieces. */
  private segment(run: string): string[] {
    const best: ({ covered: number; pieces: string[] } | null)[] = [{ covered: 0, pieces: [] }, ...Array(run.length).fill(null)];
    const offer = (at: number, covered: number, pieces: string[]) => {
      const b = best[at];
      if (!b || covered > b.covered || (covered === b.covered && pieces.length < b.pieces.length)) best[at] = { covered, pieces };
    };
    for (let i = 0; i < run.length; i++) {
      const { covered, pieces } = best[i]!;
      for (let j = i + 1; j <= run.length; j++) {
        const piece = run.slice(i, j);
        if (this.known.has(piece) && (piece !== run || run.length <= 2)) offer(j, covered + piece.length, [...pieces, piece]);
      }
      const last = pieces.at(-1);
      if (last !== undefined && !this.known.has(last)) offer(i + 1, covered, [...pieces.slice(0, -1), last + run[i]]);
      else offer(i + 1, covered, [...pieces, run[i]]);
    }
    return best[run.length]!.pieces;
  }

  /** See `Speller.correct` in spelling_zh.py for the rules. */
  private correct(run: string): [string, Reading['corrections']] {
    const rest: boolean[] = [];
    const inside: boolean[] = [];
    for (const piece of this.segment(run)) {
      const known = this.known.has(piece);
      for (let k = 0; k < piece.length; k++) { rest.push(!known); inside.push(known && k > 0); }
    }
    inside.push(false);
    const changes: Reading['corrections'] = [];
    if (this.groupOf.has(run)) return [run, changes];
    for (let size = Math.min(MAX_TERM, run.length); size >= MIN_TERM; size--) {
      for (let at = 0; at + size <= run.length; at++) {
        const written = run.slice(at, at + size);
        if (!rest.slice(at, at + size).includes(true) || this.known.has(written) || inside[at] || inside[at + size]) continue;
        const better = this.soundsLike(written);
        const seen = this.frequency(written);
        if (!better || seen * 50 > this.frequency(better) || (size === 2 && seen > 1)) continue;
        run = run.slice(0, at) + better + run.slice(at + size);
        rest.fill(false, at, at + size);
        changes.push([written, better]);
      }
    }
    return [run, changes];
  }

  private soundsLike(written: string): string | null {
    for (const key of new Set(this.readings(written).map((r) => r.map(fold).join(' ')))) {
      for (const term of this.bySound.get(key) ?? []) {
        if (![...term].some((c, i) => c === written[i])) continue;
        const same = () => [...term].every((c, i) => this.sounds.get(c)!.some((s) => this.sounds.get(written[i])!.includes(s)));
        if (term.length > 2 || (this.frequency(term) >= COMMON && same())) return term;
      }
    }
    return null;
  }

  private fromPinyin(text: string): string[] | null {
    if (text.length < MIN_LATIN) return null;
    const best: (string[] | null)[] = [[], ...Array(text.length).fill(null)];
    for (let end = 1; end <= text.length; end++) {
      for (let start = 0; start < end; start++) {
        const before = best[start], term = this.byPinyin.get(text.slice(start, end));
        if (before && term && (!best[end] || before.length + 1 < best[end]!.length)) best[end] = [...before, term];
      }
    }
    return best[text.length];
  }
}
