// Run with node site/tests/blood.mjs PUBLIC_BENCHMARKS_DIR [REPORT.json].
// BLOOD_URL can point at the deployed benchmarks directory instead.
// BLOOD_MODE=preview or BLOOD_MODE=ranked asserts the expected publication stage.
import assert from 'node:assert/strict';
import {readFile,writeFile} from 'node:fs/promises';
import {createServer} from 'node:http';
import path from 'node:path';

const {chromium}=await import(process.env.PLAYWRIGHT_MODULE??'playwright');
const root=path.resolve(process.argv[2]??'site/public'),output=process.argv[3];
const live=process.env.BLOOD_URL;
const server=createServer(async(req,res)=>{
  try{
    const name=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
    const file=path.resolve(root,'.'+(name==='/'?'/index.html':name));
    assert.ok(file.startsWith(root+path.sep));
    res.setHeader('Content-Type',({'.mjs':'text/javascript','.html':'text/html','.css':'text/css','.json':'application/json'})[path.extname(file)]??'text/plain');
    res.end(await readFile(file));
  }catch{res.writeHead(404).end();}
});
if(!live)await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const hero=new URL(live??`http://127.0.0.1:${server.address().port}/`);
hero.hash='s=2~5=4&m=blood';
const browser=await chromium.launch({headless:true,...(process.env.CHROME_BINARY?{executablePath:process.env.CHROME_BINARY}:{})});
const report={schema:'blood-browser.v1',status:'RUNNING',url:hero.href,cases:[],page_errors:[],benchmark_executions:0};
const benchmarks=['binarytrees','fannkuchredux','fasta','knucleotide','mandelbrot','nbody','pidigits','regexredux','revcomp','spectralnorm'];
const published=new Set(['binarytrees','fannkuchredux','mandelbrot','nbody','spectralnorm']);
const key=(b,variant)=>`${b}:blood-${b}-${variant}`;
const previewPrograms=benchmarks.flatMap(b=>[key(b,'compact'),key(b,'fast'),...(published.has(b)?[key(b,'author')]:[])]);
const tuned=['binarytrees','fannkuchredux','fasta','pidigits','spectralnorm'];
const programs=[...previewPrograms,...tuned.map(b=>key(b,'tuned'))];
const trialCount=program=>/-(fast|tuned)$/.test(program)?8:3;
const runs=programs.flatMap(p=>Array.from({length:trialCount(p)},(_,i)=>p+'#'+(i+1)));

async function inspect(page,selector,b,variant,preview=false){
  const program=key(b,variant);
  await page.locator(selector).first().click();
  await page.locator('#inspector[open] #source-code').waitFor({state:'visible'});
  assert.equal(await page.locator('#inspector-title').textContent(),'Blood');
  assert.equal(await page.locator('#detail-program').inputValue(),program);
  assert.equal(await page.locator('#detail-benchmark').inputValue(),b);
  assert.equal(await page.locator('#inspector .timings-table tbody tr').count(),preview?0:trialCount(program));
  if(preview){
    assert.equal(await page.locator('#inspector [data-compare-program], #detail-profile, #include-program').count(),0);
    assert.match(await page.locator('#inspector .validation-time').textContent(),/^[\d.]+ s$/);
    assert.match(await page.locator('#inspector-body').textContent(),/Full-input output check · Unranked/);
  }
  const source=new URL(`../../experiments/blood/0.0.19/${variant==='tuned'?'m3-v2/source/fast':'source/'+variant}/${b}.blood`,import.meta.url);
  assert.equal(await page.locator('#source-code').textContent(),await readFile(source,'utf8'),program+' source matches the archived candidate');
  if(!preview&&variant==='tuned'){
    const flags=page.locator('#reproduction-details .build-environment');
    await flags.first().waitFor({state:'attached'});
    assert.deepEqual(JSON.parse(await flags.first().textContent()),{BLOOD_CPU:'apple-m3'});
    assert.match(await page.locator('.source-authorship').textContent(),/Earlier suite source/);
  }
  if(preview&&variant==='fast'){
    // Switching benchmarks must still work without chart groups.
    await page.locator('#detail-benchmark').selectOption('nbody');
    await page.locator('#detail-program').selectOption(key('nbody','compact'));
    assert.equal(await page.locator('#detail-program').inputValue(),key('nbody','compact'));
    await page.evaluate(()=>window.benchmarkExplorer.getShareURL());
    await page.reload();
    await page.waitForFunction(()=>!!window.benchmarkExplorer);
    assert.equal(await page.locator('#inspector[open] #detail-program').inputValue(),key('nbody','compact'));
    assert.equal(await page.locator('#source-code').textContent(),await readFile(new URL('../../experiments/blood/0.0.19/source/compact/nbody.blood',import.meta.url),'utf8'));
  }
  await page.locator('#close-inspector').click();
}

