const { chromium } = require('playwright');
(async () => {
  const [file, prefix, ...pages] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({viewport:{width:840,height:1100}});
  const fs=require('fs');
  let html=fs.readFileSync(file,'utf8').replace(/content-visibility:auto;/g,'');
  const ff=fs.readFileSync('measure_tmp.html','utf8').match(/<style>[\s\S]*?<\/style>/)[0];
  html=html.replace('<head>','<head>'+ff);
  fs.writeFileSync('shot_tmp.html',html);
  await p.goto('file://'+process.cwd()+'/shot_tmp.html',{timeout:300000});
  const handles = await p.$$('div[style*="height:792pt"][style*="width:612pt"]');
  for (const n of pages) { await handles[+n].screenshot({path:`${prefix}_${n}.png`}); }
  await b.close();
})();
