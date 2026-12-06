// 🎮 Modo jogo (protótipo): a cena 3D ocupa a tela inteira e o código, a missão e o console abrem em janelinhas.
// Liga com ?ui=jogo no link e desliga com ?ui=classico (ou pelo botão 🗂️ dentro da missão).
// Fica lembrado NESTE aparelho (localStorage), separado do save: trocar de modo nunca mexe no progresso.
const FLAG = "correio-da-trama/ui";

function detect(): boolean {
  try {
    const p = new URLSearchParams(location.search).get("ui");
    if (p === "jogo") localStorage.setItem(FLAG, "jogo");
    if (p === "classico") localStorage.removeItem(FLAG);
    return localStorage.getItem(FLAG) === "jogo";
  } catch {
    return false;
  }
}

export let GAME_UI = detect();

/** Troca de modo sem recarregar a página: quem chama reabre a tela atual. */
export function setGameUi(on: boolean) {
  GAME_UI = on;
  try {
    if (on) localStorage.setItem(FLAG, "jogo");
    else localStorage.removeItem(FLAG);
  } catch { /* modo privado: vale só até fechar a aba */ }
}
