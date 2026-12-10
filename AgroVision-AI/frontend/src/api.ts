export const API = (
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000"
).replace(/\/$/, "");
export type Detection = {
  class_id: number;
  class_name: string;
  confidence: number;
  box: number[];
};
export type Advice = {
  text: string;
  language: string;
  question: string;
  created_at: string;
};
export type Scan = {
  id: string;
  created_at: string;
  width: number;
  height: number;
  threshold: number;
  inference_ms: number;
  detections: Detection[];
  status: string;
  advisories: Advice[];
};
let sessionPromise: Promise<string> | null = null;
async function token(): Promise<string> {
  const saved = localStorage.getItem("agrovision-session");
  if (saved) return saved;
  if (!sessionPromise)
    sessionPromise = fetch(`${API}/session`, { method: "POST" })
      .then(async (r) => {
        if (!r.ok)
          throw new Error(
            "Could not create a private session. Please retry shortly.",
          );
        const data = await r.json();
        localStorage.setItem("agrovision-session", data.token);
        return data.token as string;
      })
      .finally(() => {
        sessionPromise = null;
      });
  return sessionPromise;
}
export async function api<T>(
  path: string,
  options: RequestInit = {},
  privateRequest = true,
): Promise<T> {
  const headers = new Headers(options.headers);
  if (privateRequest) headers.set("Authorization", `Bearer ${await token()}`);
  let response: Response;
  try {
    response = await fetch(API + path, { ...options, headers });
  } catch {
    throw new Error(
      "Cannot reach the server. Check your connection; a sleeping host may need a moment to start.",
    );
  }
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    if (response.status === 401) localStorage.removeItem("agrovision-session");
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : `Request failed (${response.status}). Check your inputs.`,
    );
  }
  return response.status === 204 ? (undefined as T) : response.json();
}
export function saveReport(scan: Scan) {
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(scan, null, 2)], { type: "application/json" }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = `agrovision-${scan.id}.json`;
  a.click();
  URL.revokeObjectURL(url);
}
export const label = (text: string) =>
  text.replace(/_/g, " ").replace(/^lychee /i, "");
export const percent = (n: number | null | undefined) =>
  n == null ? "—" : `${(n * 100).toFixed(1)}%`;
