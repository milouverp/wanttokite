// Kleine client voor de wanttokite API. Draait op de server (Server Components).

export type Level = "beginner" | "intermediate" | "advanced" | "expert" | "all";

export type Spot = {
  id: number;
  slug: string;
  name: string;
  country: string;
  country_code: string;
  region: string | null;
  lat: number;
  lon: number;
  has_iko_school: boolean;
  best_months: number[];
  wind_description: string | null;
  water_types: string[];
  levels: Level[];
};

export type Operator = {
  id: number;
  slug: string;
  name: string;
  country_of_origin: string | null;
  website: string | null;
  kind: string | null;
  destinations: string | null;
  price_from: string | null;
  currency: string | null;
  data_quality: string | null;
};

const API_URL = process.env.API_URL ?? "http://localhost:8000";

export class ApiError extends Error {}

export async function apiGet<T>(path: string): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, { cache: "no-store" });
  } catch {
    throw new ApiError(`De API is niet bereikbaar op ${API_URL}. Draait docker compose?`);
  }
  if (!res.ok) {
    throw new ApiError(`API gaf ${res.status} terug voor ${path}`);
  }
  return (await res.json()) as T;
}
