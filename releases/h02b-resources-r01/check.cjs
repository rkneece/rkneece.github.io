const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const folder=__dirname,root=path.resolve(folder,'../..'),site='sites/43cedar/interactive_map',m=require('./MANIFEST.json');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
async function main(){
 const out=path.join(folder,process.env.CEDAR_RESOURCE_URL?'live-output':'qa-output');fs.mkdirSync(out,{recursive:true});
 const server=http.createServer((req,res)=>{let p=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://localhost').pathname));if(!p.startsWith(root+path.sep)){res.writeHead(403);return res.end();}if(fs.existsSync(p)&&fs.statSync(p).isDirectory())p=path.join(p,'index.html');if(!fs.existsSync(p)){res.writeHead(404);return res.end();}res.setHeader('Content-Type',({'.html':'text/html','.png':'image/png','.webp':'image/webp','.pdf':'application/pdf'})[path.extname(p)]||'application/octet-stream');fs.createReadStream(p).pipe(res);});
 await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
 const base=process.env.CEDAR_RESOURCE_URL||'http://127.0.0.1:'+server.address().port+'/'+site+'/';
 const browser=await chromium.launch({executablePath:process.env.CEDAR_BROWSER||'/usr/bin/google-chrome'});const checks=[];
 try{
  const context=await browser.newContext();const request=context.request;
  const html=await(await request.get(base+'?h02b-check='+Date.now())).body();const local=fs.readFileSync(path.join(root,site,'index.html'));assert.equal(sha(html),sha(local),'Served HTML differs from candidate');
  for(const [p,v]of Object.entries(m.files)){const relative=p.replace(site+'/','');const response=await request.get(new URL(relative,base).href);assert(response.ok(),p);assert.equal(sha(await response.body()),v.sha256,p);}
  for(const [p,h]of Object.entries(m.reusedGraphics)){const response=await request.get(new URL(p,base).href);assert(response.ok());assert.equal(sha(await response.body()),h,p);}
  await context.close();
  for(const width of[1440,390]){
   const page=await browser.newPage({viewport:{width,height:900}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
   await page.goto(base+'?floor=F2&stage=resources&q=H02B-RES',{waitUntil:'networkidle'});
   const d=JSON.parse(await page.locator('#appdata').textContent());assert.equal(d.photos.length,841);assert.deepEqual(d.h02bResourceRelease.records,m.newIds);assert.equal(await page.locator('#gallery .tile').count(),8);assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   for(const id of m.newIds){
    await page.goto(base+'?floor=F2&stage=resources&q=H02B-RES&photo='+id,{waitUntil:'networkidle'});
    await page.locator('#photoDialog').waitFor({state:'visible'});await page.locator('#photoImage').evaluate(im=>im.decode());
    const row=m.records.find(r=>r.id===id);const link=page.locator('#documentPhoto');await link.waitFor({state:'visible'});
    const href=await link.getAttribute('href');const u=new URL(href,page.url());assert(u.pathname.endsWith('/'+row.documentUrl));assert.equal(u.hash,'#page='+row.documentPage);
    if(id==='H02B-RES-LAYOUT'||id==='H02B-RES-OVERHEAD'||id==='H02B-RES-WALL-1')await page.screenshot({path:path.join(out,id+'-'+width+'.png')});
    await page.keyboard.press('Escape');checks.push({width,id,pdf:row.documentUrl,page:row.documentPage,imageDecoded:true});
   }
   await page.goto(base+'?floor=F2&stage=resources&q=H02B-RES');await page.screenshot({path:path.join(out,'gallery-'+width+'.png'),fullPage:true});assert.deepEqual(errors,[]);await page.close();
  }
 }finally{await browser.close();server.close();}
 const report={passed:true,base,records:841,priorRetained:833,newResources:8,checks};fs.writeFileSync(path.join(out,'BROWSER_QA.json'),JSON.stringify(report,null,2));console.log('H02B_RESOURCE_QA '+JSON.stringify(report));
}
main().catch(e=>{console.error(e);process.exitCode=1});
