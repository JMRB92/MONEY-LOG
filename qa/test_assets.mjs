import { readFileSync, existsSync } from 'node:fs';
import assert from 'node:assert/strict';
const read = file=>readFileSync(file, 'utf8');
const html=read('index.html'), app=read('app.js'), sw=read('sw.js');
const manifest=JSON.parse(read('manifest.webmanifest'));
for(const file of ['index.html','app.js','styles.css','sw.js','manifest.webmanifest','icon.svg','icon-180.png','icon-192.png','icon-512.png'])assert(existsSync(file),`Falta ${file}`);
assert(html.includes('v1.03') && app.includes("const VERSION = '1.03'"),'Versiones no coinciden');
assert(sw.includes('moneylog-v103-r2-scope'),'La caché no corresponde a la versión aislada de esta aplicación');
assert(html.includes('Content-Security-Policy'),'Falta CSP');
assert(!html.includes('Ediciones'),'El apartado Ediciones no debe volver');
assert(!html.includes('MONEY LOG PRO'),'El plan PRO debe permanecer oculto en UI');
const core=[...sw.match(/const CORE = (\[[^\]]+\]);/)||[]][1];
assert(core,'No existe precarga PWA');
for(const asset of [...core.matchAll(/'\.\/([^']+)'/g)].map(x=>x[1]))assert(existsSync(asset.split('?')[0]),`Precarga rota: ${asset}`);
for(const icon of manifest.icons){assert(existsSync(icon.src.replace(/^\.\//,'').split('?')[0]),`Icono ausente: ${icon.src}`)}
assert(/moneylog_v101/.test(app),'Debe conservarse la clave local histórica');
assert(/function validateBackup/.test(app),'Falta validar respaldo');
assert(/function dueOccurrences/.test(app),'Falta consultar vencimientos');
console.log('PASS: recursos, versión, PWA, migración y políticas básicas.');
