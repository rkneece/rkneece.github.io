const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),http=require('node:http'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
async function main(){
 const root=process.cwd(),folder=path.join(root,'releases/opening-coordination-r01');
 const data=JSON.parse(fs.readFileSync('sites/43cedar/interactive_map/index.html','utf8').match(/<script id="appdata"[^>]*>([\s\S]*?)<\/script>/)[1]);
 const baseline=JSON.parse(fs.readFileSync(path.join(folder,'BASELINE_HASHES.json')));
 require('node:child_process').execFileSync('python',['releases/opening-coordination-r01/check-preservation.py'],{stdio:'inherit'});
 assert.equal(data.photos.length,(data.h02bResourceRelease?.records.length||0)+baseline.count+(data.woodSillTrimRelease?.records.length||0)+(data.upstairsUP01Release?.nativeIds?.length||0)+(data.upstairsUP01Release?.photorealIds?.length||0)+(data.openingCoordinationRelease.workingNativeIds?.length||0)+(data.openingCoordinationRelease.workingPhotorealIds?.length||0));assert.equal(new Set(data.photos.map(p=>p.id)).size,data.photos.length);
 const release=data.openingCoordinationRelease;
 assert.equal(release.rows.length,21);assert.equal(release.newNativeRenders,release.workingNativeIds?.length||0);assert.equal(release.newPhotoreals,release.workingPhotorealIds?.length||0);
 assert.match(release.rows.find(r=>r.id===(release.revision==='OC02'?'F1-DIN-W':'F1-DIN-S')).direction,/Big and bold/);
 assert.match(release.rows.find(r=>r.id==='F2-PLAN').direction,/TWO bathrooms/);
 const byId=new Map(data.photos.map(p=>[p.id,p]));
 for(const r of release.rows){assert.equal(r.geometryVerified,false);for(const id of r.sourceIds)assert(byId.has(id),id);}
 for(const n of data.floorProposalNotes.EXT)assert.equal(typeof n,'object');
 const manifest=JSON.parse(fs.readFileSync(path.join(folder,'ASSET_MANIFEST.json')));
 for(const a of manifest.assets)assert.equal(hash(fs.readFileSync(a.path)),a.sha256);
 const server=http.createServer((req,res)=>{let p=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://localhost').pathname));if(!p.startsWith(root+path.sep)){res.writeHead(403);return res.end();}if(fs.existsSync(p)&&fs.statSync(p).isDirectory())p=path.join(p,'index.html');if(!fs.existsSync(p)){res.writeHead(404);return res.end();}res.setHeader('Content-Type',({'.html':'text/html','.webp':'image/webp','.pdf':'application/pdf','.svg':'image/svg+xml','.jpg':'image/jpeg','.png':'image/png'})[path.extname(p)]||'application/octet-stream');fs.createReadStream(p).pipe(res);});
 await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
 const url=process.env.CEDAR_COORDINATION_URL||'http://127.0.0.1:'+server.address().port+'/sites/43cedar/interactive_map/';
 const out=path.join(folder,'qa-output');fs.mkdirSync(out,{recursive:true});
 const browser=await chromium.launch({executablePath:process.env.CEDAR_BROWSER||'/usr/bin/chromium',headless:true});const checks=[];
 try{for(const width of [1440,390]){const page=await browser.newPage({viewport:{width,height:900}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
  for(const floor of ['F1','F2','EXT']){
   await page.goto(url+'?floor='+floor+'&stage=layout');await page.locator('#openingCoordination').waitFor({state:'visible'});
   const wanted=release.rows.filter(r=>floor==='EXT'||r.floor===floor||r.floor==='EXT');
   assert.equal(await page.locator('.coord-table tbody tr').count(),wanted.length);
   assert((await page.locator('#openingCoordination').textContent()).includes('dimensions, structure and model integration pending'));
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'Page overflows horizontally');
   const source=page.locator('.coord-table button').first();await source.click();await page.locator('#photoDialog').waitFor({state:'visible'});
   await page.locator('#photoImage').evaluate(im=>im.decode());await page.keyboard.press('Escape');await page.locator('#photoDialog').waitFor({state:'hidden'});
   const href=await page.locator('#openingCoordination > a').getAttribute('href');const report=await page.request.get(new URL(href,url).href);assert.equal(report.status(),200);assert((await report.text()).includes('First-floor interiors'));
   await page.screenshot({path:path.join(out,floor+'-'+width+'.png'),fullPage:false});
   checks.push({width,floor,rows:wanted.length,sourcesOpen:true,reportLoads:true});
  }
  for(const stage of ['render','photoreal'])for(const floor of ['F1','F2']){
   await page.goto(url+'?floor='+floor+'&stage='+stage);assert(await page.locator('#openingCoordination').isVisible());assert((await page.locator('#openingCoordination').textContent()).includes(floor==='F2'&&data.upstairsUP01Release?'Current upstairs working studies · UP01':'have not yet been refreshed'));
  }
  for(const [floor,stage]of [['ADU','layout'],['F1','existing'],['F1','tests']]){await page.goto(url+'?floor='+floor+'&stage='+stage);assert(await page.locator('#openingCoordination').isHidden());}
  await page.goto(url+'?floor=F1&stage=render&photo=B05');await page.locator('#photoDialog').waitFor({state:'visible'});assert((await page.locator('#photoTitle').textContent()).includes('Dining'));
  assert.deepEqual(errors,[]);await page.close();
 }}finally{await browser.close();server.close();}
 const result={passed:true,recordsPreserved:data.photos.length,scheduleRows:release.rows.length,checks,newNative:release.newNativeRenders,newPhotoreal:release.newPhotoreals};fs.writeFileSync(path.join(out,'BROWSER_QA.json'),JSON.stringify(result,null,2));console.log('COORDINATION_QA '+JSON.stringify(result));
}
main().catch(e=>{console.error(e);process.exit(1)});
