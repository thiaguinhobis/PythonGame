// F8: o jogo como app (PWA). O service worker (dist/sw.js, gerado no build) guarda o jogo e o Python
// para funcionar offline depois do primeiro carregamento; no Android/Chrome o botão "Instalar" põe o
// ícone na tela inicial. No modo dev (npm run dev) nada disso liga, para não atrapalhar o recarregamento.

interface InstallPrompt extends Event {
  prompt(): Promise<void>;
  userChoice: Promise<{ outcome: "accepted" | "dismissed" }>;
}

let deferred: InstallPrompt | null = null;
const listeners = new Set<() => void>();
const notify = () => listeners.forEach((fn) => fn());

export function setupPwa() {
  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault(); // guarda o convite para mostrar no nosso botão
    deferred = e as InstallPrompt;
    notify();
  });
  window.addEventListener("appinstalled", () => { deferred = null; notify(); });
  if (import.meta.env.PROD && "serviceWorker" in navigator) {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("./sw.js").catch((err) => console.warn("service worker não registrou:", err));
    });
  }
}

/** Dá para instalar agora? (o navegador ofereceu e o jogo ainda não está instalado) */
export const canInstall = () => deferred !== null;

export async function install() {
  if (!deferred) return;
  const ev = deferred;
  deferred = null;
  await ev.prompt();
  await ev.userChoice.catch(() => null);
  notify();
}

/** Chama fn sempre que a possibilidade de instalar mudar; devolve a função que cancela. */
export function onInstallChange(fn: () => void) {
  listeners.add(fn);
  return () => listeners.delete(fn);
}
