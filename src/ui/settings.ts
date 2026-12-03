// ⚙️ Configurações (seção 9.1 do GDD): tamanho da fonte, menos animação e exportar/importar o save.
// Exportar/importar é o jeito de levar o progresso do celular para o PC (cada aparelho guarda o seu).
import { exportSave, importSave, storeSave, type SaveData } from "../state/save";
import { h } from "./dom";
import { modal } from "./overlays";

const MIN_FONT = 13, MAX_FONT = 22;

export function openSettings(save: SaveData, onChange: () => void) {
  const fontValue = h("b", { class: "font-value" }, `${save.settings.fontSize}px`);
  const setFont = (d: number) => {
    save.settings.fontSize = Math.min(MAX_FONT, Math.max(MIN_FONT, save.settings.fontSize + d));
    fontValue.textContent = `${save.settings.fontSize}px`;
    storeSave(save, true);
    onChange();
  };
  const motion = h("input", { type: "checkbox", class: "motion-toggle", checked: save.settings.reducedMotion, onchange: () => {
    save.settings.reducedMotion = motion.checked;
    storeSave(save, true);
    onChange();
  } });

  const msg = h("p", { class: "settings-msg", role: "status" });
  const exportBtn = h("button", { class: "btn primary small export-save-btn", onclick: () => {
    const blob = new Blob([exportSave(save)], { type: "application/json" });
    const a = h("a", { href: URL.createObjectURL(blob), download: `correio-da-trama-save-${new Date().toISOString().slice(0, 10)}.json` });
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    msg.textContent = "✅ Save baixado. Abra o jogo no outro aparelho e use Importar.";
  } }, "⬇️ Exportar save");
  const file = h("input", { type: "file", accept: ".json,application/json", class: "import-save-input", hidden: true, onchange: async () => {
    const f = file.files?.[0];
    file.value = "";
    if (!f) return;
    try {
      const text = await f.text();
      const raw = JSON.parse(text);
      if (!raw || typeof raw !== "object" || !("stars" in raw) || !("seals" in raw)) throw new Error("não é um save");
      const next = importSave(text);
      const n = Object.keys(next.stars).length;
      if (!confirm(`Trocar o progresso deste aparelho pelo do arquivo (${n} missões com estrela)? O progresso atual daqui some.`)) return;
      storeSave(next, true);
      location.reload();
    } catch {
      msg.textContent = "❌ Esse arquivo não é um save do Correio da Trama.";
    }
  } });
  const importBtn = h("button", { class: "btn small import-save-btn", onclick: () => file.click() }, "⬆️ Importar save");

  modal("⚙️ Configurações", () => {},
    h("div", { class: "settings-row" }, h("span", {}, "Tamanho da letra do código"),
      h("div", { class: "settings-ctl" },
        h("button", { class: "btn small font-down", "aria-label": "Diminuir letra", onclick: () => setFont(-1) }, "A−"),
        fontValue,
        h("button", { class: "btn small font-up", "aria-label": "Aumentar letra", onclick: () => setFont(1) }, "A+"))),
    h("label", { class: "settings-row" }, h("span", {}, "Menos animação (viagens curtas, bom para celular fraco)"), motion),
    h("hr", {}),
    h("p", {}, h("b", {}, "Levar o progresso para outro aparelho: "), "cada navegador guarda o seu save. Exporte aqui, mande o arquivo para o outro aparelho (e-mail, WhatsApp, Drive) e importe lá."),
    h("div", { class: "settings-ctl" }, exportBtn, importBtn, file),
    msg);
}
