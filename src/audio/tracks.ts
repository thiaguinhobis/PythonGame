// Partituras das trilhas (AUDIO.md seção 2). Cada compasso tem 16 passos (semicolcheias), separados por espaço:
//   nota ("C5"), acorde ("C4+E4+G4"), "." = silêncio, "_" = segura a nota anterior.
//   Bateria: k = bumbo, s = caixa, h = chimbal, c = palmas.
// O tema do jogo (4 notas: 5-1-2-3 da escala, em Dó: G C D E) aparece em todas as faixas.

export type Inst = "lead" | "leadSaw" | "bass" | "pad" | "marimba" | "bell" | "arp" | "drums";
export interface Layer { inst: Inst; gain: number; bars: string[]; melody?: boolean }
export interface Track { bpm: number; layers: Layer[]; loop: boolean }

const hold = (tok: string, steps = 16) => [tok, ...Array(steps - 1).fill("_")].join(" ");
const eighths = (notes: string[]) => notes.flatMap((n) => [n, "."]).join(" ");
const rep = (s: string, n: number) => Array(n).fill(s);

const C = "C4+E4+G4", Am = "A3+C4+E4", F = "F3+A3+C4", G = "G3+B3+D4", Dm = "D4+F4+A4", E = "E3+G#3+B3";

