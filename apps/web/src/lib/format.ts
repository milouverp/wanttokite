const MONTHS = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"];

export function monthName(month: number): string {
  return MONTHS[month - 1] ?? "?";
}

const LEVELS: Record<string, string> = {
  beginner: "beginner",
  intermediate: "gevorderd",
  advanced: "ervaren",
  expert: "expert",
  all: "alle niveaus",
};

export function levelName(level: string): string {
  return LEVELS[level] ?? level;
}

export function countryName(code: string | null): string {
  if (!code) return "onbekend";
  try {
    return new Intl.DisplayNames(["nl"], { type: "region" }).of(code) ?? code;
  } catch {
    return code;
  }
}

export function flag(code: string | null): string {
  if (!code || !/^[A-Z]{2}$/.test(code)) return "🏳️";
  return String.fromCodePoint(...[...code].map((c) => 0x1f1e6 + c.charCodeAt(0) - 65));
}
