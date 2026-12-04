// ⚙️ Configurações (seção 9.1 do GDD): tamanho da fonte, menos animação, ☁️ save na nuvem e exportar/importar.
// A nuvem (Gist do GitHub) deixa o mesmo save no celular e no PC; exportar/importar é o plano B, sem internet.
import { exportSave, importSave, storeSave, type SaveData } from "../state/save";
import { cloudConfig, connect, disconnect, pullMerged, pushNow, TOKEN_URL } from "../state/cloud";
import { clear, h } from "./dom";
import { setAudioSettings } from "../audio/mixer";
import { blip } from "../audio/voices";
import { sfx } from "../audio/sfx";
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
    soundSection(save),
    h("hr", {}),
    cloudSection(save),
    h("hr", {}),
    h("p", {}, h("b", {}, "Sem nuvem (plano B): "), "exporte o save aqui, mande o arquivo para o outro aparelho (e-mail, WhatsApp, Drive) e importe lá."),
    h("div", { class: "settings-ctl" }, exportBtn, importBtn, file),
    msg);
}

const hhmm = (t: number) => new Date(t).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
const progressKey = (s: SaveData) => JSON.stringify([s.stars, s.seals, s.unlockedWorlds, s.codes, s.progress, s.daily.history]);

/** ☁️ Conectar o save a um Gist secreto do GitHub do jogador (o mesmo token no celular e no PC). */
function cloudSection(save: SaveData): HTMLElement {
  const box = h("div", { class: "cloud-box" });
  const msg = h("p", { class: "settings-msg cloud-msg", role: "status" });
  const render = () => {
    clear(box);
    const c = cloudConfig();
    box.append(h("p", {}, h("b", {}, "☁️ Mesmo save no celular e no PC")));
    if (!c) {
      const token = h("input", { type: "password", class: "cloud-token", placeholder: "cole aqui o token (ghp_...)", autocomplete: "off", spellcheck: "false" });
      const btn = h("button", { class: "btn primary small cloud-connect", onclick: async () => {
        btn.disabled = true;
        msg.textContent = "⏳ Conectando ao GitHub...";
        try {
          const r = await connect(token.value, save);
          Object.assign(save, r.merged);
          storeSave(save, true);
          msg.textContent = r.created
            ? `✅ Conectado como ${r.login}. Seu save foi para a nuvem. Agora faça o mesmo no outro aparelho.`
            : `✅ Conectado como ${r.login}. Juntei o progresso deste aparelho com o da nuvem. Recarregando...`;
          setTimeout(() => location.reload(), r.created ? 2500 : 1200);
        } catch (e) {
          msg.textContent = `❌ ${(e as Error).message}`;
          btn.disabled = false;
        }
      } }, "Conectar");
      box.append(
        h("ol", { class: "cloud-steps" },
          h("li", {}, h("a", { href: TOKEN_URL, target: "_blank", rel: "noopener" }, "Crie um token no GitHub"), " (já vem só com a caixa ", h("b", {}, "gist"), " marcada; desça e clique em Generate token)."),
          h("li", {}, "Copie o token, cole abaixo e toque em Conectar."),
          h("li", {}, "No outro aparelho, faça o mesmo com o ", h("b", {}, "mesmo token"), ".")),
        h("div", { class: "settings-ctl cloud-form" }, token, btn),
        h("p", { class: "cloud-note" }, "O token fica só neste aparelho e só dá acesso aos seus Gists. O save vai para um Gist secreto chamado correio-da-trama-save.json."));
      return;
    }
    const status = h("p", { class: "cloud-status" }, `✅ Conectado como ${c.login}`,
      c.lastSync ? ` · última sincronização às ${hhmm(c.lastSync)}` : "", c.error ? h("span", { class: "cloud-error" }, ` ⚠️ ${c.error}`) : null);
    const sync = h("button", { class: "btn primary small cloud-sync", onclick: async () => {
      sync.disabled = true;
      msg.textContent = "⏳ Sincronizando...";
      const merged = await pullMerged(save, 15000);
      const changed = merged !== null && progressKey(merged) !== progressKey(save);
      if (merged) { Object.assign(save, merged); storeSave(save, true); }
      const ok = await pushNow(save);
      if (changed) { msg.textContent = "✅ Chegou progresso do outro aparelho. Recarregando..."; setTimeout(() => location.reload(), 1200); return; }
      msg.textContent = ok ? "✅ Tudo em dia." : `❌ ${cloudConfig()?.error ?? "Não deu para sincronizar."}`;
      sync.disabled = false;
      render();
    } }, "🔄 Sincronizar agora");
    const off = h("button", { class: "btn small cloud-disconnect", onclick: () => {
      if (!confirm("Desconectar este aparelho da nuvem? O progresso daqui continua salvo, mas para de ir para o outro aparelho.")) return;
      disconnect();
      msg.textContent = "Desconectado. O Gist continua no seu GitHub, caso queira conectar de novo.";
      render();
    } }, "Desconectar");
    box.append(status, h("p", { class: "cloud-note" }, "O jogo manda o save sozinho enquanto você joga e puxa o do outro aparelho toda vez que abre."),
      h("div", { class: "settings-ctl" }, sync, off));
  };
  render();
  return h("div", {}, box, msg);
}

/** 🔊 Volumes separados (música, efeitos, vozes), silenciar, vozes e velocidade do texto (AUDIO.md seção 5). */
function soundSection(save: SaveData): HTMLElement {
  const a = save.settings.audio;
  const changed = () => { setAudioSettings(a); storeSave(save, true); };
  const slider = (key: "master" | "music" | "sfx" | "voices", label: string, preview?: () => void) => {
    const out = h("b", { class: "vol-value" }, `${Math.round(a[key] * 100)}%`);
    const input = h("input", { type: "range", min: "0", max: "100", step: "5", value: String(Math.round(a[key] * 100)), class: `vol vol-${key}`, "aria-label": label,
      oninput: () => { a[key] = Number(input.value) / 100; out.textContent = `${input.value}%`; changed(); },
      onchange: () => preview?.() });
    return h("label", { class: "settings-row sound-row" }, h("span", {}, label), h("div", { class: "settings-ctl" }, input, out));
  };
  const check = (key: "muted" | "voicesOn" | "reduceRepetitive", label: string) => {
    const input = h("input", { type: "checkbox", class: `snd-${key}`, checked: a[key], onchange: () => { a[key] = input.checked; changed(); } });
    return h("label", { class: "settings-row" }, h("span", {}, label), input);
  };
  const speeds = [["slow", "Lenta"], ["normal", "Normal"], ["fast", "Rápida"], ["instant", "Instantânea"]] as const;
  const speed = h("select", { class: "text-speed", "aria-label": "Velocidade do texto", onchange: () => { a.textSpeed = speed.value as typeof a.textSpeed; changed(); } },
    ...speeds.map(([v, l]) => h("option", { value: v, selected: a.textSpeed === v }, l)));
  return h("div", { class: "sound-box" },
    h("p", {}, h("b", {}, "🔊 Som")),
    check("muted", "Silenciar tudo"),
    slider("master", "Volume geral"),
    slider("music", "Música"),
    slider("sfx", "Efeitos", () => sfx("testPass")),
    slider("voices", "Vozes", () => { blip("pip", "o"); setTimeout(() => blip("pip", "i"), 90); }),
    check("voicesOn", "Vozes dos personagens (bip por letra)"),
    h("label", { class: "settings-row" }, h("span", {}, "Velocidade do texto"), speed),
    check("reduceRepetitive", "Reduzir sons repetitivos (menos bips, sem tique do passo a passo)"));
}
