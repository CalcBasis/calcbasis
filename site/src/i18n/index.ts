import en from './en';

// To add a language: create ./<locale>.ts with the same shape as en.ts,
// register it here, add it to `i18n.locales` and the sitemap map in
// astro.config.mjs, and add src/pages/<locale>/index.astro.
export const locales = { en } as const;
export type Locale = keyof typeof locales;
export const defaultLocale: Locale = 'en';

export function t(locale: Locale = defaultLocale) {
  return locales[locale];
}

/** Path of a page in a given locale. The default locale has no prefix. */
export function localePath(locale: Locale, path = '/') {
  return locale === defaultLocale ? path : `/${locale}${path}`;
}

export const GITHUB_REPO = 'https://github.com/CalcBasis/calcbasis';
export const GITHUB_ORG = 'https://github.com/CalcBasis';
