const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),http=require('node:http'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.cwd(),folder=path.join(root,'releases/bruce-drawings-20261209');
const hash=v=>crypto.createHash('sha256').update(v).digest('hex');
async function main(){
 const html=fs.readFileSync(path.join(root,'sites/43cedar/interactive_map/index.html'),'utf8');
 const data=JSON.parse(html.match(/<script id="appdata"[^>]*>([\s\S]*?)<\/script>/)[1]);
 const baseline=JSON.parse(fs.readFileSync(path.join(folder,'BASELINE_HASHES.json')));
 const records=data.photos.filter(p=>p.id.startsWith('BRUCE09-'));
 assert.equal(records.length,8);assert.equal(data.photos.length,(data.h02bResourceRelease?.records.length||0)+baseline.count+8+(data.woodSillTrimRelease?.records.length||0)+(data.upstairsUP01Release?.nativeIds?.length||0)+(data.upstairsUP01Release?.photorealIds?.length||0)+(data.openingCoordinationRelease?.workingNativeIds?.length||0)+(data.openingCoordinationRelease?.workingPhotorealIds?.length||0));
 assert.equal(new Set(data.photos.map(p=>p.id)).size,data.photos.length);
 const manifest=JSON.parse(fs.readFileSync(path.join(folder,'ASSET_MANIFEST.json')));
 for(const a of manifest.assets){const b=fs.readFileSync(path.join(root,a.path));assert.equal(b.length,a.bytes);assert.equal(hash(b),a.sha256);}
 assert.deepEqual(data.architecturalDrawingsRelease.printedSheets,['1','2','3','5','6']);
 const server=http.createServer((req,res)=>{let p=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://localhost').pathname));if(!p.startsWith(root+path.sep)){res.writeHead(403);return res.end();}if(fs.existsSync(p)&&fs.statSync(p).isDirectory())p=path.join(p,'index.html');if(!fs.existsSync(p)){res.writeHead(404);return res.end();}res.setHeader('Content-Type',({'.html':'text/html','.webp':'image/webp','.pdf':'application/pdf','.svg':'image/svg+xml','.jpg':'image/jpeg'})[path.extname(p)]||'application/octet-stream');fs.createReadStream(p).pipe(res);});
 await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
 const url=process.env.CEDAR_DRAWINGS_URL||'http://127.0.0.1:'+server.address().port+'/sites/43cedar/interactive_map/';
 const out=path.join(folder,'qa-output');fs.mkdirSync(out,{recursive:true});
 const browser=await chromium.launch({executablePath:process.env.CEDAR_BROWSER||'/usr/bin/chromium',headless:true});const checks=[];
 try{for(const width of[1440,390]){const page=await browser.newPage({viewport:{width,height:900}});const errors=[];page.on('pageerror',e=>errors.push(e.message));
  for(const[floor,count]of[['EXT',4],['F2',3],['F1',1]]){
   await page.goto(url+'?floor='+floor+'&stage=layout');
   const tiles=page.locator('#gallery .tile');await tiles.first().waitFor({state:'visible'});assert.equal(await tiles.count(),count);
   assert.equal(await page.locator('#catalogTitle').textContent(),'Architectural drawings');
   await tiles.locator('img').evaluateAll(async images=>{for(const image of images){image.loading='eager';await image.decode();if(image.naturalWidth!==3600)throw Error('Incorrect sheet resolution');}});
   const wanted=records.filter(p=>p.floor===floor);
   for(const record of wanted){
    await page.locator('[data-photo-id="'+record.id+'"]').click();
    await page.locator('#photoDialog').waitFor({state:'visible'});await page.locator('#photoImage').evaluate(im=>im.decode());
    const link=page.locator('#documentPhoto');assert(await link.isVisible());const href=await link.getAttribute('href');assert(href.endsWith('#page='+record.documentPage));
    const response=await page.request.get(new URL(href,url).href.split('#')[0]);assert.equal(response.status(),200);assert.equal(hash(await response.body()),data.architecturalDrawingsRelease.originalPdfSHA256);
    if(record===wanted[0])await page.screenshot({path:path.join(out,floor+'-'+width+'.png')});
    await page.keyboard.press('Escape');await page.locator('#photoDialog').waitFor({state:'hidden'});
   }
   assert(await page.locator('#documentCatalog').isVisible());
   assert((await page.locator('#documentCatalog').getAttribute('href')).includes('43_Cedar_Drafter_2026-12-09.pdf'));
   assert.deepEqual(errors,[]);checks.push({width,floor,count,allSheetsDecoded:true,allPdfLinksVerified:true});
  }
  await page.goto(url+'?floor=ADU&stage=layout');assert.equal(await page.locator('#gallery [data-photo-id^="BRUCE09-"]').count(),0);
  await page.goto(url+'?floor=F2&stage=render');assert.equal(await page.locator('#gallery [data-photo-id^="BRUCE09-"]').count(),0);
  await page.close();
 }}finally{await browser.close();server.close();}
 const report={passed:true,totalRecords:data.photos.length,drawings:8,pdfPages:5,assets:manifest.assets.length,checks};
 fs.writeFileSync(path.join(out,'BROWSER_QA.json'),JSON.stringify(report,null,2));console.log('DRAWINGS_QA '+JSON.stringify(report));
}
main().catch(e=>{console.error(e);process.exit(1)});
