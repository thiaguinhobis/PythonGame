// F10: resolve os quebra-cabeças de lógica nos testes e2e (usa a resposta certa do JSON da missão).
export async function solvePuzzle(page, p) {
  if (p.kind === "order") {
    await page.evaluate((items) => {
      for (const t of items) [...document.querySelectorAll(".pz-pool .pz-piece")].find((b) => b.textContent === t).click();
    }, p.items);
    await page.click(".pz-check");
  } else if (p.kind === "table") {
    const blanks = p.rows.flat().filter((c) => typeof c === "object");
    const cells = page.locator(".pz-cell");
    for (let i = 0; i < blanks.length; i++) {
      if (blanks[i].options) await cells.nth(i).selectOption(blanks[i].answer);
      else await cells.nth(i).fill(blanks[i].answer);
    }
    await page.click(".pz-check");
  } else if (p.kind === "flow" || p.kind === "choice") {
    await page.evaluate((a) => [...document.querySelectorAll(".pz-choice .btn.choice")].find((b) => b.textContent === a).click(), p.answer);
  } else if (p.kind === "lines") {
    await page.click(`.pz-line[data-line="${p.answer[0]}"]`);
  } else if (p.kind === "prompt") {
    const boxes = page.locator(".pz-part");
    for (let i = 0; i < p.parts.length; i++) if (p.parts[i].good) await boxes.nth(i).check();
    await page.click(".pz-check");
  } else if (p.kind === "ai") {
    await page.click(`.pz-ai[data-label="${p.answers.find((a) => a.ok).label}"] .pz-trust`);
  }
}
