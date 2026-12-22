// UP01 candidate and live browser verification.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),http=require('node:http'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
async function main(){
 const root=process.cwd(),rel=path.join(root,'releases/up01-upstairs'),html=fs.readFileSync('sites/43cedar/interactive_map/index.html','utf8');
 const data=JSON.parse(html.match(/<script id="appdata"[^>]*>([\s\S]*?)<\/script>/)[1]),m=JSON.parse(fs.readFileSync(path.join(rel,'ASSET_MANIFEST.json'))),r=data.upstairsUP01Release;
 assert.equal(data.photos.length,829);assert.equal(r.nativeIds.length,19);assert.equal(r.photorealIds.length,19);assert.equal(m.assets.length,38);assert.equal(r.floorHeightMeasured,false);assert.equal(r.exteriorRefreshIncluded,false);
 const ids=[...r.nativeIds,...r.photorealIds];assert.equal(new Set(ids).size,38);assert.equal(data.photos.filter(p=>!ids.includes(p.id)).length,791);
 for(const a of m.assets){assert.equal(hash(fs.readFileSync(a.path)),a.sha256,a.path);const p=data.photos.find(x=>x.id===a.id);assert(p);assert.equal(p.floor,'F2');assert.equal(p.imageSHA256,a.sha256);assert.equal(p.confirmed,false);assert.match(p.notes,/103.75in/);assert.match(p.notes,/Phillip/);assert.equal(p.stage,p.type==='blender'?'Proposed · Render':'Proposed · Photoreal');assert.equal((p.type==='blender'?data.blenderImages:data.photorealImages)[p.imageId],a.path.replace('sites/43cedar/interactive_map/',''));if(p.type==='photoreal'){assert(r.nativeIds.includes(p.sourceNativeId));assert.equal(p.sourceRenderId,p.sourceNativeId);}}
 assert.equal(m.assets.filter(x=>x.method==='native_cycles').length,3);assert.equal(m.assets.filter(x=>x.key==='OVERHEAD').length,2);for(const k of ['CUT-SE','CUT-NE','CUT-SW'])assert.equal(m.assets.filter(x=>x.key===k).length,2);
 const server=http.createServer((req,res)=>{let p=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://localhost').pathname));if(!p.startsWith(root+path.sep)){res.writeHead(403);return res.end();}if(fs.existsSync(p)&&fs.statSync(p).isDirectory())p=path.join(p,'index.html');if(!fs.existsSync(p)){res.writeHead(404);return res.end();}res.setHeader('Content-Type',({'.html':'text/html','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.svg':'image/svg+xml'})[path.extname(p)]||'application/octet-stream');fs.createReadStream(p).pipe(res);});
 await new Promise(ok=>server.listen(0,'127.0.0.1',ok));const url=process.env.CEDAR_UP01_URL||'http://127.0.0.1:'+server.address().port+'/sites/43cedar/interactive_map/';const out=path.join(rel,'qa-output');fs.mkdirSync(out,{recursive:true});const browser=await chromium.launch({executablePath:process.env.CEDAR_BROWSER||'/usr/bin/chromium',headless:true});const checks=[];
 try{for(const width of [1440,390]){const page=await browser.newPage({viewport:{width,height:900}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
  for(const stage of ['render','photoreal']){const list=stage==='render'?r.nativeIds:r.photorealIds;
   await page.goto(url+'?floor=F2&stage='+stage+'&q=UP01');assert.equal(await page.locator('#gallery .tile').count(),19);assert.equal(await page.locator('#q').inputValue(),'UP01');assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   for(const id of list){await page.goto(url+'?floor=F2&stage='+stage+'&q=UP01&photo='+id);await page.locator('#photoDialog').waitFor({state:'visible'});await page.locator('#photoImage').evaluate(im=>im.decode());assert(await page.locator('#photoImage').evaluate(im=>im.naturalWidth>=900));assert((await page.locator('#photoTitle').textContent()).length>4);
    if(stage==='photoreal'){await page.locator('#sourcePhoto').click();await page.locator('#photoImage').evaluate(im=>im.decode());assert((await page.locator('#photoKicker').textContent()).startsWith(id.replace('UP01-P-','UP01-R-')));await page.locator('#returnPhoto').click();assert((await page.locator('#photoKicker').textContent()).startsWith(id));}
    await page.keyboard.press('Escape');}
   await page.goto(url+'?floor=F2&stage='+stage+'&q=UP01');await page.screenshot({path:path.join(out,stage+'-'+width+'.png')});checks.push({width,stage,decoded:19,sourceComparison:stage==='photoreal'?19:0});
  }
  await page.goto(url+'?floor=F2&stage=render&q=UP01&photo=UP01-R-OVERHEAD');await page.locator('#photoDialog').waitFor({state:'visible'});await page.locator('#photoImage').evaluate(im=>im.decode());await page.locator('#photoZoomIn').click();await page.locator('#photoFit').click();await page.keyboard.press('Escape');
  await page.goto(url+'?floor=F2&stage=render&q=UP01');await page.locator('#mapMode').click();assert(await page.locator('#pins .pin').count()>0);assert.deepEqual(errors,[]);await page.close();
 }}finally{await browser.close();server.close();}
 const report={passed:true,url,records:829,priorRetained:791,native:19,photoreal:19,checks};fs.writeFileSync(path.join(out,'BROWSER_QA.json'),JSON.stringify(report,null,2));console.log('UP01_QA '+JSON.stringify(report));
}main().catch(e=>{console.error(e);process.exit(1)});
