const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),http=require('node:http'),crypto=require('node:crypto');
const {chromium}=require('playwright');const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
async function main(){
 const root=process.cwd(),rel=path.join(root,'releases/opening-coordination-r02');
 const data=JSON.parse(fs.readFileSync('sites/43cedar/interactive_map/index.html','utf8').match(/<script id="appdata"[^>]*>([\s\S]*?)<\/script>/)[1]);
 const manifest=JSON.parse(fs.readFileSync(path.join(rel,'ASSET_MANIFEST.json'))),views=JSON.parse(fs.readFileSync(path.join(rel,'REVIEWED_VIEWS.json'))),r=data.openingCoordinationRelease;
 assert.equal(r.revision,'OC02');assert.equal(r.newNativeRenders,views.length);assert.equal(r.newPhotoreals,2);const up01=data.upstairsUP01Release;const extra=up01?[...up01.nativeIds,...up01.photorealIds]:[];assert.equal(extra.length,up01?(data.upstairsUP02Release?40:38):0);assert.equal(data.photos.length,781+views.length+extra.length+(data.woodSillTrimRelease?.records.length||0)+(data.h02bResourceRelease?.records.length||0));
 const rows=new Map(r.rows.map(x=>[x.id,x]));for(const [key,val]of Object.entries({widthInches:108,heightInches:72,sillAFFInches:12,headAFFInches:84}))assert.equal(rows.get('F1-DIN-W')[key],val);
 for(const id of ['F1-B1-N','F1-B2-N']){assert.equal(rows.get(id).heightInches,54);assert.equal(rows.get(id).sillAFFInches,30);assert.equal(rows.get(id).headAFFInches,84);}
 assert.match(rows.get('F1-LIV-S').status,/WORK IN PROGRESS/);assert.match(rows.get('F1-PORCH-W').direction,/larger open deck/);assert.match(rows.get('F2-ROOF-D').pending,/10.2in/);
 for(const a of manifest.assets)assert.equal(hash(fs.readFileSync(a.path)),a.sha256,a.path);
 for(const v of views){const p=data.photos.find(p=>p.id===v.id);assert.equal(p.stage,'Proposed - Tests');assert.equal(p.confirmed,false);assert(r.sourceScenes.includes(p.sourceSceneSHA256));assert.equal(p.qaStatus,'REVIEWED_WORKING_STUDY');const provenance=JSON.parse(fs.readFileSync('sites/43cedar/interactive_map/assets/opening-coordination-r02/'+v.nativeId+'.json'));assert(r.sourceScenes.includes(provenance.source_scene_sha256));assert.equal(provenance.sha256,v.sha256);assert.equal(provenance.cutaway,v.nativeId==='F2-PLAN');}
 const server=http.createServer((req,res)=>{let p=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://localhost').pathname));if(!p.startsWith(root+path.sep)){res.writeHead(403);return res.end();}if(fs.existsSync(p)&&fs.statSync(p).isDirectory())p=path.join(p,'index.html');if(!fs.existsSync(p)){res.writeHead(404);return res.end();}res.setHeader('Content-Type',({'.html':'text/html','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.pdf':'application/pdf','.svg':'image/svg+xml'})[path.extname(p)]||'application/octet-stream');fs.createReadStream(p).pipe(res);});
 await new Promise(ok=>server.listen(0,'127.0.0.1',ok));const url=process.env.CEDAR_COORDINATION_URL||'http://127.0.0.1:'+server.address().port+'/sites/43cedar/interactive_map/';
 const out=path.join(rel,'qa-output');fs.mkdirSync(out,{recursive:true});const browser=await chromium.launch({executablePath:process.env.CEDAR_BROWSER||'/usr/bin/chromium',headless:true});const checks=[];
 try{for(const width of [1440,390]){const page=await browser.newPage({viewport:{width,height:900}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
  for(const floor of ['F1','F2']){
   await page.goto(url+'?floor='+floor+'&stage=tests');for(const v of views.filter(v=>v.floor===floor)){
    await page.goto(url+'?floor='+floor+'&stage=tests&photo='+v.id);await page.locator('#photoDialog').waitFor({state:'visible'});await page.locator('#photoImage').evaluate(im=>im.decode());const dim=await page.locator('#photoImage').evaluate(im=>({w:im.naturalWidth,h:im.naturalHeight}));assert.equal(dim.w,900);assert.equal(dim.h,v.nativeId==='F2-PLAN'?800:650);assert((await page.locator('#photoTitle').textContent()).includes(v.title));await page.keyboard.press('Escape');
   }
   await page.goto(url+'?floor='+floor+'&stage=layout');assert(await page.locator('#openingCoordination').isVisible());assert((await page.locator('#openingCoordination').textContent()).includes('OC02'));assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));await page.screenshot({path:path.join(out,floor+'-'+width+'.png')});checks.push({floor,width,viewsDecoded:views.filter(v=>v.floor===floor).length});
  }
  for(const id of r.workingPhotorealIds){const p=data.photos.find(p=>p.id===id);assert.equal(p.confirmed,false);await page.goto(url+'?floor='+p.floor+'&stage=tests&photo='+id);await page.locator('#photoDialog').waitFor({state:'visible'});await page.locator('#photoImage').evaluate(im=>im.decode());assert(await page.locator('#photoImage').evaluate(im=>im.naturalWidth>900));await page.keyboard.press('Escape');}
  await page.goto(url+'?floor=F2&stage=tests&q=OC02');assert.equal(await page.locator('#gallery .tile').count(),views.filter(v=>v.floor==='F2').length+1);assert.equal(await page.locator('#q').inputValue(),'OC02');
  assert.deepEqual(errors,[]);await page.close();
 }}finally{await browser.close();server.close();}
 const report={passed:true,priorRecordsRetained:779,workingNativeViews:views.length,photoreals:2,checks};fs.writeFileSync(path.join(out,'BROWSER_QA.json'),JSON.stringify(report,null,2));console.log('OC02_QA '+JSON.stringify(report));
}main().catch(e=>{console.error(e);process.exit(1)});

