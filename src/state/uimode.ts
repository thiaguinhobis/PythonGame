// 🎮 Modo jogo (padrão): a cena 3D ocupa a tela inteira, a Agência é andável e o código, a missão e o console
// abrem em janelinhas. 🗂️ Modo clássico: as listas e os 4 painéis de antes.
// Troca com ?ui=classico / ?ui=jogo no link ou pelo botão 🗂️/🎮 dentro da missão.
// Fica lembrado NESTE aparelho (localStorage), separado do save: trocar de modo nunca mexe no progresso.
const FLAG = "correio-da-trama/ui";

function detect(): boolean {
  try {
    const p = new URLSearchParams(location.search).get("ui");
    if (p === "jogo") localStorage.setItem(FLAG, "jogo");
    if (p === "classico") localStorage.setItem(FLAG, "classico");
    return localStorage.getItem(FLAG) !== "classico";   // sem escolha guardada = modo jogo
  } catch {
    return true;
  }
}

export let GAME_UI = detect();

/** Troca de modo sem recarregar a página: quem chama reabre a tela atual. */
export function setGameUi(on: boolean) {
  GAME_UI = on;
  try { localStorage.setItem(FLAG, on ? "jogo" : "classico"); } catch { /* modo privado: vale só até fechar a aba */ }
}
