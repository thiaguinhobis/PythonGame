// Janelas por cima do jogo: a lojinha da Tia Nanda (selos) e o Manual do Entregador (com busca).
import { apiManualPages } from "../game/api";
import type { PythonBridge } from "../python/bridge";
import { sayBox } from "./dialogue";
import { sfx } from "../audio/sfx";
import type { Mission } from "../game/mission";
import { sealName } from "../game/progress";
import { storeSave, type SaveData } from "../state/save";
import { clear, h } from "./dom";

export interface ShopItem { seal: string; price: number; after: string; desc_pt: string; nanda_pt: string }
export interface ManualPage {
  id: string; world: number; title: string; body_pt: string; example?: string; runnable?: boolean;
  vocab?: { en: string; pt: string }[]; common_error?: string; read_more?: string;
  auto?: boolean; // Mundo Programável: página gerada do registro da API (já vem filtrada)
}

export function modal(title: string, onClose: () => void, ...body: (HTMLElement | null)[]) {
  const close = () => { wrap.remove(); onClose(); };
  const wrap = h("div", { class: "modal-wrap", onclick: (e) => { if (e.target === wrap) close(); } },
    h("div", { class: "modal", role: "dialog", "aria-label": title },
      h("header", {}, h("h2", {}, title), h("button", { class: "card-close modal-close", "aria-label": "Fechar", onclick: close }, "✕")),
      ...body.filter(Boolean) as HTMLElement[]));
  wrap.addEventListener("keydown", (e) => { if ((e as KeyboardEvent).key === "Escape") close(); });
  document.body.append(wrap);
  return wrap;
}

/** Selos aparecem na loja só depois da missão de "dor" correspondente (seção 5.3). */
export function openShop(save: SaveData, items: ShopItem[], missions: Record<string, Mission>, onChange: () => void) {
  const list = h("div", { class: "shop-list" });
  let say = sayBox("nanda", "Entra, querido! Aqui tem selo de licença fresquinho. Cada um libera um pedaço do Python.");
  const wallet = h("p", { class: "wallet" });
  const render = () => {
    clear(list);
    wallet.textContent = `Você tem 🪙 ${save.tips}`;
    for (const it of items) {
      const open = (save.stars[it.after] ?? 0) > 0;
      const owned = save.seals.includes(it.seal);
      const buy = h("button", { class: "btn primary small buy-btn", "data-seal": it.seal, onclick: () => {
        if (save.tips < it.price) return;
        save.tips -= it.price;
        save.seals.push(it.seal);
        storeSave(save, true);
        sfx("stamp");
        say.replaceWith(say = sayBox("nanda", it.nanda_pt));
        onChange();
        render();
      } }, `Comprar por 🪙 ${it.price}`);
      (buy as HTMLButtonElement).disabled = save.tips < it.price;
      list.append(h("div", { class: `shop-item ${owned ? "owned" : ""} ${open ? "" : "locked"}` },
        h("div", { class: "seal-icon" }, owned ? "✅" : open ? "🏷️" : "🔒"),
        h("div", {}, h("b", {}, `Selo ${sealName(it.seal)}`), h("p", {}, open ? it.desc_pt : `Aparece depois da missão ${it.after}${missions[it.after] ? ` (${missions[it.after].title})` : ""}.`)),
        owned ? h("span", { class: "muted" }, "Seu!") : open ? buy : null));
    }
  };
  render();
  modal("🛍️ Lojinha da Tia Nanda", () => {}, say, wallet, list);
}

export function openManual(save: SaveData, pages: ManualPage[], bridge: PythonBridge) {
  pages = [...apiManualPages(save), ...pages];
  const unlocked = pages.filter((p) => p.auto || save.manual.includes(p.id));
  const search = h("input", { type: "search", class: "manual-search", placeholder: "Buscar no Manual (ex.: aspas, input, float)…", "aria-label": "Buscar no Manual" });
  const list = h("div", { class: "manual-list" });
  const detail = h("article", { class: "manual-page", hidden: true });
  const fold = (t: string) => t.normalize("NFD").replace(/\p{Mn}/gu, "").toLowerCase();
  const show = (p: ManualPage) => {
    clear(detail);
    detail.hidden = false;
    list.hidden = true;
    const out = h("div", { class: "card-out", hidden: true });
    detail.append(...[
      h("button", { class: "btn small", onclick: () => { detail.hidden = true; list.hidden = false; } }, "◀ Voltar"),
      h("h3", {}, p.title), h("p", {}, p.body_pt),
      p.example ? h("pre", { class: "code-sample" }, p.example) : null,
      p.example && p.runnable !== false ? h("button", { class: "btn small", onclick: async () => {
        out.hidden = false;
        clear(out);
        const r = await bridge.run({ code: p.example!, mode: "run", seals: save.seals, inputs: ["5", "5", "5"] });
        out.append(h("pre", { class: "stdout" }, r.stdout || "(nada)"));
        if (r.error) out.append(h("div", { class: "pip-error small" }, r.error.pt));
      } }, "▶ Rodar exemplo") : null, out,
      p.vocab?.length ? h("p", {}, h("b", {}, "🇬🇧 Vocabulário: "), p.vocab.map((v) => `${v.en} = ${v.pt}`).join(" · ")) : null,
      p.common_error ? h("p", {}, h("b", {}, "🐛 Erro comum: "), p.common_error) : null,
      p.read_more ? h("p", { class: "muted" }, h("b", {}, "📚 Leia mais: "), p.read_more) : null].filter((x) => x !== null) as HTMLElement[]);
  };
  const render = () => {
    const q = fold(search.value.trim());
    clear(list);
    const hits = unlocked.filter((p) => !q || fold(`${p.title} ${p.body_pt} ${p.example ?? ""} ${(p.vocab ?? []).map((v) => v.en + " " + v.pt).join(" ")}`).includes(q));
    for (const p of hits) list.append(h("button", { class: "manual-item", onclick: () => show(p) }, h("b", {}, p.title), h("span", { class: "muted" }, ` · Mundo ${p.world}`)));
    if (!unlocked.length) list.append(h("p", { class: "muted" }, "O Manual ainda está vazio. Cada missão terminada libera páginas novas."));
    else if (!hits.length) list.append(h("p", { class: "muted" }, "Nada encontrado com essa palavra."));
    const locked = pages.length - unlocked.length;
    if (locked > 0) list.append(h("p", { class: "muted" }, `🔒 ${locked} página(s) ainda bloqueada(s).`));
  };
  search.addEventListener("input", render);
  render();
  modal("📖 Manual do Entregador", () => {}, search, list, detail);
  setTimeout(() => search.focus(), 30);
}
