const { writeFileSync, mkdirSync } = require("fs");
const { dirname, resolve } = require("path");

const mod = require("../config/settings");
const settings = (mod && (mod.default ?? mod));

if (!settings) {
  throw new Error("Não foi possível carregar ../config/settings. Confirme se config/settings.ts existe e exporta o objeto padrão.");
}

const outPath = resolve(process.cwd(), "config", "settings.json");
mkdirSync(dirname(outPath), { recursive: true });

const json = JSON.stringify(settings, null, 2);
writeFileSync(outPath, json, "utf-8");

console.log("[build-config] settings.json gerado em", outPath);
