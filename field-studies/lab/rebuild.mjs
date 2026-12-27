// From the field-studies directory after npm ci --prefix tools --ignore-scripts
import {build} from '../tools/node_modules/esbuild/lib/main.js';
import {writeFileSync,readFileSync} from 'node:fs';
const opts={entryPoints:['lab/app.mjs'],bundle:true,platform:'browser',format:'iife',legalComments:'none',minify:true,write:false};
const js=(await build(opts)).outputFiles[0].text;
if (/<\/script/i.test(js))throw Error('Unexpected closing script in browser bundle');
const html=readFileSync('lab/shell.html','utf8').replace('@@BUNDLE@@',()=>js);
writeFileSync('index.html',html);
