const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport:{width:1000,height:1000}});
  const fs=require('fs');
  const ff=`<style>
@font-face{font-family:'Georgia';src:url(fonts/gel-n.woff2);font-weight:100 900;font-style:normal;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:'Georgia';src:url(fonts/gel-n-ext.woff2);font-weight:100 900;font-style:normal;unicode-range:U+0100-02AF,U+1E00-1EFF,U+2020,U+20A0-20AB,U+20AD-20CF,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:'Georgia';src:url(fonts/gel-i.woff2);font-weight:100 900;font-style:italic;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:'Georgia';src:url(fonts/gel-i-ext.woff2);font-weight:100 900;font-style:italic;unicode-range:U+0100-02AF,U+1E00-1EFF,U+2020,U+20A0-20AB,U+20AD-20CF,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:'Helvetica';src:local('Liberation Sans');font-weight:400}
@font-face{font-family:'Helvetica';src:local('Liberation Sans Bold');font-weight:700}
@font-face{font-family:'Times New Roman';src:local('Liberation Serif');font-weight:400}
@font-face{font-family:'Times New Roman';src:local('Liberation Serif Bold');font-weight:700}
</style>`;
  let html=fs.readFileSync(process.argv[2]||'clean.html','utf8').replace(/content-visibility:auto;/g,'').replace('<head>','<head>'+ff);
  fs.writeFileSync('measure_tmp.html',html);
  await p.goto('file://'+process.cwd()+'/measure_tmp.html',{timeout:300000});
  await p.evaluate(()=>document.fonts.ready);
  const res = await p.evaluate(()=>{
    const out={};
    for (const f of document.querySelectorAll('font[data-r]')) {
      let pg=f.parentElement; while(pg && !(pg.style && pg.style.height==='792pt')) pg=pg.parentElement;
      const r=f.getBoundingClientRect(); const pr=pg?pg.getBoundingClientRect():{left:0,top:0};
      out[f.dataset.r]=[+(r.left-pr.left).toFixed(2),+(r.top-pr.top).toFixed(2),+r.width.toFixed(2),+r.height.toFixed(2)];
    }
    return out;});
  fs.writeFileSync(process.argv[3]||'measure.json',JSON.stringify(res));
  console.log(Object.keys(res).length);
  await b.close();
})();
