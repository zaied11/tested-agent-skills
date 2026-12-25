const FROM = 'أإآٱىئؤة٠١٢٣٤٥٦٧٨٩';
const TO = 'ااااييوه0123456789';

/** One spelling for Arabic words. For matching only; always show people the original text. */
export function fold(text: string): string {
  return text
    .replace(/[\u0621\u0640\u064B-\u065F\u0670]/g, '') // lone hamza, tatweel, vowel marks
    .replace(/[أإآٱىئؤة٠-٩]/g, (c) => TO[FROM.indexOf(c)])
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .trim();
}
