let csrfToken = "";
let authGeneration = 0;
export const getAuthGeneration = () => authGeneration;
export const advanceAuthGeneration = () => ++authGeneration;
export const setCsrf = (token: string) => {
  csrfToken = token;
  advanceAuthGeneration();
};
export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message);
  }
}
export async function api<T>(
  path: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
  const generation = getAuthGeneration();
  const controller = new AbortController();
  const timer = window.setTimeout(
    () => controller.abort(),
    path.startsWith("/ai/") ? 100000 : 20000,
  );
  try {
    const response = await fetch(`/api/v1${path}`, {
      method,
      credentials: "same-origin",
      signal: controller.signal,
      headers: {
        Accept: "application/json",
        ...(body !== undefined ? { "Content-Type": "application/json" } : {}),
        ...(method !== "GET" ? { "X-CSRF-Token": csrfToken } : {}),
      },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
    const data = await response.json().catch(() => {
      throw new ApiError(
        "The server returned an invalid response.",
        response.status,
      );
    });
    if (!response.ok) {
      if (
        response.status === 401 &&
        path !== "/auth/login" &&
        generation === getAuthGeneration()
      ) {
        window.dispatchEvent(new Event("session-expired"));
      }
      const fields = data.fields
        ?.map(
          (f: { field: string; message: string }) => `${f.field}: ${f.message}`,
        )
        .join("; ");
      throw new ApiError(
        fields || data.error || "Request failed.",
        response.status,
      );
    }
    return data as T;
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError(
      "The backend could not be reached. Check Docker and try again.",
      0,
    );
  } finally {
    window.clearTimeout(timer);
  }
}