export const TRACKS: Record<string, Track> = {
  // Tela de título: aventura, a nave partindo (100 BPM)
  title: {
    bpm: 100, loop: true, layers: [
      { inst: "lead", gain: 0.5, melody: true, bars: [
        "G4 _ C5 _ D5 _ E5 _ _ _ D5 _ C5 _ _ _",
        "E5 _ G5 _ A5 _ G5 _ E5 _ D5 _ _ _ . .",
        "F5 _ E5 _ D5 _ C5 _ A4 _ C5 _ D5 _ _ _",
        "G4 _ C5 _ D5 _ E5 _ G5 _ _ _ _ _ . ."] },
      { inst: "pad", gain: 0.35, bars: [hold(C), hold(Am), hold(F), hold(G)] },
      { inst: "bass", gain: 0.6, bars: [eighths(rep("C2", 8)), eighths(rep("A1", 8)), eighths(rep("F1", 8)), eighths(rep("G1", 8))] },
      { inst: "drums", gain: 0.4, melody: true, bars: rep("k . . . s . . . k . k . s . . h", 4) },
    ] },
  // Agência Central: escritório agitado e simpático, marimba (112 BPM)
  agency: {
    bpm: 112, loop: true, layers: [
      { inst: "marimba", gain: 0.55, melody: true, bars: [
        "G4 . C5 . D5 . E5 . . . C5 . G4 . E4 .",
        "F4 . A4 . C5 . A4 . F5 . E5 . C5 . A4 .",
        "G4 . B4 . D5 . G5 . F5 . D5 . B4 . G4 .",
        "G4 . C5 . D5 . E5 . G5 . E5 . C5 . . .",
        "A4 . C5 . E5 . C5 . A4 . E5 . D5 . C5 .",
        "F4 . A4 . C5 . F5 . E5 . C5 . A4 . F4 .",
        "D5 . F5 . A5 . F5 . G5 . F5 . D5 . B4 .",
        "C5 . E5 . G5 . E5 . C5 . . . . . . ."] },
      { inst: "pad", gain: 0.22, bars: [hold(C), hold(F), hold(G), hold(C), hold(Am), hold(F), hold(Dm), hold(C)] },
      { inst: "bass", gain: 0.6, bars: ["C2", "F1", "G1", "C2", "A1", "F1", "D2", "C2"].map((n) => {
        const up = n.replace(/\d/, (d) => String(Number(d) + 1));
        return `${n} . ${up} . ${n} . ${up} . ${n} . ${up} . ${n} . ${up} .`;
      }) },
      { inst: "drums", gain: 0.3, melody: true, bars: rep("k . h . c . h . k . h . c . h h", 8) },
    ] },
  // Mapa da Trama: espacial e contemplativo (80 BPM)
  trama_map: {
    bpm: 80, loop: true, layers: [
      { inst: "pad", gain: 0.4, bars: [hold(Am), hold(F), hold(C), hold(G)] },
      { inst: "arp", gain: 0.28, melody: true, bars: [
        eighths(["A3", "C4", "E4", "A4", "E4", "C4", "A3", "E4"]),
        eighths(["F3", "A3", "C4", "F4", "C4", "A3", "F3", "C4"]),
        eighths(["C4", "E4", "G4", "C5", "G4", "E4", "C4", "G4"]),
        eighths(["G3", "B3", "D4", "G4", "D4", "B3", "G3", "D4"])] },
      { inst: "bell", gain: 0.3, melody: true, bars: [
        "E5 . . . A5 . . . B5 . . . C6 . . .",
        ". . . . . . . . A5 . . . . . . .",
        "G5 . . . C6 . . . D6 . . . E6 . . .",
        ". . . . D6 . . . . . . . B5 . . ."] },
      { inst: "bass", gain: 0.45, bars: [hold("A1", 16), hold("F1", 16), hold("C2", 16), hold("G1", 16)] },
    ] },
  // Boss: ação (140 BPM, Lá menor); a bateria fica mais forte conforme o boss perde vida
  boss: {
    bpm: 140, loop: true, layers: [
      { inst: "leadSaw", gain: 0.38, melody: true, bars: [
        "E5 _ A5 _ B5 _ C6 _ B5 A5 G5 _ A5 _ _ _",
        "E5 _ A5 _ B5 _ C6 _ D6 _ C6 B5 C6 _ _ _",
        "F5 _ E5 _ D5 _ C5 _ D5 _ E5 _ F5 _ G5 _",
        "E5 _ G#5 _ B5 _ E6 _ D6 _ B5 _ G#5 _ _ _"] },
      { inst: "bass", gain: 0.65, bars: [
        "A1 A1 A2 A1 A1 A2 A1 A2 A1 A1 A2 A1 G1 G1 G2 G1",
        "A1 A1 A2 A1 A1 A2 A1 A2 F1 F1 F2 F1 G1 G1 G2 G1",
        "D2 D2 D3 D2 D2 D3 D2 D3 C2 C2 C3 C2 B1 B1 B2 B1",
        "E2 E2 E3 E2 E2 E3 E2 E3 E2 E2 E3 E2 E2 E2 E3 E2"] },
      { inst: "pad", gain: 0.2, bars: [hold(Am), hold(Am), hold(Dm), hold(E)] },
      { inst: "drums", gain: 0.5, melody: true, bars: rep("k h h h s h k h k h h h s h h h", 4) },
    ] },
  // Missão concluída: fanfarra curta (não repete)
  victory: {
    bpm: 132, loop: false, layers: [
      { inst: "lead", gain: 0.55, melody: true, bars: ["G4 C5 D5 E5 _ _ G5 _ _ _ C6 _ _ _ _ _", "E6 _ D6 _ C6 _ _ _ _ _ _ _ . . . ."] },
      { inst: "pad", gain: 0.35, bars: [hold(C, 10) + " " + hold("F3+A3+C4+F4", 6), hold("C4+E4+G4+C5")] },
      { inst: "bass", gain: 0.6, bars: ["C2 . . . . . C2 . . . F1 . . . . .", hold("C2")] },
      { inst: "drums", gain: 0.4, melody: true, bars: ["k . . . s . k . . . s . k s s s", "k . . . . . . . . . . . . . . ."] },
    ] },
};

/** Faixa de cada mundo enquanto as trilhas próprias não chegam (AUDIO.md seção 7: uma por mundo novo). */
export function worldTrack(world: number) {
  return world === 0 ? "agency" : "trama_map";
}
