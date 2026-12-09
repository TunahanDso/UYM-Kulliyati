export class ScholarHttpError extends Error {
  constructor(public readonly status: number, message: string) {
    super(message);
    this.name = "ScholarHttpError";
  }
}

export class BrowserHttp {
  constructor(private readonly transport: typeof fetch = fetch.bind(globalThis)) {}

  async request(path: string, options: { method?: "GET" | "POST" | "PUT" | "DELETE"; token?: string; body?: unknown; signal?: AbortSignal } = {}): Promise<Response> {
    if (!/^\/api\/[a-zA-Z0-9/_-]+$/.test(path) || path.includes("//")) {
      throw new Error("Geçersiz servis yolu.");
    }
    const headers = new Headers({ Accept: "application/json" });
    if (options.token) headers.set("Authorization", "Bearer " + options.token);
    if (options.body !== undefined) headers.set("Content-Type", "application/json");
    const response = await this.transport(path, {
      method: options.method ?? "GET", headers,
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
      credentials: "same-origin", redirect: "error", cache: "no-store",
      signal: options.signal ?? AbortSignal.timeout(15000),
    });
    if (!response.ok) {
      await response.body?.cancel();
      const message = response.status === 401 ? "Oturum sona erdi. Yeniden giriş yapın."
        : response.status === 403 ? "Bu işlem için erişim yetkiniz yok."
        : response.status === 429 ? "Çok fazla istek. Daha sonra tekrar deneyin."
        : "Sunucu işlemi tamamlayamadı.";
      throw new ScholarHttpError(response.status, message);
    }
    return response;
  }

  async json<T>(path: string, options?: Parameters<BrowserHttp["request"]>[1]): Promise<T> {
    const response = await this.request(path, options);
    const limit = 4_000_000;
    if (!response.headers.get("Content-Type")?.toLowerCase().startsWith("application/json") ||
        Number(response.headers.get("Content-Length")) > limit || !response.body) {
      await response.body?.cancel();
      throw new Error("Geçersiz servis yanıtı.");
    }
    const reader = response.body.getReader();
    const decoder = new TextDecoder("utf-8", { fatal: true });
    let size = 0, raw = "";
    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        size += value.byteLength;
        if (size > limit) throw new Error("Servis yanıtı çok büyük.");
        raw += decoder.decode(value, { stream: true });
      }
      return JSON.parse(raw + decoder.decode()) as T;
    } finally {
      await reader.cancel().catch(() => {});
      reader.releaseLock();
    }
  }
}
