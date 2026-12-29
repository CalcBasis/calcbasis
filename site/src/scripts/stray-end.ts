// Punctuation that a sentence puts after an address: closing brackets and quotes, full stops, commas and
// the like, also when the browser has percent-encoded them.
const STRAY = /(?:[)\]}>.,;:!?'"’”»]|%2[29]|%3[Ee]|%5[Dd]|%7[Dd]|%E2%80%9[9Dd]|%C2%BB)+$/;

/** The path without the punctuation at its end, with a trailing slash, or null when there is none. */
export function strayEnd(path: string): string | null {
  const cleaned = path.replace(STRAY, '');
  if (cleaned === path || cleaned === '') return null;
  return cleaned.endsWith('/') ? cleaned : `${cleaned}/`;
}
