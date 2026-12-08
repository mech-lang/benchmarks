import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {readFile,writeFile} from 'node:fs/promises';
import path from 'node:path';
const {chromium}=await import(process.env.PLAYWRIGHT_MODULE??'playwright');
const root=path.resolve(process.argv[2]??'site/public'),output=process.argv[3];
const live=process.env.HOVER_LAYOUT_URL;
const server=createServer(async(req,res)=>{
  try{
    const name=new URL(req.url,'http://localhost').pathname;
    const file=path.resolve(root,'.'+(name==='/'?'/index.html':name));
    assert.ok(file.startsWith(root+path.sep));
    res.setHeader('Content-Type',({'.mjs':'text/javascript','.html':'text/html','.css':'text/css','.json':'application/json'})[path.extname(file)]??'text/plain');
    res.end(await readFile(file));
  }catch{res.writeHead(404).end();}
});
if(!live)await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const base=live??`http://127.0.0.1:${server.address().port}/`;
const browser=await chromium.launch({headless:true,...(process.env.CHROME_BINARY?{executablePath:process.env.CHROME_BINARY}:{})});
const report={schema:'benchmark-hover-layout.v1',status:'RUNNING',url:base,cases:[],page_errors:[],benchmark_executions:0};
const next=page=>page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
try{
  for(const width of [1440,900,390])for(const scope of ['lua,luau','lua,luajit,lua-clx,luau,luau-jit']){
    const page=await browser.newPage({viewport:{width,height:1000}});
    page.on('pageerror',error=>report.page_errors.push(error.message));
    await page.mouse.move(0,0);
    await page.goto(base+'#v=1&languages='+encodeURIComponent(scope));
    await page.waitForFunction(()=>window.benchmarkExplorer);
    await next(page);
    // This scroll position exposes the changing readout as an anchor candidate.
    // Centering only the chart would miss the native scrolling feedback loop.
    await page.evaluate(()=>scrollTo(0,scrollY+document.querySelector('.chart-hover-details').getBoundingClientRect().top));
    await page.waitForTimeout(150);
    const median=page.locator('#chart [data-profile-median][data-chart-language="lua"][data-profile="fast"]').first();
    const box=await median.boundingBox();assert.ok(box);
    const position={x:box.x+box.width/2,y:box.y+box.height/2};
    const before=await page.evaluate(()=>{
      window.hoverGeometry=()=>{
        const box=selector=>{const b=document.querySelector(selector).getBoundingClientRect();return {top:b.top,height:b.height,width:b.width}};
        return {scrollY,chart:box('#chart'),readout:box('.chart-hover-details'),text:box('#hover-details'),
          language:document.querySelector('#chart').dataset.highlightLanguage??null,
          description:document.querySelector('#hover-details').textContent};
      };
      window.hoverFrames=[];let frames=0;
      const record=()=>{hoverFrames.push(hoverGeometry());if(++frames<30)requestAnimationFrame(record);};
      requestAnimationFrame(record);return hoverGeometry();
    });
    // Real native hit testing, with the pointer held still after entry.
    await page.mouse.move(position.x,position.y);
    await page.waitForFunction(()=>hoverFrames.length===30);
    const frames=await page.evaluate(()=>hoverFrames);
    const active=frames.filter(frame=>frame.language);
    const hovered=frames.at(-1);
    await page.mouse.move(0,0);await next(page);
    const after=await page.evaluate(()=>hoverGeometry());
    const row={width,languages:scope.split(','),pointer:position,before,frames,after,
      scroll_delta:Math.max(...frames.map(frame=>Math.abs(frame.scrollY-before.scrollY))),
      chart_top_delta:Math.max(...frames.map(frame=>Math.abs(frame.chart.top-before.chart.top)))};
    report.cases.push(row);
    assert.ok(active.length,'Native pointer activates a language');
    assert.ok(active.some(frame=>frame.description!==before.description),'Readout changes while hovering');
    assert.ok(row.scroll_delta<=1,'Hover must not scroll the document');
    assert.ok(row.chart_top_delta<=1,'Chart must not move beneath a stationary pointer');
    assert.ok(frames.every(frame=>Math.abs(frame.readout.top-before.readout.top)<=1&&Math.abs(frame.readout.height-before.readout.height)<=1),'Readout slot stays fixed');
    assert.ok(hovered.language,'Stationary pointer retains hover');
    assert.equal(new Set(active.map(frame=>frame.language)).size,1,'Stationary pointer cannot alternate language highlights');
    assert.ok(Math.abs(after.scrollY-before.scrollY)<=1&&Math.abs(after.chart.top-before.chart.top)<=1,'Leaving hover also preserves the viewport');
    assert.equal(after.language,null);
    await page.close();
  }
  assert.deepEqual(report.page_errors,[]);report.status='PASSED';
}catch(error){report.status='FAILED';report.failure=String(error);throw error;}
finally{
  if(output)await writeFile(output,JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({status:report.status,cases:report.cases.length,maximum_scroll_delta:Math.max(0,...report.cases.map(row=>row.scroll_delta)),maximum_chart_delta:Math.max(0,...report.cases.map(row=>row.chart_top_delta)),page_errors:report.page_errors}));
  await browser.close();if(!live)await new Promise(resolve=>server.close(resolve));
}
