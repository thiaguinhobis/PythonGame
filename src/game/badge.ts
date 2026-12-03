// Crachá do Correio (W0-03 e W0-04): as variáveis do jogador viram a aparência do entregador.
import type { Vars } from "../python/types";

export const COLOR_NAMES = ["teal", "orange", "red", "blue", "green", "purple", "pink", "yellow", "black", "white",
  "gray", "grey", "brown", "cyan", "magenta", "gold", "navy", "lime", "coral", "violet"];
export const BACKPACKS = ["classic", "sport", "vintage"];

/** Converte o repr do Python (vindo do painel de variáveis) num valor JS simples. */
function fromRepr(type: string, repr: string): unknown {
  if (type === "str") {
    const q = repr[0];
    if ((q === "'" || q === '"') && repr.endsWith(q)) return repr.slice(1, -1).replace(/\\(['"\\])/g, "$1");
    return repr;
  }
  if (type === "int" || type === "float") return Number(repr);
  if (type === "bool") return repr === "True";
  return undefined;
}

export interface BadgeLook { name?: string; height?: number; uniformColor?: string; hasCap?: boolean; backpackStyle?: string; warnings?: string[] }

export function appearanceFromVars(vars: Vars): BadgeLook {
  const v = new Map(vars.global.map(([n, t, r]) => [n, { t, val: fromRepr(t, r) }]));
  const look: BadgeLook = {};
  const warnings: string[] = [];
  const name = v.get("courier_name");
  if (name && name.t === "str" && String(name.val).trim()) look.name = String(name.val).slice(0, 24);
  const height = v.get("height");
  if (height && (height.t === "float" || height.t === "int")) {
    const hgt = height.val as number;
    if (hgt >= 1.2 && hgt <= 2.3) look.height = hgt;
    else warnings.push(`Altura ${hgt}? O crachá aceita de 1.2 a 2.3 metros.`);
  } else if (height?.t === "str") warnings.push("📦 O Pacote-Mímico espiou! height está entre aspas, então é texto (str). Altura é número: height = 1.78");
  const color = v.get("uniform_color");
  if (color?.t === "str") {
    const c = String(color.val).trim().toLowerCase();
    if (COLOR_NAMES.includes(c) || /^#[0-9a-f]{6}$/.test(c)) look.uniformColor = c;
    else warnings.push(`A máquina do crachá não conhece a cor "${color.val}". Tente "teal", "orange", "purple" ou um código como "#1abc9c".`);
  }
  const cap = v.get("has_cap");
  if (cap?.t === "bool") look.hasCap = cap.val as boolean;
  else if (cap?.t === "str") warnings.push("has_cap precisa ser True ou False, sem aspas (com T e F maiúsculos).");
  const pack = v.get("backpack_style");
  if (pack?.t === "str" && BACKPACKS.includes(String(pack.val))) look.backpackStyle = String(pack.val);
  const age = v.get("age");
  if (age?.t === "str") warnings.push(`📦 O Pacote-Mímico espiou a cena! age = ${JSON.stringify(age.val)} está entre aspas: é texto que parece número. Idade é int: age = ${age.val}`);
  if (warnings.length) look.warnings = warnings;
  return look;
}
