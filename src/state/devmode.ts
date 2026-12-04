// 🧪 Modo Avaliador: para alguém (ex.: um amigo dev) conhecer o jogo inteiro sem fazer o caminho.
// Liga com ?dev=1 no link e desliga com ?dev=0 (ou pelo botão "Sair" do selo). Fica ligado na aba enquanto ela estiver aberta.
// Usa um save SEPARADO (correio-da-trama/save-dev) e não sincroniza com a nuvem: o progresso de verdade nunca é tocado.
const FLAG = "correio-da-trama/dev";

function detect(): boolean {
  try {
    const p = new URLSearchParams(location.search).get("dev");
    if (p === "1") sessionStorage.setItem(FLAG, "1");
    if (p === "0") sessionStorage.removeItem(FLAG);
    return sessionStorage.getItem(FLAG) === "1";
  } catch {
    return false;
  }
}

export const DEV = detect();

export function exitDev() {
  try { sessionStorage.removeItem(FLAG); } catch { /* nada */ }
  location.href = location.pathname;
}
