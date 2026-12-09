import { invoke as nativeInvoke, isTauri } from "@tauri-apps/api/core";

export type CommandArgs = Record<string, unknown>;
export interface PlatformTransport {
  invoke<T>(command: string, args?: CommandArgs): Promise<T>;
}

const nativeTransport: PlatformTransport = {
  invoke<T>(command: string, args?: CommandArgs): Promise<T> {
    return nativeInvoke<T>(command, args);
  },
};

let browserTransport: PlatformTransport | undefined;

export function registerBrowserTransport(transport: PlatformTransport): void {
  if (isTauri()) throw new Error("Browser transport cannot replace native IPC.");
  if (browserTransport) throw new Error("Browser transport is already registered.");
  browserTransport = transport;
}

export function platformKind(): "native" | "browser" {
  return isTauri() ? "native" : "browser";
}

export async function invoke<T>(command: string, args?: CommandArgs): Promise<T> {
  const transport = isTauri() ? nativeTransport : browserTransport;
  if (!transport) throw new Error("Web servis bağlantısı yapılandırılmadı.");
  return transport.invoke<T>(command, args);
}
