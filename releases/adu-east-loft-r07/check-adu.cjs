const assert=require('node:assert/strict');
const fs=require('node:fs');const fsp=fs.promises;const path=require('node:path');const http=require('node:http');const crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.cwd(),folder=path.join(root,'releases/adu-east-loft-r07');
const manifest=JSON.parse(fs.readFileSync(path.join(folder,'ASSET_MANIFEST.json')));
const output=process.env.ADU_QA_OUTPUT||path.join(folder,'qa-output');fs.mkdirSync(output,{recursive:true});
async function main(){
 for(const a of [...manifest.assets,...JSON.parse(fs.readFileSync("releases/adu-pdf-r08/ASSET_MANIFEST.json")).assets]){const d=fs.readFileSync(path.join(root,a.path));assert.equal(d.length,a.bytes);assert.equal(crypto.createHash('sha256').update(d).digest('hex'),a.sha256);}
 const server=http.createServer((req,res)=>{const u=new URL(req.url,'http://localhost');let p=path.resolve(root,'.'+decodeURIComponent(u.pathname));if(!p.startsWith(root+path.sep)){res.writeHead(403);res.end();return;}if(fs.existsSync(p)&&fs.statSync(p).isDirectory())p=path.join(p,'index.html');if(!fs.existsSync(p)){res.writeHead(404);res.end();return;}res.setHeader('Content-Type',({'.html':'text/html','.webp':'image/webp','.pdf':'application/pdf','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg'})[path.extname(p)]||'application/octet-stream');res.setHeader('Content-Length',fs.statSync(p).size);fs.createReadStream(p).pipe(res);});
 await new Promise(ok=>server.listen(0,'127.0.0.1',ok));const origin='http://127.0.0.1:'+server.address().port;const url=origin+'/sites/43cedar/interactive_map/';
 const browser=await chromium.launch({executablePath:process.env.CEDAR_BROWSER||'/usr/bin/chromium',headless:true});const report=[];
 try{for(const width of[1440,390]){const page=await browser.newPage({viewport:{width,height:900}});const errors=[];page.on('pageerror',e=>errors.push(e.message));let data;
  for(const[stage,count]of[['render',14],['photoreal',10],['tests',155],['resources',5]]){
   await page.goto(url+'?floor=ADU&stage='+stage);await page.locator('#gallery .tile').first().waitFor({state:'visible'});assert.equal(await page.locator('#gallery .tile').count(),count,stage+' count');
   data=JSON.parse(await page.locator('#appdata').textContent());assert(data.photos.length>=729); // Other floors may add records without changing ADU counts.
   const decode=await page.locator('#gallery .tile img').evaluateAll(async images=>{for(const im of images){im.loading='eager';await im.decode();if(!im.naturalWidth)throw Error('Undecoded image '+im.src);}return images.length;});assert.equal(decode,count);
   if(stage==='photoreal'){
    const selected=data.photos.filter(p=>p.floor==='ADU'&&p.stage==='Proposed · Photoreal');assert.equal(selected.length,10);const retained=selected.find(p=>p.id==='ADU07-P10');assert.equal(retained.retainedFromRevision,'R02');assert.equal(retained.sourceRenderId,undefined);assert(selected.filter(p=>p.id!=='ADU07-P10').every(p=>p.sourceRenderIds?.length));for(const p of selected)for(const id of p.sourceRenderIds||[])assert(data.photos.some(q=>q.id===id&&q.type==='blender'&&q.stage==='Proposed · Render'));
    await page.locator('[data-photo-id="ADU07-P04"]').click();await page.locator('#photoDialog').waitFor({state:'visible'});await page.locator('#photoImage').evaluate(im=>im.decode());await page.locator('#sourcePhoto').click();assert((await page.locator('#photoKicker').textContent()).includes('ADU07-B'));assert(await page.locator('#returnPhoto').isVisible());
    await page.screenshot({path:path.join(output,'murphy-source-'+width+'.png'),fullPage:false});
   }
   if(stage==='tests'){
    const old=data.photos.filter(p=>p.floor==='ADU'&&p.stage==='Proposed - Tests');assert.equal(old.length,155);assert(old.every(p=>p.approval==='HISTORICAL TEST / NOT CURRENT'));assert(old.some(p=>p.designVersion.startsWith('Layout A')));assert(old.some(p=>p.designVersion.startsWith('Layout I')));assert(old.some(p=>p.designVersion.includes('J R01')));assert(old.some(p=>p.designVersion.includes('J R02')));assert(old.some(p=>p.designVersion.includes('R06')));
   }
   if(stage==='resources'){
    assert.equal(data.aduContractorPDFRelease.pages,23);assert.equal(data.aduContractorPDFRelease.newConstructionSheets,6);for(const p of data.photos.filter(p=>p.floor==='ADU'&&p.stage==='Proposed · Resources')){assert(p.documentUrl.includes('R08.pdf'));assert(p.notes.includes('EP-1'));assert(p.notes.includes('W04'));assert(p.looking.includes('R08')||p.looking.includes('Furniture-free')||p.looking.includes('Kitchenette')||p.looking.includes('Bathroom')||p.looking.includes('East loft'));}
    const link=page.locator('#documentCatalog');assert(await link.isVisible());const href=await link.getAttribute('href');assert(href.includes('43_Cedar_ADU_Contractor_Instructions_R08.pdf'));
    const response=await page.request.get(new URL(href,url).href.split('#')[0]);assert.equal(response.status(),200);assert(response.headers()['content-type'].includes('application/pdf'));const bytes=await response.body();assert(bytes.subarray(0,5).toString()==='%PDF-');
    await page.locator('[data-photo-id="ADU07-RES01"]').click();assert(await page.locator('#documentPhoto').isVisible());await page.screenshot({path:path.join(output,'resources-'+width+'.png'),fullPage:false});
   }
   assert.deepEqual(errors,[],stage+' runtime errors');report.push({width,stage,count,decoded:decode,passed:true});
  }
  await page.goto(url+'?floor=ADU&stage=existing');const existing=data.photos.filter(p=>p.floor==='ADU'&&p.stage==='Existing');assert.equal(await page.locator('#gallery .tile').count(),existing.length);assert(existing.length>0);assert.deepEqual(errors,[]);await page.close();
 }}finally{await browser.close();server.close();}
 const result={passed:true,assets_verified:manifest.assets.length,records:JSON.parse(fs.readFileSync(path.join(root,'sites/43cedar/interactive_map/index.html'),'utf8').match(/<script[^>]*id="appdata"[^>]*>([\s\S]*?)<\/script>/)[1]).photos.length,historical_tests:155,current_native:14,current_photoreal:10,current_resources:5,checks:report};fs.writeFileSync(path.join(output,'BROWSER_QA.json'),JSON.stringify(result,null,2));console.log('ADU_BROWSER_QA '+JSON.stringify(result));
}
main().catch(e=>{console.error(e);process.exit(1);});