try{
  for(const viewport of [{width:1440,height:1000},{width:390,height:844}]){
    const page=await browser.newPage({viewport});
    page.on('pageerror',error=>report.page_errors.push(error.message));
    await page.goto(hero.href);
    await page.waitForFunction(()=>!!window.benchmarkExplorer);
    const state=await page.evaluate(()=>window.benchmarkExplorer.getSelection());
    assert.equal(state.view,'language');
    assert.deepEqual(state.languageFocus.keys,['blood']);
    assert.deepEqual(state.benchmarks.sort(),benchmarks);
    assert.equal(await page.locator('#language-view-tab').textContent(),'Blood');
    assert.equal(await page.locator('#language-overview-title').textContent(),'Blood · language overview');
    const summary=await page.locator('#language-overview-summary').textContent();
    const mode=await page.locator('#language-results.source-preview').count()?'preview':'ranked';
    if(process.env.BLOOD_MODE)assert.equal(mode,process.env.BLOOD_MODE);
    const listed=await page.locator('#language-timings tbody [data-inspect-program]').evaluateAll(nodes=>nodes.map(n=>n.dataset.inspectProgram));
    assert.deepEqual(listed.sort(),(mode==='preview'?previewPrograms:programs).slice().sort());
    if(mode==='preview'){
      assert.match(summary,/10\/10 selected benchmarks · 25 programs · Unranked/);
      assert.match(summary,/battery/i);
      assert.equal(await page.locator('#language-controls .preview-language[data-open-language="blood"]').count(),1);
      assert.equal(await page.locator('#language-controls [data-language="blood"]').count(),0);
      for(const selector of ['.chart-card','#median-rankings','#language-comparisons','#overview-compare','#overview-comparison-language']){
        assert.equal(await page.locator(selector).isVisible(),false,selector);
      }
      assert.equal(await page.evaluate(()=>window.benchmarkExplorer.getSummary().some(e=>e.language==='blood')),false);
      const checks=await page.locator('#language-timings tbody tr').evaluateAll(rows=>rows.map(row=>({
        key:row.querySelector('button').dataset.inspectProgram,label:row.querySelector('button').textContent,
        source:row.querySelector('a')?.href,loc:Number(row.querySelector('.ratio').textContent),
        elapsed:row.querySelector('.validation-time').textContent
      })));
      assert.equal(checks.length,25);
      assert.equal(await page.locator('#language-timings tbody th[scope=rowgroup]').count(),10);
      const labels={author:'Authors’ version',compact:'Compact',fast:'Speed-oriented'};
      for(const check of checks){
        const [b,id]=check.key.split(':'),variant=id.split('-').pop();
        assert.equal(check.label,labels[variant]);
        assert.ok(check.source?.endsWith('/'+variant+'/'+b+'.blood'),check.key+' source');
        assert.ok(Number.isSafeInteger(check.loc)&&check.loc>0,check.key+' LOC');
        assert.ok(/^[\d.]+ s$/.test(check.elapsed)&&parseFloat(check.elapsed)>0,check.key+' check');
      }
      const inspected=[];
      for(const [b,variant] of [['nbody','author'],['pidigits','compact'],['fannkuchredux','fast']]){
        await inspect(page,`#language-timings [data-inspect-program="${key(b,variant)}"]`,b,variant,true);
        inspected.push(key(b,variant));
      }
      await page.locator('[data-view="data"]').click();
      await page.locator('#sample-data-empty').waitFor({state:'visible'});
      const data=await page.evaluate(()=>window.benchmarkExplorer.getSampleData());
      assert.deepEqual(data.filtered,[]);
      // Switching to a measured language restores all standard controls and columns.
      const rankedHero=new URL(hero);
      rankedHero.hash='s=2~5=4&m=mech';
      await page.goto(rankedHero.href);
      await page.waitForFunction(()=>window.benchmarkExplorer?.getSelection().languageFocus?.keys.includes('mech'));
      for(const selector of ['.chart-card','#median-rankings','#language-comparisons','#overview-compare']){
        assert.equal(await page.locator(selector).isVisible(),true,selector);
      }
      assert.equal(await page.locator('#language-timings thead th').count(),9);
      assert.equal(await page.locator('#overview-comparison-language option[value="blood"]').count(),0);
      report.cases.push({viewport,mode,summary,programs:listed.length,filtered:data.filtered.length,inspected});
      await page.close();
      continue;
    }
    assert.match(summary,/10\/10 selected benchmarks · 30 programs · 165 recorded runs\b/);
    await page.locator('#chart .endpoint[data-chart-language="blood"][data-program]').first().waitFor({state:'attached'});
    const points=await page.locator('#chart .endpoint[data-program][data-chart-language="blood"]:not(.overview-program-median)')
      .evaluateAll(nodes=>nodes.map(n=>({profile:n.dataset.profile,key:n.dataset.program})));
    await inspect(page,`#language-timings [data-inspect-program="${key('fasta','tuned')}"]`,'fasta','tuned');
    await inspect(page,`#language-timings [data-inspect-program="${key('nbody','author')}"]`,'nbody','author');
    await inspect(page,`#language-timings [data-inspect-program="${key('pidigits','compact')}"]`,'pidigits','compact');

    await page.locator('[data-view="data"]').click();
    await page.locator('#sample-data').waitFor({state:'visible'});
    // Reproduction records arrive in a second, lazy request and update every version cell.
    await page.locator('#sample-data-table tbody .sample-column-toolchain_version').filter({hasText:'0.0.19'}).first().waitFor();
    await page.locator('#sample-page-size').selectOption('250');
    await page.waitForFunction(n=>document.querySelectorAll('#sample-data-table tbody tr').length===n,runs.length);
    const rows=await page.locator('#sample-data-table tbody tr').evaluateAll(nodes=>nodes.map(row=>{
      const cell=field=>row.querySelector('.sample-column-'+field);
      const link=cell('implementation').querySelector('.sample-implementation');
      return {id:row.dataset.sampleId,key:link.dataset.sampleProgram,label:link.textContent,language:cell('language_label').textContent,
        version:cell('toolchain_version').textContent,seconds:Number(cell('seconds').querySelector('span').title),
        loc:Number(cell('loc').textContent),median:Number(cell('median_seconds').querySelector('span').title)};
    }));
    assert.deepEqual(rows.map(r=>r.id).sort(),runs.slice().sort());
    for(const row of rows){
      assert.equal(row.language,'Blood');
      assert.equal(row.label,row.key.split(':')[1]);
      assert.match(row.version,/\bv?0\.0\.19\b/i);
      assert.ok(row.seconds>0&&Number.isSafeInteger(row.loc)&&row.loc>0);
    }
    // Use all raw observations. A candidate's name does not determine its place on the chart.
    const candidates=programs.map(program=>{
      const samples=rows.filter(r=>r.key===program).sort((a,b)=>a.seconds-b.seconds);
      assert.equal(samples.length,trialCount(program));
      const mid=Math.floor(samples.length/2), median=(samples[mid].seconds+samples[Math.ceil(samples.length/2)-1].seconds)/2;
      assert.ok(samples.every(r=>r.median===median&&r.loc===samples[0].loc),program);
      return samples[1];
    });
    const endpoints={};
    for(const b of benchmarks){
      const group=candidates.filter(r=>r.key.startsWith(b+':'));
      const fast=group.slice().sort((a,b)=>a.median-b.median||a.loc-b.loc)[0];
      const small=group.slice().sort((a,b)=>a.loc-b.loc||a.median-b.median)[0];
      endpoints[b]={fast:fast.key,small:small.key};
      const plotted=points.filter(p=>p.key.startsWith(b+':'));
      assert.deepEqual(plotted.filter(p=>p.profile==='fast').map(p=>p.key),[fast.key]);
      assert.deepEqual(plotted.filter(p=>p.profile==='small').map(p=>p.key),fast.key===small.key?[]:[small.key]);
    }
    await page.locator('#select-filtered-samples').click();
    const data=await page.evaluate(()=>window.benchmarkExplorer.getSampleData());
    assert.deepEqual(data.filtered.sort(),runs.slice().sort());
    assert.deepEqual(data.selected.sort(),runs.slice().sort());
    await inspect(page,`#sample-data-table .sample-implementation[data-sample-program="${key('fannkuchredux','fast')}"]`,'fannkuchredux','fast');
    report.cases.push({viewport,mode,summary,programs:listed.length,filtered:data.filtered.length,selected:data.selected.length,endpoints,
      inspected:[key('fasta','tuned'),key('nbody','author'),key('pidigits','compact'),key('fannkuchredux','fast')]});
    await page.close();
  }
  assert.deepEqual(report.page_errors,[]);
  report.status='PASSED';
}catch(error){report.status='FAILED';report.failure=String(error);throw error;}
finally{
  await browser.close();
  if(!live)await new Promise(resolve=>server.close(resolve));
  if(output)await writeFile(output,JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({status:report.status,cases:report.cases.length,page_errors:report.page_errors}));
}
