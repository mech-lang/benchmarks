import {comparison,languageRelativeComparisons,same,chartDomain,comparisonMetrics,languagesByYear,globalStatistics,languageFamilies,median,releaseYearsInWindow,clampReleaseWindow,decadeWindow,medianRankings,timingOwner,observationSummary,recordedSamplePoints,sampleDensityPoints,densityGrid,layerPresentation,chartLayerState,summaryNumber,eligibleForChart} from './math.mjs?v=20261013-combined2';
import {traitDimensions,languageTraits,emptyTraitFilters,matchesTraits,filterLanguageKeys} from './traits.mjs?v=20261013-combined2';
import {benchmarkDimensions,benchmarkTraits,emptyBenchmarkFilters,matchesBenchmark,filterBenchmarkKeys} from './benchmark_traits.mjs';
import {renderRankingCharts} from './rankings.mjs?v=20261013-combined2';
import {axisData,projectProgram,hasFormattedLOC,formattedText,formattedValue,sourceMetricDefinitions,sourceMetricKeys,isSourceSizeMetric,sourceMetricValue} from './formatted_axis.mjs?v=20261013-combined2';
import {createLabelPlacer} from './labels.mjs';
import {encodeView,decodeView} from './view_state.mjs';
import {mountHeader,mountTabs,explorerIcon,bindChartActions,shareChart} from './explorer.mjs';
import {attachScatterControls,bindZoomButtons,clampScatterDomain,scatterCoordinates,tickStep} from './scatter_controls.mjs';
import {sampleRows,filterSamples,sortSamples,sampleColumns,exportRows,samplesCSV} from './sample_data.mjs';

const $=selector=>document.querySelector(selector);
const standaloneChart=new URLSearchParams(location.search).get('embed')==='1';
let chartActions;
// The same controls live in the desktop sidebar or the phone's modal drawer.
// Native dialog supplies the focus boundary and makes the background inert.
const filterDrawer=$('#filter-drawer'),filterTrigger=$('#open-filters');
const filterControls=$('.controls'),filterAnchor=document.createComment('desktop filter sidebar');
const mobileFilters=matchMedia('(max-width:720px)');
let filterScroll=null,backdropPointer=false,filterSizeFrame=null;
filterControls.before(filterAnchor);
function sizeFilterSidebar(){
  filterSizeFrame=null;
  if(mobileFilters.matches){
    filterControls.style.removeProperty('--filter-sidebar-height');
    return;
  }
  const top=filterControls.getBoundingClientRect().top;
  const height=Math.max(0,Math.floor((window.visualViewport?.height??window.innerHeight)-top-16));
  const value=`${height}px`;
  if(filterControls.style.getPropertyValue('--filter-sidebar-height')!==value)
    filterControls.style.setProperty('--filter-sidebar-height',value);
}
function queueFilterSidebarSize(){
  if(filterSizeFrame===null)filterSizeFrame=requestAnimationFrame(sizeFilterSidebar);
}
window.addEventListener('scroll',queueFilterSidebarSize,{passive:true});
window.addEventListener('resize',queueFilterSidebarSize,{passive:true});
window.visualViewport?.addEventListener('resize',queueFilterSidebarSize,{passive:true});
const filterHeadingObserver=new ResizeObserver(queueFilterSidebarSize);
filterHeadingObserver.observe($('.page-heading'));
filterHeadingObserver.observe($('#tabs'));
function restoreFilterScroll(){
  filterTrigger.setAttribute('aria-expanded','false');
  if(!filterScroll)return;
  const {x,y}=filterScroll;filterScroll=null;
  document.documentElement.classList.remove('filters-open');
  document.body.style.removeProperty('--filter-scroll-top');
  window.scrollTo(x,y);
}
function closeFilterDrawer(){
  if(filterDrawer.open)filterDrawer.close();
  restoreFilterScroll();
}
function syncFilterPlacement(){
  if(mobileFilters.matches){
    const hadFocus=filterControls.contains(document.activeElement);
    filterDrawer.append(filterControls);
    if(hadFocus&&!filterDrawer.open)filterTrigger.focus({preventScroll:true});
  }else{
    const wasOpen=filterDrawer.open,active=document.activeElement;
    closeFilterDrawer();filterAnchor.after(filterControls);
    if(wasOpen)(filterControls.contains(active)?active:$('#toggle-benchmark-filters')).focus({preventScroll:true});
  }
  queueFilterSidebarSize();
}
filterTrigger.addEventListener('click',()=>{
  if(!mobileFilters.matches||filterDrawer.open)return;
  filterScroll={x:window.scrollX,y:window.scrollY};
  document.body.style.setProperty('--filter-scroll-top',`${-filterScroll.y}px`);
  document.documentElement.classList.add('filters-open');
  filterDrawer.showModal();filterTrigger.setAttribute('aria-expanded','true');
});
$('#close-filters').addEventListener('click',closeFilterDrawer);
filterDrawer.addEventListener('cancel',event=>{event.preventDefault();closeFilterDrawer();});
filterDrawer.addEventListener('close',()=>{if(!filterDrawer.open)restoreFilterScroll();});
// Escape dismisses just this drawer, leaving an underlying program inspector open.
filterDrawer.addEventListener('keydown',event=>{if(event.key==='Escape')event.stopPropagation();});
const outsideDrawer=event=>{
  const box=filterDrawer.getBoundingClientRect();
  return event.clientX<box.left||event.clientX>box.right||event.clientY<box.top||event.clientY>box.bottom;
};
filterDrawer.addEventListener('pointerdown',event=>{backdropPointer=event.target===filterDrawer&&outsideDrawer(event);});
filterDrawer.addEventListener('click',event=>{
  if(backdropPointer&&event.target===filterDrawer&&outsideDrawer(event))closeFilterDrawer();
  backdropPointer=false;
});
mobileFilters.addEventListener('change',syncFilterPlacement);
syncFilterPlacement();

const svgNS='http://www.w3.org/2000/svg';
let data,model,traits,programCatalog,rememberedLanguageView=null,sampleDataset=[];
let languageIndex,benchmarkIndex,familyIndex;
const programsByBenchmark=new Map(),comparisonViews=new Map(),formattedPrograms=new WeakMap();
const medianStatistics=new WeakMap(),sampleInputsByEntries=new WeakMap(),globalStatisticsByEntries=new WeakMap();
// One node per recorded program/run, shared across views and LOC metrics.
// The finite catalog bounds this cache; records contain no model or handlers.
const sampleNodes=new Map();
let renderedSamplePlot=null,renderedDensityLayer=null,disposeChartHover=null;
let benchmarkEntries=null,densityCache=null;
const state={benchmarks:new Set(),benchmarkFilters:emptyBenchmarkFilters(),languages:new Set(),disabled:new Set(),ellipses:new Set(['mech']),
  dataQuery:'',dataPage:0,dataPageSize:100,dataSelected:[],
  view:'summary',focus:'nbody',locMetric:'canonical',fast:true,small:true,sampleMode:'dim',medianMode:'highlight',densityMode:'off',focusMeans:true,global:false,labels:true,swapped:false,playing:false,collapsedFamilies:new Set(),releaseYearStart:null,releaseYear:null,playbackYear:null,traits:emptyTraitFilters(),languageFocus:null,
  detail:{language:'mech',benchmark:'nbody',kind:'fast',program:null,aggregate:false,file:0}};
const colors={};
const mechViewColors={mech:'#F6C04E','mech-jit':'#FFE59A','mech-resident':'#C99B2E'};
const domains=new Map();
let currentDomain=null,scatterController=null,viewportScope=null;
let playbackTimer=null;
let renderedChartWidth=null,renderedChartHeight=null,renderedChartMobile=null,chartResizeFrame=null;
const tableSort={data:{key:'language_label',direction:1},comparison:{key:'language',direction:1},timings:{key:'run',direction:1},implementations:{key:null,direction:1}};
let viewDefaults=null,restoringView=false,viewLinkQueued=false,pushViewLink=false,lastViewLink=null,viewLinkTimer=null,lastViewWrite=-Infinity;
function captureView(selection=state,inspectorOpen=$('#inspector').open){
  const sets=key=>Object.fromEntries(Object.entries(selection[key]).map(([key,values])=>[key,[...values]]));
  const focus=selection.languageFocus;
  return {...Object.fromEntries(['view','focus','locMetric','fast','small','sampleMode','medianMode','densityMode','focusMeans','global','labels','swapped','releaseYearStart','releaseYear','playbackYear','dataQuery','dataPage','dataPageSize','dataSelected'].map(key=>[key,key.startsWith('data')?state[key]:selection[key]])),
    ...Object.fromEntries(['benchmarks','languages','ellipses','disabled','collapsedFamilies'].map(key=>[key,[...selection[key]]])),
    traits:sets('traits'),benchmarkFilters:sets('benchmarkFilters'),viewport:selection.viewport??null,
    languageFocus:focus?Object.fromEntries(['selectionKey','family','variant','benchmark','program','comparison','comparisonLanguage','comparisonProgram'].map(key=>[key,focus[key]??null])):null,
    inspectorOpen,detail:{...selection.detail,program:inspectorOpen?(selection===state?selectedProgram()?.key:selection.detail.program??focus?.program)??null:selection.detail.program},
    tableSort:structuredClone(tableSort),
    benchmarkExpanded:!$('#benchmark-filter-body').hidden,languageExpanded:!$('#language-filter-body').hidden,
    languageTab:selection===state&&!focus&&rememberedLanguageView?captureView(rememberedLanguageView,rememberedLanguageView.inspectorOpen):null};
}
function inflateView(view){
  const {tableSort:sorts,benchmarkExpanded,languageExpanded,languageTab,...selection}=view;
  for(const key of ['benchmarks','languages','ellipses','disabled','collapsedFamilies'])selection[key]=new Set(selection[key]);
  for(const key of ['traits','benchmarkFilters'])selection[key]=Object.fromEntries(Object.entries(selection[key]).map(([key,values])=>[key,new Set(values)]));
  if(selection.languageFocus){
    const focus=selection.languageFocus,group=focus.family?families().find(f=>f.key===focus.selectionKey):null;
    Object.assign(focus,{keys:group?group.members.map(l=>l.key):[focus.selectionKey],label:group?.label??shortName(focus.selectionKey),
      origin:null,savedDetail:{...selection.detail},savedInspectorOpen:selection.inspectorOpen});
  }
  return selection;
}
function writeViewLink({force=false}={}){
  viewLinkQueued=false;
  if(!viewDefaults||restoringView)return;
  const hash=encodeView(captureView(),viewDefaults),push=pushViewLink;
  if(viewLinkTimer!==null){clearTimeout(viewLinkTimer);viewLinkTimer=null;}
  if(hash===lastViewLink&&hash===location.hash){pushViewLink=false;return;}
  // Sliders and playback can change repeatedly. Keep their latest snapshot
  // without exhausting browsers' History API rate limits. Copy always flushes.
  const remaining=350-(performance.now()-lastViewWrite);
  if(!force&&!push&&remaining>0){viewLinkTimer=setTimeout(()=>writeViewLink(),remaining);return;}
  pushViewLink=false;
  const url=new URL(location.href);url.hash=hash;
  history[push?'pushState':'replaceState'](null,'',url);
  lastViewLink=hash;lastViewWrite=performance.now();
  if(standaloneChart){
    url.searchParams.delete('embed');
    $('#chart-open-explorer').href=url.href;
  }
  $('#copy-view-status').textContent='';$('#view-link-fallback').hidden=true;
}
function queueViewLink({push=false}={}){
  if(!viewDefaults||restoringView)return;
  pushViewLink ||= push;
  if(!viewLinkQueued&&(viewLinkTimer===null||push)){viewLinkQueued=true;queueMicrotask(writeViewLink);}
}
function restoreViewLink(){
  if(!viewDefaults)return;
  const spec={benchmarks:data.benchmarks.map(b=>b.key),languages:data.languages.map(l=>l.key),
    ellipses:data.languages.map(l=>l.key),disabled:Object.keys(programCatalog),collapsedFamilies:families().map(f=>f.key),
    families:Object.fromEntries(families().map(f=>[f.key,f.members.map(l=>l.key)])),programs:programCatalog,
    traits:Object.fromEntries(traitDimensions.map(d=>[d.key,d.options.map(o=>o.key)])),
    benchmarkFilters:Object.fromEntries(benchmarkDimensions.map(d=>[d.key,d.options.map(o=>o.key)])),
    yearMin:yearBounds().min,yearMax:yearBounds().max,
    sampleIDs:sampleDataset.map(r=>r.id),
    sorts:{data:sampleColumns.map(([key])=>key),comparison:['language','loc','fastest','slope','length','areaFast','areaSmall'],timings:['run','elapsed'],implementations:['','show','program','loc','median']}};
  const restored=decodeView(location.hash,viewDefaults,spec)??structuredClone(viewDefaults);
  restoringView=true;clearTimeout(viewLinkTimer);viewLinkTimer=null;pushViewLink=false;closeFilterDrawer();pauseYears();rememberedLanguageView=null;
  const {inspectorOpen,tableSort:sorts,benchmarkExpanded,languageExpanded}=restored;
  const {inspectorOpen:ignored,...selection}=inflateView(restored);
  Object.assign(state,selection,{playing:false});
  viewportScope=null;
  Object.assign(tableSort,sorts);
  if(restored.languageTab)rememberedLanguageView=inflateView(restored.languageTab);
  for(const [kind,expanded] of [['benchmark',benchmarkExpanded],['language',languageExpanded]]){
    $(`#${kind}-filter-body`).hidden=!expanded;$(`#toggle-${kind}-filters`).setAttribute('aria-expanded',expanded);
  }
  if(inspectorOpen&&!$('#inspector').open)$('#inspector').show();
  if(!inspectorOpen&&$('#inspector').open)$('#inspector').close();
  $('#chart-detail-layout').classList.toggle('inspector-open',inspectorOpen);
  update();restoringView=false;lastViewLink=location.hash;queueViewLink();
}
const esc=text=>String(text).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ratio=n=>`${summaryNumber(n)}×`;
const seconds=n=>n==null?'Not measured':`${n.toFixed(n<1?6:n>=100?2:3)} s`;
const language=key=>languageIndex.get(key);
const benchmark=key=>benchmarkIndex.get(key);
const effectiveBenchmarks=()=>filterBenchmarkKeys(state.benchmarks,state.benchmarkFilters);
const catalogProgram=key=>Object.hasOwn(programCatalog,key)?programCatalog[key]:undefined;
const benchmarkPrograms=(b,key)=>programsByBenchmark.get(b)?.get(key)??[];
const measuredTiming=p=>Number.isFinite(p?.seconds)&&p.seconds>0;
const plotData=(metric=state.locMetric)=>axisData(comparisonData(),metric);
const plotProgram=(program,metric=state.locMetric)=>{
  if(metric==='canonical')return program;
  if(isSourceSizeMetric(metric))return plotData(metric).programs[program.key]??projectProgram(program,metric);
  if(metric!=='formatted')return projectProgram(program,metric);
  if(!formattedPrograms.has(program))formattedPrograms.set(program,projectProgram(program,metric));
  return formattedPrograms.get(program);
};
const sampleProgram=program=>plotProgram(program);
const plottable=program=>eligibleForChart(program)&&measuredTiming(program)&&Number.isFinite(program.loc)&&program.loc>0&&Number.isFinite(program.x)&&program.x>0&&Number.isFinite(program.y)&&program.y>0;
const metricName=()=>sourceMetricDefinitions[state.locMetric].name;
const metricLabel=()=>sourceMetricDefinitions[state.locMetric].label;
const metricUnit=()=>isSourceSizeMetric(state.locMetric)?sourceMetricDefinitions[state.locMetric].unit:'LOC';
const fewestName=()=>sourceMetricDefinitions[state.locMetric].fewest;
const sourceValueText=program=>`${sourceMetricValue(program,state.locMetric)??'—'} ${sourceMetricDefinitions[state.locMetric].unit}`;

const shortName=key=>({c:'C',cpp:'C++',mech:'Mech (AOT)',julia:'Julia (JIT)',python:'Python',ruby:'Ruby',javascript:'JavaScript'}[key]??language(key).label);
const chartName=key=>({mech:'Mech AOT','mech-jit':'Mech JIT','mech-resident':'Mech interpreted',bqn:'BQN',k:'K'}[key]??shortName(key));
const partialEntry=entry=>entry.coverage.measured<entry.coverage.selected;
const coverageLabel=entry=>`${entry.coverage.measured}/${entry.coverage.selected}`;
const missingNames=entry=>entry.coverage.missing.map(b=>b.title).join(', ');
const meanChartName=entry=>chartName(entry.language.key)+(partialEntry(entry)?` · ${coverageLabel(entry)}`:'');
const isMechLanguage=key=>language(key)?.family==='mech'||key==='mech';
const mechKeys=()=>data.languages.filter(l=>isMechLanguage(l.key)).map(l=>l.key);
const displayColor=key=>state.view==='mech'?(mechViewColors[key]??colors[key]):colors[key];
const inLanguageView=()=>state.view==='language'&&!!state.languageFocus;
const languageOverviewVisible=()=>!!state.languageFocus&&(inLanguageView()||state.languageFocus.comparison);
// Source previews are an inventory view. Output checks never become timing samples.
const sourceOnly=l=>l?.source_benchmarks?.length>0&&l.timed_benchmarks?.length===0;
const sourcePreview=()=>inLanguageView()&&state.languageFocus.keys.every(key=>sourceOnly(language(key)));
const checkDuration=p=>Number.isFinite(p.preflight_seconds)&&p.preflight_seconds>0?seconds(p.preflight_seconds):'—';
const samplesVisible=()=>layerPresentation(state.sampleMode).visible;
const densityVisible=()=>layerPresentation(state.densityMode).visible;
const focusKeys=()=>new Set(state.languageFocus?.keys??[]);
function savedChartSelection(){
  return {...state,benchmarks:new Set(state.benchmarks),benchmarkFilters:Object.fromEntries(Object.entries(state.benchmarkFilters).map(([key,values])=>[key,new Set(values)])),languages:new Set(state.languages),disabled:new Set(state.disabled),ellipses:new Set(state.ellipses),collapsedFamilies:new Set(state.collapsedFamilies),traits:Object.fromEntries(Object.entries(state.traits).map(([key,values])=>[key,new Set(values)])),detail:{...state.detail},languageFocus:null,playing:false,inspectorOpen:$('#inspector').open};
}
function focusPrograms(){
  const keys=focusKeys();
  return data.benchmarks.flatMap(b=>[...keys].flatMap(key=>benchmarkPrograms(b.key,key)));
}
function comparisonData(){
  const focus=state.languageFocus,selected=focus?.comparison?catalogProgram(focus.comparisonProgram):null;
  if(!selected)return data;
  if(comparisonViews.has(selected.key))return comparisonViews.get(selected.key);
  // An explicit source comparison gets a separate view. The canonical model,
  // source records, endpoint pools and fixed baselines remain unchanged.
  const view={...data,programs:{...data.programs,[selected.key]:selected},benchmarks:data.benchmarks.map(b=>{
    if(b.key!==selected.benchmark)return b;
    const admitted=eligibleForChart(selected);
    const replacement={language:selected.language,label:shortName(selected.language),programs:admitted?[selected.key]:[],source_metric_locked:true,
      fast:admitted&&measuredTiming(selected)?selected.key:null,small:admitted?selected.key:null,
      formatted_fast:admitted&&measuredTiming(selected)&&hasFormattedLOC(selected)?selected.key:null,
      formatted_small:admitted&&hasFormattedLOC(selected)?selected.key:null};
    const present=b.groups.some(g=>g.language===selected.language);
    return {...b,groups:present?b.groups.map(g=>g.language===selected.language?{...g,...replacement}:g):[...b.groups,replacement]};
  })};
  if(comparisonViews.size===4)comparisonViews.delete(comparisonViews.keys().next().value);
  comparisonViews.set(selected.key,view);
  return view;
}
function showLanguageOverview(key,{family=false,restoreProgram=false}={}){
  writeViewLink({force:true});
  closeFilterDrawer();
  pauseYears();
  const group=family?families().find(f=>f.key===key):null;
  const keys=group?group.members.map(l=>l.key):[key];
  if(!keys.every(k=>language(k)))return;
  const sameFocus=state.languageFocus&&keys.join(',')===state.languageFocus.keys.join(',');
  const origin=state.languageFocus?.origin??savedChartSelection();
  const savedDetail=sameFocus?state.languageFocus.savedDetail:null;
  const prior=sameFocus?state.languageFocus:null;
  state.languageFocus={keys,selectionKey:key,family:!!group,label:group?.label??shortName(key),origin,
    program:restoreProgram&&savedDetail?.program?savedDetail.program:prior?.program??null,
    variant:restoreProgram&&savedDetail? savedDetail.language:prior?.variant??keys[0],
    benchmark:restoreProgram&&savedDetail?savedDetail.benchmark:prior?.benchmark??state.focus,
    comparison:false,comparisonProgram:null,savedDetail,savedInspectorOpen:prior?.savedInspectorOpen??false};
  if(!restoreProgram&&$('#inspector').open){$('#inspector').close();$('#chart-detail-layout').classList.remove('inspector-open');}
  state.view='language';state.traits=emptyTraitFilters();state.benchmarkFilters=emptyBenchmarkFilters();fullReleaseWindow();
  state.benchmarks=new Set(data.benchmarks.map(b=>b.key));state.languages=new Set(data.languages.map(l=>l.key));
  state.disabled.clear();state.ellipses=new Set(keys);
  Object.assign(state,{fast:true,small:true,focusMeans:false,global:true});
  for(const k of keys)state.collapsedFamilies.delete(language(k).family??k);
  if(restoreProgram&&savedDetail){
    state.detail={...savedDetail};
    if(prior.savedInspectorOpen&&!$('#inspector').open){$('#inspector').show();$('#chart-detail-layout').classList.add('inspector-open');}
    if(!prior.savedInspectorOpen&&$('#inspector').open){$('#inspector').close();$('#chart-detail-layout').classList.remove('inspector-open');}
  }
  update();
  queueViewLink({push:true});
  if(restoreProgram&&savedDetail&&$('#inspector').open)renderInspector();
  $('#language-overview-title').focus({preventScroll:true});
  $('#language-overview').scrollIntoView({block:'start',behavior:'auto'});
}
function leaveLanguageFocusForSelection(){
  if(!state.languageFocus)return;
  rememberedLanguageView={...savedChartSelection(),languageFocus:{...state.languageFocus}};
  if(sourcePreview()&&$('#inspector').open){
    $('#inspector').close();$('#chart-detail-layout').classList.remove('inspector-open');
  }
  state.languageFocus=null;if(state.view==='language')state.view='summary';state.global=false;
}
function selectBenchmarks(keys,{clearFilters=false}={}){
  state.benchmarks=new Set(keys);
  if(clearFilters)state.benchmarkFilters=emptyBenchmarkFilters();
  // A new scope leaves a single-source comparison inside the same language view.
  if(state.languageFocus?.comparison&&state.view==='benchmark'){
    Object.assign(state.languageFocus,{comparison:false,comparisonProgram:null,comparisonLanguage:null});
    state.view='language';
  }
  update();
}
function selectBenchmarkFacet(dimension,option,checked){
  if(!benchmarkDimensions.find(item=>item.key===dimension)?.options.some(item=>item.key===option))return;
  checked?state.benchmarkFilters[dimension].add(option):state.benchmarkFilters[dimension].delete(option);
  selectBenchmarks(state.benchmarks);
}
function selectView(view){
  writeViewLink({force:true});
  queueViewLink({push:true});
  if(view==='language'){
    const focus=state.languageFocus;
    if(focus){if(focus.comparison)showLanguageOverview(focus.selectionKey,{family:focus.family});return;}
    if(rememberedLanguageView){
      closeFilterDrawer();pauseYears();
      const {inspectorOpen,...selection}=rememberedLanguageView;
      const sampleState=Object.fromEntries(['dataQuery','dataPage','dataPageSize','dataSelected'].map(key=>[key,state[key]]));
      Object.assign(state,selection,sampleState);
      viewportScope=null;
      if(inspectorOpen&&!$('#inspector').open){$('#inspector').show();$('#chart-detail-layout').classList.add('inspector-open');}
      if(!inspectorOpen&&$('#inspector').open){$('#inspector').close();$('#chart-detail-layout').classList.remove('inspector-open');}
      update();$('#language-overview-title').focus({preventScroll:true});
    }
    return;
  }
  const wasLanguage=languageOverviewVisible(),priorFocus=state.languageFocus;leaveLanguageFocusForSelection();
  if(view==='data'&&priorFocus)state.languages=new Set(priorFocus.keys);
  if(view==='summary'&&wasLanguage){reset();return;}
  if(view==='mech')enterMechView();else state.view=view;
  update();
}
function languageMedianStatistics(entry){
  if(medianStatistics.has(entry))return medianStatistics.get(entry);
  const statistics=Object.fromEntries(['fast','small'].map(kind=>{
    const points=entry.inputs.map(input=>input[kind]).filter(plottable);
    if(!points.length)return [kind,null];
    const midpoint={x:2**median(points.map(p=>Math.log2(p.x))),y:2**median(points.map(p=>Math.log2(p.y)))};
    const atMedian=region=>region&&({...region,center:midpoint,boundary:region.boundary.map(p=>({x:p.x*midpoint.x/region.center.x,y:p.y*midpoint.y/region.center.y}))});
    return [kind,{n:points.length,median:midpoint,spread:atMedian(entry.spread[kind]),spread2:atMedian(entry.spread2[kind])}];
  }));
  medianStatistics.set(entry,statistics);
  return statistics;
}
// Reuse the program table and its click handlers, keeping the ranked columns
// intact when switching back to an ordinary language or restoring history.
const timingHeaders=$('#language-timings thead').innerHTML;
const timingSummary=$('.language-timings summary').textContent;
function renderSourcePreview(focus,programs,selected){
  const covered=new Set(programs.map(p=>p.benchmark)).size;
  const note=language(focus.variant).coverage_note??'Each time comes from one full-input output check. These checks are excluded from rankings.';
  $('#language-overview-summary').textContent=`${covered}/${selected.size} selected benchmarks · ${programs.length} programs · Unranked. ${note}`;
  $('#language-timings thead').innerHTML='<tr><th scope="col">Benchmark</th><th scope="col">Program / source</th><th scope="col" title="Normalized application lines">App LOC</th><th scope="col">Unranked check</th></tr>';
  $('#language-timings tbody').innerHTML=data.benchmarks.filter(b=>selected.has(b.key)).map(b=>{
    const rows=programs.filter(p=>p.benchmark===b.key);
    return rows.map((p,i)=>`<tr class="${p.key===focus.program?'chosen':''}">
      ${i===0?`<th scope="rowgroup" rowspan="${rows.length}">${esc(b.title)}</th>`:''}
      <td><button data-inspect-program="${esc(p.key)}" title="${esc(p.id)}" aria-label="View ${esc(b.title)} source, ${esc(p.preview_label??p.id)}">${esc(p.preview_label??p.id)}</button>${p.source_url?` <a class="preview-source-link" href="${esc(p.source_url)}" target="_blank" rel="noopener" aria-label="Open ${esc(b.title)} source in repository, ${esc(p.preview_label??p.id)}" title="Open source in repository">↗</a>`:''}</td>
      <td class="ratio">${p.loc}</td><td class="ratio validation-time">${checkDuration(p)}</td></tr>`).join('');
  }).join('')||'<tr><td class="missing-timing" colspan="4">Select a benchmark to browse its programs.</td></tr>';
}
function renderLanguageOverview(){
  const focus=state.languageFocus,panel=$('#language-overview');
  panel.hidden=!languageOverviewVisible();
  $('#language-results').hidden=$('#language-comparisons').hidden=panel.hidden;
  $('#mean-table-wrap').hidden=$('#table-metric-note').hidden=!panel.hidden;
  const tabFocus=focus??rememberedLanguageView?.languageFocus;
  $('#language-view-tab').hidden=!tabFocus;
  if(tabFocus){
    const tab=$('#language-view-tab');
    if(tab.lastChild?.nodeType===3)tab.lastChild.textContent=tabFocus.label;
    else tab.textContent=tabFocus.label;
  }
  if(panel.hidden)return;
  const preview=sourcePreview();
  $('#language-comparisons').hidden=preview;
  $('.overview-statistics-note').hidden=preview;
  $('#overview-comparison-language').closest('label').hidden=preview;
  $('#overview-compare').hidden=preview;
  $('#return-language-overview').textContent=preview?'Reset selections':'Back to language overview';
  if($('#language-results').classList.contains('source-preview')!==preview){
    $('#language-results').classList.toggle('source-preview',preview);
    $('.language-timings summary').textContent=preview?'Programs and full-input output checks':timingSummary;
    if(!preview)$('#language-timings thead').innerHTML=timingHeaders;
  }
  const selectedBenchmarks=effectiveBenchmarks();
  const programs=focusPrograms().filter(p=>selectedBenchmarks.has(p.benchmark)),measured=programs.filter(measuredTiming);
  const covered=data.benchmarks.filter(b=>measured.some(p=>p.benchmark===b.key)),observations=observationSummary(measured);
  $('#language-overview-title').textContent=`${focus.label} · ${focus.comparison?'comparison':'language overview'}`;
  $('#language-overview-summary').textContent=`${covered.length}/${selectedBenchmarks.size} selected benchmarks · ${measured.length} programs · ${observations.runs} recorded runs. ${data.program_inventory?'Every qualified program retained in this publication is listed below.':'This publication retains its fastest and fewest-LOC program pool.'} Unavailable timings stay blank.${measured.some(p=>p.timing_alias_of)?' Timing aliases share recorded runs.':''}`;
  if(state.locMetric==='formatted')$('#language-overview-summary').textContent+=` ${measured.filter(p=>plottable(plotProgram(p))).length} timed programs have qualified formatted coordinates; the chart omits the others. Their original timings and sources remain listed.`;
  if(isSourceSizeMetric(state.locMetric))$('#language-overview-summary').textContent+=` ${measured.filter(p=>plottable(plotProgram(p))).length} timed programs have ${metricName()} coordinates; unavailable counts are omitted. Timings and sources remain unchanged.`;
  if(focus.comparison&&state.view==='benchmark'){
    const viewData=plotData(),active=viewData.benchmarks.find(b=>b.key===state.focus);
    const missing=[...state.languages].filter(key=>!active?.groups.some(g=>g.language===key&&g.programs.some(id=>plottable(viewData.programs[id]))));
    if(missing.length)$('#language-overview-summary').textContent+=` ${missing.map(shortName).join(', ')}: no eligible ${metricName()} comparison for ${benchmark(state.focus).title}.`;
  }
  $('#return-language-overview').hidden=!preview&&!focus.comparison;
  $('#overview-variant').innerHTML=focus.keys.map(k=>`<option value="${k}">${esc(shortName(k))}</option>`).join('');
  $('#overview-variant').closest('label').hidden=focus.keys.length===1;
  if(!focus.keys.includes(focus.variant))focus.variant=focus.keys[0];
  if(!benchmark(focus.benchmark))focus.benchmark=data.benchmarks[0].key;
  $('#overview-variant').value=focus.variant;
  $('#overview-benchmark').innerHTML=data.benchmarks.map(b=>`<option value="${b.key}" ${b.key===focus.benchmark?'selected':''}>${esc(b.title)}</option>`).join('');
  const others=data.languages.filter(l=>l.key!==focus.variant&&!sourceOnly(l));
  const previous=focus.comparisonLanguage??$('#overview-comparison-language').value;
  $('#overview-comparison-language').innerHTML=others.map(l=>`<option value="${l.key}">${esc(shortName(l.key))}</option>`).join('');
  $('#overview-comparison-language').value=others.some(l=>l.key===previous)?previous:others.some(l=>l.key==='mech')?'mech':others[0]?.key??'';
  $('#overview-compare').disabled=!others.length;
  $('#overview-inspect').disabled=!programs.some(p=>p.language===focus.variant&&p.benchmark===focus.benchmark);
  if(preview){
    renderSourcePreview(focus,programs,selectedBenchmarks);
    return;
  }
  $('#language-timings tbody').innerHTML=data.benchmarks.filter(b=>selectedBenchmarks.has(b.key)).map(b=>{
    const rows=programs.filter(p=>p.benchmark===b.key);
    if(!rows.length)return `<tr><th scope="row">${esc(b.title)}</th><td colspan="8" class="missing-timing">No published program or timing.</td></tr>`;
    return rows.map((p,i)=>`<tr class="${p.key===focus.program?'chosen':''}">${i===0?`<th scope="rowgroup" rowspan="${rows.length}">${esc(b.title)}</th>`:''}<td>${esc(shortName(p.language))}</td><td><button data-inspect-program="${p.key}">${esc(p.id)}</button></td><td class="ratio">${p.loc}</td><td class="ratio" title="${esc(formattedText(p))}">${formattedValue(p)}</td><td class="ratio">${measuredTiming(p)?seconds(p.seconds):'—'}</td><td class="ratio">${measuredTiming(p)&&eligibleForChart(p)?`${(p.seconds/b.baseline_seconds).toFixed(3)}×`:'—'}</td><td class="ratio">${measuredTiming(p)&&Number.isFinite(p.timing_sd)&&p.timing_sd>=0?seconds(p.timing_sd):'—'}</td><td class="sample-values">${p.samples.length?p.samples.map(value=>Number(value).toFixed(6)).join(' · '):'—'}${!eligibleForChart(p)?' · excluded from charts':''}${renderAliasDisclosure(p)}<button class="row-comparison" data-compare-program="${p.key}">Compare</button></td></tr>`).join('');
  }).join('');
  renderLanguageComparisons();
}
function renderLanguageComparisons(){
  const focus=state.languageFocus,target=focus.variant,label=shortName(target);
  const locData=axisData(data,state.locMetric);
  const rows=languageRelativeComparisons(isSourceSizeMetric(state.locMetric)?locData:data,target,{benchmarks:effectiveBenchmarks(),locData}).filter(row=>!sourceOnly(row.language));
  rows.sort((a,b)=>Number(b.target)-Number(a.target)||shortName(a.language.key).localeCompare(shortName(b.language.key),'en',{sensitivity:'base'}));
  const scope=data.benchmarks.filter(b=>effectiveBenchmarks().has(b.key)).map(b=>b.title);
  $('#language-comparisons-title').textContent=`Every language relative to ${label}`;
  $('#language-comparisons-note').textContent=`${label} = 1.0×. Lower time is faster; lower source size is smaller. Equal-weight geometric means of other / ${label} on shared workloads only: fastest published medians for time, fewest ${metricName()} for source size. Each row can use a different shared subset; missing results are not estimated. All published variants are listed, independently of language filters. Scope: ${scope.join(', ')||'no benchmarks selected'}.`;
  $('#language-comparison-table thead').innerHTML=`<tr><th scope="col">Language / execution variant</th><th scope="col">Time × ${esc(label)}</th><th scope="col">Shared time workloads</th><th scope="col">${esc(metricName())} × ${esc(label)}</th><th scope="col">Shared source workloads</th></tr>`;
  const coverage=metric=>`<span title="${esc(metric.benchmarks.map(key=>benchmark(key).title).join(', ')||'No shared qualified workloads')}" aria-label="${esc(metric.benchmarks.map(key=>benchmark(key).title).join(', ')||'No shared qualified workloads')}">${metric.benchmarks.length}/${metric.selected}</span>`;
  $('#language-comparison-table tbody').innerHTML=rows.map(row=>`<tr class="${row.target?'comparison-reference':''}"><th scope="row">${row.target?`${esc(shortName(row.language.key))} · reference`:`<button data-compare-language="${row.language.key}" ${row.loc.benchmarks.length?'':'disabled'} title="Compare ${esc(label)} with ${esc(shortName(row.language.key))} on their shared ${metricName()} workloads">${esc(shortName(row.language.key))}</button>`}</th><td class="ratio">${row.time.ratio==null?'—':ratio(row.time.ratio)}</td><td>${coverage(row.time)}</td><td class="ratio">${row.loc.ratio==null?'—':ratio(row.loc.ratio)}</td><td>${coverage(row.loc)}</td></tr>`).join('');
}
function compareOverviewLanguage(key){
  writeViewLink({force:true});
  const focus=state.languageFocus;if(!focus||key===focus.variant)return;
  const locData=axisData(data,state.locMetric);
  const row=languageRelativeComparisons(isSourceSizeMetric(state.locMetric)?locData:data,focus.variant,{benchmarks:effectiveBenchmarks(),locData}).find(row=>row.language.key===key);
  if(!row?.loc.benchmarks.length)return;
  focus.comparison=true;focus.comparisonProgram=null;focus.comparisonLanguage=key;
  state.view='summary';state.benchmarks=new Set(row.loc.benchmarks);state.benchmarkFilters=emptyBenchmarkFilters();state.languages=new Set([focus.variant,key]);
  state.traits=emptyTraitFilters();fullReleaseWindow();state.disabled.clear();state.global=false;
  if($('#inspector').open){$('#inspector').close();$('#chart-detail-layout').classList.remove('inspector-open');}
  update();queueViewLink({push:true});$('#chart-title').scrollIntoView({block:'start',behavior:'auto'});
}
function compareOverviewProgram(key=null){
  writeViewLink({force:true});
  const focus=state.languageFocus;if(!focus)return;
  const p=key?catalogProgram(key):null,from=p?.language??focus.variant,b=p?.benchmark??focus.benchmark,to=$('#overview-comparison-language').value;
  if(!language(from)||!language(to)||!benchmark(b))return;
  const current=selectedProgram();
  focus.savedInspectorOpen=$('#inspector').open;
  focus.savedDetail=p&&current?.key!==p.key?{language:p.language,benchmark:p.benchmark,kind:'fast',program:p.key,aggregate:false,file:0}:
    {...state.detail,program:current?.key??state.detail.program};
  if(p)focus.program=p.key;
  focus.variant=from;focus.benchmark=b;focus.comparisonProgram=p?.key??null;focus.comparisonLanguage=to;
  state.detail=p?{...focus.savedDetail}:{language:from,benchmark:b,kind:'fast',program:null,aggregate:false,file:0};
  focus.comparison=true;state.view='benchmark';state.focus=b;state.benchmarks=new Set([b]);state.benchmarkFilters=emptyBenchmarkFilters();state.languages=new Set([from,to]);
  queueViewLink({push:true});
  state.traits=emptyTraitFilters();fullReleaseWindow();state.disabled.clear();
  Object.assign(state,{fast:true,small:true,focusMeans:false,global:false});
  if(!selectedProgram()&&$('#inspector').open){$('#inspector').close();$('#chart-detail-layout').classList.remove('inspector-open');}
  update();
  const viewData=plotData();
  const missing=[from,to].filter(k=>!viewData.benchmarks.find(item=>item.key===b).groups.some(g=>g.language===k&&g.programs.some(id=>plottable(viewData.programs[id]))));
  if(missing.length)showHoverDetails(`${missing.map(shortName).join(', ')} has no eligible ${metricName()} comparison for ${benchmark(b).title}. Original timing and source records remain available.`);
}
function languageViewDomain(metric,focusMeans){
  const domain={...chartDomain(axisData(data,metric),{...state,focusMeans,benchmarks:effectiveBenchmarks()})},keys=focusKeys();
  const include=point=>{
    if(!(point.x>0&&point.y>0))return;
    domain.xMin=Math.min(domain.xMin,Math.log2(point.x)-.15);domain.xMax=Math.max(domain.xMax,Math.log2(point.x)+.25);
    domain.yMin=Math.min(domain.yMin,Math.log2(point.y)-.18);domain.yMax=Math.max(domain.yMax,Math.log2(point.y)+.25);
  };
  for(const p of focusPrograms().filter(p=>effectiveBenchmarks().has(p.benchmark)).map(p=>plotProgram(p,metric)).filter(plottable)){
    include(p);
    const b=benchmark(p.benchmark);
    if(!focusMeans)for(const elapsed of p.samples)if(Number.isFinite(elapsed)&&elapsed>0)include({x:p.x,y:elapsed/b.baseline_seconds});
  }
  const entries=comparison(axisData(data,metric),{benchmarks:effectiveBenchmarks(),languages:keys,disabled:new Set()}).entries;
  for(const entry of entries){
    const statistics=languageMedianStatistics(entry);
    for(const kind of ['fast','small']){
      if(!focusMeans){
        for(const p of entry.spread2[kind]?.boundary??[])include(p);
        for(const p of statistics[kind]?.spread2?.boundary??[])include(p);
      }
      if(statistics[kind])include(statistics[kind].median);
    }
  }
  return domain;
}
function sourceComparisonDomain(metric,focusMeans){
  const domain={...chartDomain(plotData(metric),{...state,focusMeans,benchmarks:effectiveBenchmarks()})},original=catalogProgram(state.languageFocus?.comparisonProgram);
  const p=original?plotProgram(original,metric):null;
  if(!p||!plottable(p))return domain;
  const b=benchmark(p.benchmark);
  if(Number.isFinite(p.x)&&p.x>0){domain.xMin=Math.min(domain.xMin,Math.log2(p.x)-.15);domain.xMax=Math.max(domain.xMax,Math.log2(p.x)+.25);}
  if(Number.isFinite(p.y)&&p.y>0){domain.yMin=Math.min(domain.yMin,Math.log2(p.y)-.18);domain.yMax=Math.max(domain.yMax,Math.log2(p.y)+.25);}
  if(!focusMeans)for(const elapsed of p.samples)if(Number.isFinite(elapsed)&&elapsed>0){
    const y=Math.log2(elapsed/b.baseline_seconds);
    domain.yMin=Math.min(domain.yMin,y-.18);domain.yMax=Math.max(domain.yMax,y+.25);
  }
  return domain;
}
function enterMechView(){
  pauseYears();
  state.languageFocus=null;
  state.traits=emptyTraitFilters();
  state.benchmarkFilters=emptyBenchmarkFilters();
  state.view='mech';fullReleaseWindow();
  state.benchmarks=new Set(data.benchmarks.map(b=>b.key));
  for(const key of mechKeys())state.languages.add(key);
  for(const program of Object.values(programCatalog))if(isMechLanguage(program.language))state.disabled.delete(program.key);
  state.collapsedFamilies.delete('mech');
  Object.assign(state,{fast:true,small:true,focusMeans:false,global:false});
}
const families=()=>familyIndex;
const familyCount=keys=>new Set([...keys].map(key=>language(key).family??key)).size;
const lineDash=key=>({dashed:'7 4',dotted:'2 4'}[language(key).line_style]??null);
const yearBounds=()=>({min:Math.min(...data.languages.map(l=>l.release_year)),max:Math.max(...data.languages.map(l=>l.release_year))});
const selectedYearWindow=()=>({from:state.releaseYearStart,to:state.releaseYear});
const shownReleaseYear=()=>Math.max(state.releaseYearStart,Math.min(state.releaseYear,state.playbackYear??state.releaseYear));
const yearKeys=()=>new Set(languagesByYear(data.languages,{from:state.releaseYearStart,to:shownReleaseYear()}));
const traitLanguageKeys=()=>filterLanguageKeys(state.languages,traits,state.traits);
const effectiveLanguages=()=>{const allowed=yearKeys();return new Set([...traitLanguageKeys()].filter(key=>allowed.has(key)));};
const playbackYears=()=>{const eligible=traitLanguageKeys();return releaseYearsInWindow(data.languages.filter(l=>eligible.has(l.key)&&(state.view!=='mech'||isMechLanguage(l.key))),selectedYearWindow());};
function pauseYears({clearCursor=false}={}){clearTimeout(playbackTimer);playbackTimer=null;state.playing=false;if(clearCursor)state.playbackYear=null;}
function fullReleaseWindow(){const {min,max}=yearBounds();state.releaseYearStart=min;state.releaseYear=max;state.playbackYear=null;}
function setReleaseWindow(from,to,{moving='both'}={}){
  const window=clampReleaseWindow({from,to},yearBounds(),moving);
  pauseYears({clearCursor:true});state.releaseYearStart=window.from;state.releaseYear=window.to;update();
}
function setReleaseYear(year){
  const {min,max}=yearBounds();
  if(!Number.isInteger(year)||year<min||year>max)throw new Error('Invalid language release year filter.');
  setReleaseWindow(state.releaseYearStart,year,{moving:'end'});
}
function playYears(){
  if(state.playing){pauseYears();renderYears();return;}
  const years=playbackYears();
  if(!years.length){pauseYears({clearCursor:true});update();return;}
  state.playing=true;
  if(!years.includes(state.playbackYear)||state.playbackYear===years.at(-1))state.playbackYear=years[0];
  update();
  const advance=()=>{
    const next=playbackYears().find(year=>year>state.playbackYear);
    if(next==null){pauseYears({clearCursor:true});update();return;}
    state.playbackYear=next;update();
    playbackTimer=setTimeout(advance,850);
  };
  playbackTimer=setTimeout(advance,850);
}
function renderYears(){
  const {min,max}=yearBounds(),eligible=effectiveLanguages(),from=state.releaseYearStart,to=state.releaseYear;
  for(const [id,year,label,limitMin,limitMax] of [['release-year-start',from,'First',min,to],['release-year-end',to,'Last',from,max]]){
    const input=$('#'+id);input.min=min;input.max=max;input.value=year;
    input.setAttribute('aria-valuemin',String(limitMin));input.setAttribute('aria-valuemax',String(limitMax));
    input.setAttribute('aria-valuetext',`${label} release year ${year}, inclusive. Selected window ${from} to ${to}.`);
  }
  $('#release-year-window').style.setProperty('--year-from',`${100*(from-min)/(max-min||1)}%`);
  $('#release-year-window').style.setProperty('--year-to',`${100*(to-min)/(max-min||1)}%`);
  $('#release-year-value').textContent=from===to?String(from):`${from}–${to}`;
  $('#release-year-min').textContent=`From ${from}`;$('#release-year-max').textContent=`To ${to}`;
  for(const button of document.querySelectorAll('[data-release-decade]')){
    const window=decadeWindow(Number(button.dataset.releaseDecade),{min,max});button.disabled=!window;
    button.setAttribute('aria-pressed',String(!!window&&window.from===from&&window.to===to));
    button.title=window?`${window.from}–${window.to}, inclusive`:'Outside the published release-year span';
  }
  const shown=shownReleaseYear(),progress=state.playbackYear==null?'':` ${state.playing?'Playback through':'Playback paused at'} ${shown}; selected window ends ${to}.`;
  $('#release-year-status').textContent=`${eligible.size} of ${traitLanguageKeys().size} matching entries in ${from}–${shown}.${progress}`;
  $('#playback-year').textContent=state.playbackYear==null?'':`${state.playing?'Through':'Paused at'} ${shown}`;
  const play=$('#play-years');
  if(play.getAttribute('aria-pressed')!==String(state.playing)||!play.firstElementChild)
    play.innerHTML=state.playing?explorerIcon('pause')+'Pause window':explorerIcon('play')+'Play window';
  $('#play-years').disabled=!playbackYears().length;
  $('#play-years').setAttribute('aria-pressed',String(state.playing));
}
function colorKeyStyle(key){
  const color=displayColor(key),style=language(key).line_style;
  return `background:${style==='dashed'?`repeating-linear-gradient(to right,${color} 0 5px,transparent 5px 8px)`:style==='dotted'?`repeating-linear-gradient(to right,${color} 0 2px,transparent 2px 5px)`:color}`;
}

function sortHeader(table,key,label,subtitle=''){
  const sort=tableSort[table],active=sort.key===key;
  const chevrons=active?(sort.direction===1?'M4 10 8 6 12 10':'M4 6 8 10 12 6'):'M4 6 8 2 12 6 M4 10 8 14 12 10';
  return `<th scope="col" aria-sort="${active?(sort.direction===1?'ascending':'descending'):'none'}"><button class="sort-header" data-sort-table="${table}" data-sort-key="${key}" data-sort-label="${esc(label+(subtitle?' '+subtitle:''))}"><span class="sort-label">${esc(label)}${subtitle?`<small>${esc(subtitle)}</small>`:''}</span><svg class="sort-indicator" viewBox="0 0 16 16" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="${chevrons}"/></svg></button></th>`;
}
function sortedRows(table,rows,value){
  const sort=tableSort[table];
  if(!sort.key)return rows;
  return rows.slice().sort((a,b)=>{
    const x=value(a,sort.key),y=value(b,sort.key);
    if(x==null||y==null)return x==null?(y==null?0:1):-1;
    return sort.direction*(typeof x==='string'?x.localeCompare(y,'en',{numeric:true,sensitivity:'base'}):x-y);
  });
}
function sortTable(button){
  const {sortTable:table,sortKey:key,sortLabel:label}=button.dataset,sort=tableSort[table];
  sort.direction=sort.key===key?-sort.direction:1;sort.key=key;
  const inspector=$('#inspector'),scrollTop=inspector.scrollTop;
  const variantScroll=$('.variant-list')?.scrollTop??0;
  if(table==='data'){state.dataPage=0;renderSampleTable();}
  else if(table==='comparison')renderTable();else{
    renderInspector();inspector.scrollTop=scrollTop;
    $('.variant-list').scrollTop=variantScroll;
  }
  $(`[data-sort-table="${table}"][data-sort-key="${key}"]`).focus({preventScroll:true});
  $('#sort-status').textContent=`Sorted ${label} ${sort.direction===1?'ascending':'descending'}.`;
  queueViewLink();
}

function node(tag,attributes={},parent){
  const element=document.createElementNS(svgNS,tag);
  for(const [key,value] of Object.entries(attributes))if(value!==null&&value!==undefined)element.setAttribute(key,String(value));
  if(parent)parent.append(element);
  return element;
}
function text(parent,value,x,y,attributes={}){
  const element=node('text',{x,y,...attributes},parent);element.textContent=value;return element;
}
function luminance(rgb){return rgb.map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);}
function darkColor(hex){
  const original=[1,3,5].map(i=>parseInt(hex.slice(i,i+2),16));
  const background=luminance([21,27,33]);
  for(let tint=0;tint<=1;tint+=.025){
    const rgb=original.map(v=>Math.round(v+(255-v)*tint));
    if((luminance(rgb)+.05)/(background+.05)>=4.2)return '#'+rgb.map(v=>v.toString(16).padStart(2,'0')).join('');
  }
  return hex;
}
function allSelection(){const enabled=effectiveLanguages();return {benchmarks:effectiveBenchmarks(),languages:state.view==='mech'?new Set(mechKeys().filter(key=>enabled.has(key))):enabled,disabled:state.disabled};}
function currentRankings(){
  return medianRankings(currentEntries(),{referenceLanguage:languageOverviewVisible()?state.languageFocus.variant:null});
}
function renderMedianRankings(){
  const preview=sourcePreview(),active=!preview&&(state.view==='rankings'||languageOverviewVisible());
  $('#median-rankings').hidden=!active;
  $('.chart-card').hidden=preview||['rankings','data'].includes(state.view);
  if($('.chart-card').hidden&&$('#expanded-chart').open)chartActions.setExpanded(false);
  if(!active)return;
  const rankings=currentRankings(),count=rankings.speed.entries.length,reference=rankings.speed.reference_language;
  const origin=reference===null?'the ratio-coordinate median':shortName(reference);
  $('#median-rankings-summary').textContent=`${count} variant${count===1?'':'s'} · ${effectiveBenchmarks().size} benchmarks · ${state.releaseYearStart}–${shownReleaseYear()}`;
  $('#ranking-origin-note').textContent=`Zero is ${origin}.`;
  $('#median-rankings-empty').textContent=reference!==null&&rankings.speed.reference===null?
    `${shortName(reference)} has no eligible measured coordinates in this selection. Adjust the year window, benchmarks, language filters or disabled programs.`:
    'No eligible measured comparisons in this selection. Adjust the year window, benchmarks, language filters or disabled programs.';
  $('#median-rankings-empty').hidden=count!==0;$('#median-ranking-cards').hidden=count===0;
  if(!count){$('#median-ranking-cards').replaceChildren();return;}
  renderRankingCharts({container:$('#median-ranking-cards'),rankings,labelFor:shortName,colorFor:displayColor,onOpenLanguage:showLanguageOverview,locTitle:metricLabel()});
}
function update(){
  if(state.view==='data'||state.view==='rankings'||sourcePreview()){
    scatterController?.destroy();scatterController=null;
    disposeChartHover?.();disposeChartHover=null;
    state.viewport=null;viewportScope=null;
  }
  benchmarkEntries=null;
  syncSampleInspector();
  model=comparison(plotData(),allSelection());
  renderYears();renderControls();
  // The inspector also renders the overview and rankings after selecting its
  // program. Avoid constructing those tables and SVGs twice in one update.
  if($('#inspector').open)renderInspector({renderRelated:false});
  renderLanguageOverview();renderMedianRankings();
  const dataView=state.view==='data',preview=sourcePreview();
  $('#sample-data').hidden=!dataView;
  const otherView=$('.chart-card').hidden;
  $('.chart-toolbar').hidden=!otherView;
  const metric=$('.loc-metric-control');
  const metricHost=otherView?$('#rankings-metric'):$('#axis-tools');
  if(metric.parentNode!==metricHost)metricHost.prepend(metric);
  metric.hidden=preview||dataView;
  const share=$('.share-view'),shareHost=otherView?$('#other-share'):$('#share-dialog');
  if(share.parentNode!==shareHost)shareHost.append(share);
  $('.method').hidden=dataView||preview;
  if(dataView)renderSampleTable();
  else if(state.view!=='rankings')renderChart();
  if(!dataView&&state.view!=='rankings'&&!languageOverviewVisible())renderTable();
  $('#selection-summary').textContent=preview?`${state.languageFocus.label} · Source preview`:`${effectiveBenchmarks().size}/${data.benchmarks.length} selected · ${familyCount(model.entries.map(e=>e.language.key))} languages · ${model.entries.length} variants · ${state.disabled.size} hidden`;
  const visible=currentEntries();
  const enabled=effectiveLanguages();
  const partial=visible.filter(partialEntry);
  $('#coverage-message').textContent=partial.length?`${partial.map(e=>`${shortName(e.language.key)} uses ${coverageLabel(e)} selected benchmarks; missing ${missingNames(e)}.`).join(' ')} Each mean uses that language's measured tests from your selection. Unavailable measurements contribute no timing or source ratio.`:'Enabled languages cover the compared benchmarks. The means give each benchmark equal weight.';
  $('#benchmark-filter-count').textContent=effectiveBenchmarks().size;
  $('#language-filter-count').textContent=familyCount(state.view==='mech'?mechKeys().filter(key=>enabled.has(key)):enabled);
  for(const button of document.querySelectorAll('[data-view]'))button.setAttribute('aria-pressed',button.dataset.view===(languageOverviewVisible()?'language':state.view));
  $('#benchmark-picker').hidden=$('#focused-benchmark').hidden=state.view!=='benchmark';
  $('#focused-benchmark').value=state.focus;
  renderPlotOptions();
  for(const [id,key] of [['fast-profile','fast'],['small-profile','small'],['show-global','global']])$('#'+id).checked=state[key];
  queueViewLink();
}
function updatePlot(){
  // Profile choices filter chart observations; layer and axis controls change presentation.
  if(state.view!=='data')renderChart();renderPlotOptions();
  for(const [id,key] of [['fast-profile','fast'],['small-profile','small'],['show-global','global']])$('#'+id).checked=state[key];
  queueViewLink();
}
function setLayerModes({samples=state.sampleMode,medians=state.medianMode,density=state.densityMode}={}){
  for(const mode of [samples,medians,density])layerPresentation(mode);
  const densityOnly=samples===state.sampleMode&&medians===state.medianMode;
  const previousDensity=state.densityMode;
  Object.assign(state,{sampleMode:samples,medianMode:medians,densityMode:density});
  // A visible density layer changes only its contrast. Keep its exact cells,
  // the foreground geometry, current hover/focus and sample handlers intact.
  if(densityOnly&&previousDensity!=='off'&&density!=='off'&&state.view!=='rankings'&&
      renderedDensityLayer?.parentNode===$('#chart')&&renderedDensityLayer.dataset.layerMode===previousDensity&&
      Math.max(290,$('#chart').clientWidth)===renderedChartWidth&&(innerWidth<=720)===renderedChartMobile){
    renderedDensityLayer.setAttribute('opacity',layerPresentation(density).opacity);
    renderedDensityLayer.setAttribute('data-layer-mode',density);
    renderPlotOptions();
    queueViewLink();
    return;
  }
  updatePlot();
}
function renderPlotOptions(){
  const samples=$('#show-samples'),medians=$('#show-medians'),density=$('#show-density'),axes=$('#chart-axes');
  const samplesNote=`Recorded runs for the selected Fastest and ${fewestName()} profiles: Off removes dots, Dim shows them faintly, Highlight shows them at full contrast. Independent of medians and density.`;
  const medianNote='Profile summaries, benchmark medians, links, labels and SD. Independent of Samples, Density and Global median & SD.';
  const densityNote=`Density of actual recorded runs in the selected Fastest and ${fewestName()} profiles, each run weighted equally. Independent of dot and median visibility and the global overlay.`;
  const axesNote='Medians fits source/profile summaries; All samples fits every recorded run and covariance envelope. Changing any layer leaves this range unchanged.';
  samples.disabled=medians.disabled=density.disabled=axes.disabled=false;
  samples.value=state.sampleMode;medians.value=state.medianMode;density.value=state.densityMode;axes.value=state.focusMeans?'means':'samples';
  $('#median-option-label').textContent=inLanguageView()?'Language median & SD':'Global median & SD';
  $('#show-global').closest('label').title='Show coordinate medians and covariance at full contrast, independently of Samples, Medians and Density.';
  for(const [input,note] of [[samples,samplesNote],[medians,medianNote],[density,densityNote],[axes,axesNote]]){
    input.closest('label').title=note;input.title=note;input.setAttribute('aria-description',note);
  }
}
function renderControls(){
  $('#loc-metric').value=state.locMetric;
  $('#source-axis-label').textContent=state.view==='rankings'?'Source metric':state.swapped?'Y axis':'X axis';
  $('#time-axis-label').textContent=state.swapped?'X axis':'Y axis';
  $('#axis-tools').classList.toggle('swapped',state.swapped);
  $('#labels').checked=state.labels;
  $('#formatted-loc-note').hidden=state.locMetric!=='formatted';
  $('#normalized-loc-note').hidden=state.locMetric!=='canonical';
  $('#source-size-note').hidden=!isSourceSizeMetric(state.locMetric)||state.locMetric==='logical';
  $('#qualified-logical-note').hidden=state.locMetric!=='logical';
  $('#small-profile-label').textContent=fewestName();
  $('#small-profile').closest('label').title=`Include ${fewestName().toLowerCase()} program samples and medians`;
  const shorter=state.locMetric==='logical'?'Fewer units':isSourceSizeMetric(state.locMetric)?'Smaller source':'Fewer lines';
  $('#plot-source-caption').textContent=state.swapped?`Faster left · ${shorter.toLowerCase()} below · log₂ axes`:`${shorter} left · faster below · log₂ axes`;
  const allowed=yearKeys(),enabled=effectiveLanguages();
  const active=document.activeElement;
  const focusAttribute=filterControls.contains(active)?['data-language','data-family','data-open-language','data-open-family','data-trait-option','data-benchmark-facet','data-spread','data-benchmark'].find(attribute=>active.hasAttribute(attribute)):null;
  const focusValue=focusAttribute?active.getAttribute(focusAttribute):null;
  const selectedBenchmarks=effectiveBenchmarks();
  $('#benchmark-groups').innerHTML=benchmarkDimensions.map(dimension=>`<fieldset class="trait-dimension"><legend>${esc(dimension.label)}</legend>${dimension.options.map(option=>{
    const count=data.benchmarks.filter(b=>state.benchmarks.has(b.key)&&matchesBenchmark(b.key,state.benchmarkFilters,dimension.key)&&benchmarkTraits[b.key]?.[dimension.key]?.includes(option.key)).length;
    return `<label class="trait-choice"><input type="checkbox" data-benchmark-facet="${dimension.key}:${option.key}" aria-label="Filter ${esc(dimension.label)}: ${esc(option.label)}" ${state.benchmarkFilters[dimension.key].has(option.key)?'checked':''}><span>${esc(option.label)}</span><small>${count}</small></label>`;
  }).join('')}${dimension.note?`<p>${esc(dimension.note)}</p>`:''}</fieldset>`).join('');
  $('#benchmark-filter-status').textContent=`${selectedBenchmarks.size} matching benchmarks`;
  $('#clear-benchmark-filters').disabled=!benchmarkDimensions.some(({key})=>state.benchmarkFilters[key].size);
  $('#benchmark-controls').innerHTML=data.benchmarks.map(b=>{
    const matches=matchesBenchmark(b.key,state.benchmarkFilters);
    return `<div class="control-row ${matches?'':'benchmark-excluded'}"><input type="checkbox" data-benchmark="${b.key}" aria-label="Include ${esc(b.title)}" ${selectedBenchmarks.has(b.key)?'checked':''} ${matches?'':'disabled'}><button class="benchmark-name ${state.focus===b.key&&state.view==='benchmark'?'active':''}" data-inspect-benchmark="${b.key}">${esc(b.title)}</button></div>`;
  }).join('');
  const languageRow=(l,child=false)=>sourceOnly(l)?
    `<div class="control-row"><button class="language-name preview-language ${focusKeys().has(l.key)?'active':''}" data-open-language="${esc(l.key)}" title="${esc(l.coverage_note??'Browse source programs')}"><span class="color-key" style="${colorKeyStyle(l.key)}"></span><span>${esc(shortName(l.key))}<small class="release-label">${l.release_year}</small><small class="coverage-label">Source preview</small></span></button></div>`:
    `<div class="control-row ${child?'variant-row':''} ${allowed.has(l.key)?'':'year-excluded'} ${matchesTraits(traits.get(l.key),state.traits)?'':'trait-excluded'}"><input type="checkbox" data-language="${l.key}" aria-label="Include ${esc(shortName(l.key))}" ${enabled.has(l.key)?'checked':''} ${!matchesTraits(traits.get(l.key),state.traits)||!allowed.has(l.key)||state.view==='mech'&&!isMechLanguage(l.key)?'disabled':''}><button class="language-name ${child?'':'family-name'} ${focusKeys().has(l.key)?'active':''}" data-open-language="${l.key}" title="Open ${esc(shortName(l.key))} timings and programs"><span class="color-key" style="${colorKeyStyle(l.key)}"></span><span>${esc(child?(l.variant_label??shortName(l.key)):shortName(l.key))}${child?'':`<small class="release-label">${l.release_year}</small>`}${l.timed_benchmarks.length<10?`<small class="coverage-label" title="${esc(l.coverage_note??'Incomplete measured coverage')}">${l.timed_benchmarks.length}/10 admitted</small>`:''}</span></button><button class="spread-toggle" data-spread="${l.key}" aria-label="Toggle ${esc(shortName(l.key))} standard deviation" aria-pressed="${state.ellipses.has(l.key)}" title="${esc(shortName(l.key))}: standard-deviation ellipses" ${!enabled.has(l.key)||state.view==='mech'&&!isMechLanguage(l.key)?'disabled':''}><svg viewBox="0 0 28 18" aria-hidden="true"><ellipse cx="14" cy="9" rx="11" ry="5.5" transform="rotate(-22 14 9)" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="14" cy="9" r="1.5" fill="currentColor"/></svg></button></div>`;
  $('#language-controls').innerHTML=families().map(family=>{
    if(family.members.length===1)return `<div class="language-family" data-language-family="${family.key}">${languageRow(family.members[0])}</div>`;
    const eligible=family.members.filter(l=>matchesTraits(traits.get(l.key),state.traits)&&allowed.has(l.key)&&(state.view!=='mech'||isMechLanguage(l.key))),count=eligible.filter(l=>enabled.has(l.key)).length;
    const expanded=!state.collapsedFamilies.has(family.key),first=family.members[0];
    return `<div class="language-family" data-language-family="${family.key}"><div class="control-row family-row ${eligible.length?'':'year-excluded'}"><input type="checkbox" data-family="${family.key}" aria-label="Include all ${esc(family.label)} variants" ${count&&count===eligible.length?'checked':''} ${eligible.length?'':'disabled'}><button class="language-name family-name ${family.members.some(l=>focusKeys().has(l.key))?'active':''}" data-open-family="${family.key}" title="Open all ${esc(family.label)} execution variants"><span class="color-key" style="${colorKeyStyle(first.key)}"></span><span>${esc(family.label)}<small class="release-label">${first.release_year}</small></span></button><button class="family-disclosure" data-toggle-family="${family.key}" aria-label="${expanded?'Collapse':'Expand'} ${esc(family.label)} variants" aria-expanded="${expanded}" aria-controls="variants-${family.key}"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3 10 8 5 13"/></svg></button></div><div class="family-variants" id="variants-${family.key}" ${expanded?'':'hidden'}>${family.members.map(l=>languageRow(l,true)).join('')}</div></div>`;
  }).join('');
  filterLanguageList();
  for(const input of document.querySelectorAll('[data-family]')){
    const family=families().find(f=>f.key===input.dataset.family);
    const eligible=family.members.filter(l=>matchesTraits(traits.get(l.key),state.traits)&&allowed.has(l.key)&&(state.view!=='mech'||isMechLanguage(l.key))),count=eligible.filter(l=>enabled.has(l.key)).length;
    input.indeterminate=count>0&&count<eligible.length;
  }
  $('#language-groups').innerHTML=traitDimensions.map(dimension=>`<fieldset class="trait-dimension"><legend>${esc(dimension.label)}</legend>${dimension.options.map(option=>{
    const count=data.languages.filter(l=>allowed.has(l.key)&&state.languages.has(l.key)&&matchesTraits(traits.get(l.key),state.traits,dimension.key)&&traits.get(l.key)[dimension.key].has(option.key)).length;
    return `<label class="trait-choice"><input type="checkbox" data-trait-dimension="${dimension.key}" data-trait-option="${dimension.key}:${option.key}" aria-label="Filter ${esc(dimension.label)}: ${esc(option.label)}" ${state.traits[dimension.key].has(option.key)?'checked':''} ${state.view==='mech'?'disabled':''}><span>${esc(option.label)}</span><small>${count}</small></label>`;
  }).join('')}${dimension.note?`<p>${esc(dimension.note)}</p>`:''}</fieldset>`).join('');
  $('#trait-filter-status').textContent=`${enabled.size} matching variants`;
  $('#clear-traits').disabled=state.view==='mech'||!traitDimensions.some(({key})=>state.traits[key].size);
  if(focusAttribute)filterControls.querySelector(`[${focusAttribute}="${focusValue}"]`)?.focus({preventScroll:true});
}
function filterLanguageList(){
  const term=($('#search').value??'').trim().toLowerCase();
  for(const family of document.querySelectorAll('[data-language-family]'))
    family.hidden=!!term&&!family.textContent.toLowerCase().includes(term);
}
function currentEntries(){
  if(state.view!=='benchmark')return model.entries;
  if(benchmarkEntries===null)benchmarkEntries=effectiveBenchmarks().has(state.focus)?
    comparison(plotData(),{benchmarks:new Set([state.focus]),languages:effectiveLanguages(),disabled:state.disabled}).entries:[];
  return benchmarkEntries;
}
function currentSampleInputs(entries=currentEntries()){
  if(!sampleInputsByEntries.has(entries))sampleInputsByEntries.set(entries,new Map());
  const profiles=sampleInputsByEntries.get(entries),key=(state.fast?1:0)|(state.small?2:0);
  if(profiles.has(key))return profiles.get(key);
  // Profile selection chooses the observations; layer contrast only changes
  // their presentation. Shared endpoints and timing aliases are deduplicated
  // by recordedSamplePoints before both the dots and density consume them.
  const languageView=inLanguageView(),selectedKeys=focusKeys();
  const inputs=recordedSamplePoints(entries,{disabled:state.disabled,programsForInput:(input,entry)=>{
    const endpoints=[state.fast?input.fast:null,state.small?input.small:null].filter(Boolean);
    const programs=languageView&&selectedKeys.has(entry.language.key)?benchmarkPrograms(input.benchmark.key,entry.language.key):input.programs;
    return programs.filter(program=>program.language===entry.language.key&&program.benchmark===input.benchmark.key)
      .map(sampleProgram).filter(program=>endpoints.some(endpoint=>program.key===endpoint.key||
        program.seconds===endpoint.seconds&&program.loc===endpoint.loc));
  }});
  profiles.set(key,inputs);
  return inputs;
}
function selectedPlotDomain(focusMeans=state.focusMeans){
  const metricDomain=metric=>inLanguageView()?languageViewDomain(metric,focusMeans):
    state.languageFocus?.comparisonProgram?sourceComparisonDomain(metric,focusMeans):chartDomain(axisData(data,metric),{...state,focusMeans,benchmarks:effectiveBenchmarks()});
  const domains=sourceMetricKeys.map(metric=>[metric,metricDomain(metric)]),selected=domains.find(([metric])=>metric===state.locMetric)[1];
  // Each source measure has its own denominator and candidates. Use the same
  // time extent across all measures, including any newly selected endpoints.
  return {...selected,yMin:Math.min(...domains.map(([,d])=>d.yMin)),yMax:Math.max(...domains.map(([,d])=>d.yMax))};
}
function densityField(inputs,domain){
  if(densityCache?.inputs!==inputs)densityCache={inputs,points:sampleDensityPoints(inputs),fields:new Map()};
  const key=JSON.stringify([domain.xMin,domain.xMax,domain.yMin,domain.yMax]);
  if(!densityCache.fields.has(key)){
    if(densityCache.fields.size===4)densityCache.fields.delete(densityCache.fields.keys().next().value);
    densityCache.fields.set(key,densityGrid(densityCache.points,domain));
  }
  return densityCache.fields.get(key);
}
function transpose({xMin,xMax,yMin,yMax}){
  return {xMin:yMin,xMax:yMax,yMin:xMin,yMax:xMax};
}
function currentDensityField(){
  const domain=state.viewport&&state.swapped?transpose(state.viewport):state.viewport;
  return densityField(currentSampleInputs(),domain??selectedPlotDomain());
}
function currentGlobalStatistics(entries=currentEntries()){
  if(!globalStatisticsByEntries.has(entries))globalStatisticsByEntries.set(entries,globalStatistics(entries));
  return globalStatisticsByEntries.get(entries);
}
function openPoint(info){
  writeViewLink({force:true});
  closeFilterDrawer();
  const explicit=catalogProgram(info.program);
  state.detail={language:explicit?.language??info.language,benchmark:explicit?.benchmark??info.benchmark??state.focus,kind:info.kind??'fast',
    program:info.program??null,aggregate:!!info.aggregate,file:0};
  if(!benchmark(state.detail.benchmark))state.detail.benchmark=data.benchmarks[0].key;
  if(!explicit&&!benchmark(state.detail.benchmark).groups.some(g=>g.language===state.detail.language))state.detail.benchmark=data.benchmarks.find(b=>b.groups.some(g=>g.language===state.detail.language)).key;
  if(state.languageFocus&&focusKeys().has(state.detail.language)){
    state.languageFocus.program=selectedProgram()?.key??null;
    state.languageFocus.variant=state.detail.language;state.languageFocus.benchmark=state.detail.benchmark;
  }
  renderInspector();
  if(!$('#inspector').open){
    $('#chart-detail-layout').classList.add('inspector-open');
    $('#inspector').show();
    if(state.view!=='data')renderChart();
  }
  if(state.view==='data')$('#data-inspector-host').scrollIntoView({block:'nearest'});
  if(sourcePreview()){
    $('#inspector').scrollTop=0;
    $('#inspector').scrollIntoView({block:'nearest'});
  }
  clearHoverDetails();
  $('#close-inspector').focus({preventScroll:true});
  queueViewLink({push:true});
}
function closeInspector(){
  $('#inspector').close();
  $('#chart-detail-layout').classList.remove('inspector-open');
  if(state.view!=='data')renderChart();
  queueViewLink();
}
function clearHoverDetails(){
  const details=$('#hover-details');
  const message='Pinch to zoom · Drag or scroll to pan · Select a point for details';
  if(details.textContent!==message)details.textContent=message;
  if(details.classList.contains('active'))details.classList.remove('active');
}
function showHoverDetails(description){
  const details=$('#hover-details');
  if(details.textContent!==description)details.textContent=description;
  if(!details.classList.contains('active'))details.classList.add('active');
}
function renderChart(){
  scatterController?.destroy();scatterController=null;
  disposeChartHover?.();disposeChartHover=null;
  // The Rankings tab has no visible scatter plot. Rebuild it when that view
  // is shown again, including any selection changes made while it was hidden.
  if(state.view==='rankings'||sourcePreview())return;
  // Cached circles must not keep a retired plot, its handlers or its sibling
  // SVG tree alive. They are attached only to the current visible sample layer.
  if(renderedSamplePlot){
    for(const group of renderedSamplePlot.children)group.replaceChildren();
    renderedSamplePlot.replaceChildren();renderedSamplePlot=null;
  }
  const svg=$('#chart');svg.replaceChildren();renderedDensityLayer=null;
  const languageView=inLanguageView(),selectedKeys=focusKeys();
  svg.classList.remove('median-focus');
  delete svg.dataset.highlightLanguage;svg.onpointerleave=null;clearHoverDetails();
  const entries=currentEntries(),isMech=state.view==='mech',single=state.view==='benchmark',density=densityVisible();
  const selectedComparison=state.languageFocus?.comparison?catalogProgram(state.languageFocus.comparisonProgram):null;
  const pairComparison=state.languageFocus?.comparisonLanguage&&state.languageFocus.comparison&&!single;
  const sampleInputs=currentSampleInputs(entries);
  const layers=chartLayerState({samples:state.sampleMode,medians:state.medianMode,density:state.densityMode,fast:state.fast,small:state.small,global:state.global,sampleCount:sampleInputs.length,entryCount:entries.length});
  const rawSamples=layers.showSamples?sampleInputs:[];
  const selectedBenchmarks=effectiveBenchmarks();
  $('#chart-title').textContent=pairComparison?`${shortName(state.languageFocus.variant)} and ${shortName(state.languageFocus.comparisonLanguage)} · ${selectedBenchmarks.size} shared benchmarks`:languageView?`${state.languageFocus.label} across selected benchmarks`:single?benchmark(state.focus).title:isMech?'Mech across selected benchmarks':`${selectedBenchmarks.size} selected benchmark${selectedBenchmarks.size===1?'':'s'}`;
  if(!pairComparison&&!languageView&&!single&&!isMech)$('#chart-title').textContent=state.swapped?'Time vs. source size':'Source size vs. time';
  if(isMech){
    $('#chart-subtitle').innerHTML=mechKeys().map(key=>`<span class="mech-mode-key" data-mode-key="${key}" style="color:${displayColor(key)}"><svg width="22" height="8" viewBox="0 0 22 8" aria-hidden="true"><line x1="0" y1="4" x2="22" y2="4" stroke="currentColor" stroke-width="2.5" ${lineDash(key)?`stroke-dasharray="${lineDash(key)}"`:''}/></svg>${esc(language(key).variant_label)}</span>`).join('')+'<span>Benchmark endpoints</span>';
  }else{
    const selectedSource=state.languageFocus?.comparison?catalogProgram(state.languageFocus.comparisonProgram):null;
    $('#chart-subtitle').textContent=languageView?'Highlighted program medians, individual runs and benchmark covariance · other languages provide context':single?`${selectedSource?`${selectedSource.id} · selected source · `:''}${benchmark(state.focus).workload}`:entries.some(partialEntry)?'Equal-weight geometric means · partial suites labelled n/selected':'Equal-weight geometric means · selected benchmark subset';
  }
  const empty=layers.empty;
  $('#export').disabled=!sampleInputs.length;
  $('#empty-state').hidden=!empty;
  $('#empty-state').textContent=single&&!selectedBenchmarks.has(state.focus)?'Include this benchmark and adjust its category filters to show it on the chart.':!selectedBenchmarks.size?'Select a benchmark or clear its category filters.':!state.fast&&!state.small?`Select Fastest or ${fewestName()} to show their samples, medians and density.`:entries.length&&!layers.showSamples&&!layers.showMedians&&!layers.showDensity&&!layers.showGlobal?'Enable Global median & SD, or choose Dim or Highlight for Samples, Medians or Density.':state.languages.size&&!allSelection().languages.size?'No enabled languages match this release-year window. Adjust either handle or choose All years.':`No eligible measured ${metricName()} comparisons. Missing counts are unavailable; enable a language or restore its programs.`;
  const width=Math.max(290,svg.clientWidth);
  const height=standaloneChart||$('#expanded-chart').open?Math.max(260,$('#chart-wrap').clientHeight):
    innerWidth<=720?Math.max(330,width*.86):Math.min(690,Math.max(440,width*.59));
  renderedChartWidth=width;renderedChartHeight=height;renderedChartMobile=innerWidth<=720;
  svg.setAttribute('viewBox',`0 0 ${width} ${height}`);svg.style.aspectRatio=`${width}/${height}`;
  const margins={left:width<540?82:88,right:25,top:30,bottom:72};
  const w=width-margins.left-margins.right,h=height-margins.top-margins.bottom;
  const visibleKinds=['fast','small'].filter(k=>state[k]);
  const overlayEntries=!layers.showGlobal?[]:languageView?
    entries.filter(e=>selectedKeys.has(e.language.key)).map(entry=>({entry,statistics:languageMedianStatistics(entry)})):
    [{entry:null,statistics:currentGlobalStatistics(entries)}];
  const globalNote=$('#global-statistics-note');
  globalNote.classList.toggle('inactive',!layers.showGlobal||empty);
  globalNote.setAttribute('aria-hidden',!layers.showGlobal||empty);
  globalNote.innerHTML=languageView?'Language coordinate medians · 1σ / 2σ covariance across measured benchmarks · run-to-run SD is in the timings table':`Global median: <span style="color:#edf3f6;opacity:${state.fast?1:.4}">Fastest</span> / <span style="color:#f6c04e;opacity:${state.small?1:.4}">${fewestName()}</span> · 1σ / 2σ covariance · <span class="global-count">${entries.length}</span> visible variants`;
  const shapes=[];
  if(layers.showMedians&&!single)for(const sigma of [2,1])for(const entry of entries)if(state.ellipses.has(entry.language.key)&&!(languageView&&state.global&&selectedKeys.has(entry.language.key)))for(const kind of visibleKinds){
    const region=(sigma===2?entry.spread2:entry.spread)[kind];if(region)shapes.push({entry,kind,region,sigma});
  }
  const scope=JSON.stringify([state.locMetric,state.view,single?state.focus:[...selectedBenchmarks].sort(),
    languageView?[...selectedKeys].sort():null,state.languageFocus?.comparisonProgram??null]);
  const viewportKey=scope+':'+state.focusMeans;
  if(viewportScope!==null&&viewportScope!==viewportKey)state.viewport=null;
  viewportScope=viewportKey;
  const framing=focusMeans=>{
    const key=scope+':'+focusMeans;
    if(!domains.has(key))domains.set(key,selectedPlotDomain(focusMeans));
    return domains.get(key);
  };
  const orient=domain=>state.swapped?transpose(domain):domain;
  const fitted=orient(framing(state.focusMeans)),limits=orient(framing(false));
  state.viewport=clampScatterDomain(state.viewport,limits,fitted);
  currentDomain=state.viewport??fitted;
  for(const id of ['zoom-in','zoom-out','zoom-reset'])$('#'+id).disabled=empty;
  $('#zoom-reset').disabled=empty||!state.viewport;
  svg.dataset.locMetric=state.locMetric;
  const bounds={width,height,...margins,w,h};
  const coordinates=scatterCoordinates(currentDomain,bounds);
  const X=p=>coordinates.x(Math.log2(state.swapped?p.y:p.x));
  const Y=p=>coordinates.y(Math.log2(state.swapped?p.x:p.y));
  const inFrame=(x,y)=>x>=margins.left&&x<=margins.left+w&&y>=margins.top&&y<=margins.top+h;
  const defs=node('defs',{},svg),clip=node('clipPath',{id:'plot-clip'},defs);
  node('rect',{x:margins.left,y:margins.top,width:w,height:h},clip);
  const baselineClip=node('clipPath',{id:'baseline-clip'},defs);
  const baselineX=coordinates.x(0),baselineY=coordinates.y(0);
  node('rect',{x:baselineX,y:margins.top,width:Math.max(0,margins.left+w-baselineX),height:Math.max(0,baselineY-margins.top)},baselineClip);
  let heatContent=null;
  $('#density-legend').hidden=!density;
  if(density){
    const field=densityField(sampleInputs,orient(currentDomain));
    const heat=node('g',{class:'density-field','clip-path':'url(#plot-clip)','pointer-events':'none',opacity:layers.densityLayer.opacity,
      'data-layer':'density','data-layer-mode':state.densityMode,'data-density-variants':field.variants,'data-density-runs':field.runs,'data-density-programs':field.programs,'data-density-peak':field.peak},svg);
    renderedDensityLayer=heat;
    heatContent=node('g',{},heat);
    const stops=[[21,27,33],[30,92,122],[48,176,160],[246,192,78]];
    const color=value=>{
      const scaled=field.peak?Math.sqrt(value/field.peak)*3:0,index=Math.min(2,Math.floor(scaled)),fraction=scaled-index;
      return `rgb(${stops[index].map((v,i)=>Math.round(v+(stops[index+1][i]-v)*fraction)).join(',')})`;
    };
    const columns=state.swapped?field.rows:field.columns,rows=state.swapped?field.columns:field.rows;
    for(const cell of field.cells){
      const column=state.swapped?cell.row:cell.column,row=state.swapped?cell.column:cell.row;
      node('rect',{x:margins.left+column*w/columns,y:margins.top+h-(row+1)*h/rows,
        width:w/columns+.25,height:h/rows+.25,fill:color(cell.value),'data-density-cell':`${column}:${row}`},heatContent);
    }
    $('#density-population').textContent=field.runs?`${field.runs} recorded runs · ${field.programs} measured programs · ${field.variants} variants · equal run weights · smoothing ${summaryNumber(field.bandwidth_x)} × ${summaryNumber(field.bandwidth_y)} log₂ doublings. Relative intensity; dot visibility does not change density.`:'No recorded runs in the current data selection.';
  }
  const axes=node('g',{'data-layer':'axes','pointer-events':'none'},svg);
  function updateTicks(domain,interactive=false){
    axes.replaceChildren();
    for(const [key,value] of Object.entries(domain))svg.dataset[key]=value;
    const c=scatterCoordinates(domain,bounds),zoomed=interactive||!!state.viewport;
    const tick=(axis,min,max,pixels,coordinate)=>{
      const horizontal=axis==='x';
      const step=tickStep(max-min,pixels,horizontal?64:30,zoomed);
      const precision=Math.max(1,Math.ceil(-Math.log10(step))+1);
      for(let exponent=Math.ceil(min/step)*step;exponent<=max;exponent+=step){
        const value=2**exponent,at=coordinate(exponent);
        const label=value>=10000?'2^'+Number(exponent.toFixed(3)):value.toFixed(Number.isInteger(value)?1:precision)+'×';
        const line=horizontal?{x1:at,x2:at,y1:margins.top,y2:margins.top+h}:
          {x1:margins.left,x2:margins.left+w,y1:at,y2:at};
        node('line',{...line,class:'grid-line','data-axis':axis,'data-exponent':exponent},axes);
        text(axes,label,horizontal?Math.min(at,width-4-label.length*3.6):margins.left-12,
          horizontal?margins.top+h+23:at+5,{class:'tick','text-anchor':horizontal?'middle':'end'});
      }
    };
    tick('x',domain.xMin,domain.xMax,w,c.x);
    tick('y',domain.yMin,domain.yMax,h,c.y);
  }
  updateTicks(currentDomain);
  const sourceTitle=`${metricUnit()} / fewest · log₂`;
  const timeTitle=width<540?'Time / fastest · log₂':'Time / fastest median · log₂';
  const [xTitle,yTitle]=state.swapped?[timeTitle,sourceTitle]:[sourceTitle,timeTitle];
  text(svg,xTitle,margins.left+w/2,height-17,{class:'axis-title','text-anchor':'middle'});
  svg.setAttribute('aria-label',`${metricLabel()} and elapsed time. ${xTitle} horizontally, ${yTitle} vertically`);
  text(svg,yTitle,0,0,{class:'axis-title','text-anchor':'middle',transform:`translate(14 ${margins.top+h/2}) rotate(-90)`});
  if(empty)return;
  const plot=node('g',{},node('g',{'clip-path':'url(#plot-clip)'},svg));
  const samplePlot=node('g',{'data-layer':'samples','data-layer-mode':state.sampleMode,opacity:layers.sampleLayer.opacity,style:'--chart-opacity:1'},plot);
  renderedSamplePlot=samplePlot;
  const sampleRecords=new Map();
  const medianPlot=node('g',{'data-layer':'medians','data-layer-mode':state.medianMode,opacity:layers.medianLayer.opacity},plot);
  const globalPlot=node('g',{'data-layer':'global','data-layer-mode':layers.showGlobal?'highlight':'off',opacity:layers.globalLayer.opacity},plot);
  const globalRegions=node('g',{class:'global-regions','pointer-events':'none'},globalPlot);
  if(layers.showGlobal)for(const {entry,statistics} of overlayEntries)for(const kind of visibleKinds)for(const sigma of [2,1]){
    if(entry&&!state.ellipses.has(entry.language.key))continue;
    const region=(sigma===2?statistics[kind]?.spread2:statistics[kind]?.spread);if(!region)continue;
    const color=entry?displayColor(entry.language.key):kind==='fast'?'#edf3f6':'#f6c04e';
    node('path',{d:region.boundary.map((p,i)=>`${i?'L':'M'}${X(p)},${Y(p)}`).join(' ')+'Z',
      class:'global-spread','data-global-profile':kind,'data-global-sigma':sigma,
      fill:color,'fill-opacity':sigma===2?.025:.065,
      stroke:color,'stroke-opacity':sigma===2?.4:.85,
      'stroke-width':sigma===2?1:1.5,'stroke-dasharray':sigma===2?'2 5':kind==='small'?'6 4':null,
      'clip-path':languageView?null:'url(#baseline-clip)',
      'aria-label':`${entry?shortName(entry.language.key):'Global'} ${kind==='fast'?'fastest':fewestName().toLowerCase()} ${sigma}σ covariance across ${region.n} ${languageView?'benchmarks':'visible execution variants'}`},globalRegions);
  }
  const hoverSpreads=node('g',{class:'hover-spreads'},medianPlot);
  const lineLabels=[],labelObstacles=[],hitPoints=[],hitLines=[];
  const piecesByLanguage=new Map();
  let chartPieces=[];
  let pointerHover=null,focusHover=null,highlightedLanguage,hoverFrame=null,hoverDisposed=false;
  const hoverRegions=new Map();
  const toggle=(piece,name,on)=>{if(piece.classList.contains(name)!==on)piece.classList.toggle(name,on);};
  function updateHighlight(){
    const key=pointerHover?.language??focusHover?.language??null;
    if(key===highlightedLanguage)return;
    const previous=highlightedLanguage;
    highlightedLanguage=key;
    if(key)svg.dataset.highlightLanguage=key;else delete svg.dataset.highlightLanguage;
    // A child cannot brighten above its layer's Dim opacity. Lift only an
    // already-visible sample layer during hover/focus; restore it on exit.
    if(Boolean(previous)!==Boolean(key)){
      samplePlot.setAttribute('opacity',key&&layers.showSamples?1:layers.sampleLayer.opacity);
      // One inherited value replaces a style write to every recorded run.
      samplePlot.style.setProperty('--chart-opacity',key?layers.sampleLayer.opacity:1);
    }
    hoverSpreads.replaceChildren();
    if(layers.showMedians&&key&&!single&&!state.ellipses.has(key)){
      if(!hoverRegions.has(key)){
        const regions=[],entry=entries.find(item=>item.language.key===key);
        if(entry)for(const sigma of [2,1])for(const kind of visibleKinds){
          const region=(sigma===2?entry.spread2:entry.spread)[kind];
          if(region)regions.push(drawSpread({entry,kind,region,sigma},null,true));
        }
        hoverRegions.set(key,regions);
      }
      for(const region of hoverRegions.get(key))hoverSpreads.append(region);
    }
    // Once hover is active, only the old and new languages change. The node
    // index is built once per render, outside pointer/focus handlers.
    const pieces=previous&&key?[...(piecesByLanguage.get(previous)??[]),...(piecesByLanguage.get(key)??[])]:chartPieces;
    for(const {piece,language:pieceLanguage,sample,crowded} of pieces){
      const selected=key?pieceLanguage===key:languageView&&selectedKeys.has(pieceLanguage);
      toggle(piece,'chart-dimmed',(!!key||languageView)&&!selected);
      if(sample)toggle(piece,'sample-highlighted',selected);
      if(crowded)toggle(piece,'label-revealed',selected);
    }
  }
  let pendingPointer=null;
  function flushHover(){
    hoverFrame=null;
    if(hoverDisposed)return;
    // Resolve only the final pointer position, before changing SVG styles.
    pointerHover=pendingPointer?.resolve(pendingPointer.event)??null;
    updateHighlight();
    const active=pointerHover??focusHover;
    if(active)showHoverDetails(active.description);else clearHoverDetails();
  }
  function queueHover(){if(!hoverDisposed&&hoverFrame===null)hoverFrame=requestAnimationFrame(flushHover);}
  function highlightPointer(event,key,description){
    if(event.pointerType==='touch'||svg.getAttribute('data-gesturing')!==null)return;
    pendingPointer={resolve:typeof key==='function'?key:()=>({language:key,description}),event:{clientX:event.clientX,clientY:event.clientY}};
    queueHover();
  }
  function clearHover(){pendingPointer=null;queueHover();}
  function focusHighlight(language,description){focusHover={language,description};queueHover();}
  function clearFocus(){focusHover=null;queueHover();}
  disposeChartHover=()=>{hoverDisposed=true;if(hoverFrame!==null)cancelAnimationFrame(hoverFrame);hoverFrame=null;pendingPointer=pointerHover=focusHover=null;};
  svg.onpointerleave=clearHover;
  function pointerPosition(event){
    const transform=svg.getScreenCTM();if(!transform)return null;
    const pointer=svg.createSVGPoint();pointer.x=event.clientX;pointer.y=event.clientY;
    return pointer.matrixTransform(transform.inverse());
  }
  function closestMarker(event,fallback){
    const position=pointerPosition(event);if(!position)return fallback;
    let chosen=fallback,distance=Math.hypot(position.x-fallback.x,position.y-fallback.y);
    for(const point of hitPoints){
      if(point.faint!==fallback.faint)continue;
      const dx=position.x-point.x,dy=position.y-point.y,d=Math.hypot(dx,dy);
      const inside=point.kind==='small'?Math.abs(dx)<=point.size+.7&&Math.abs(dy)<=point.size+.7:d<=point.size+.7;
      if(inside&&d<distance-.25){chosen=point;distance=d;}
    }
    return chosen;
  }
  function closestLine(event,fallback){
    const position=pointerPosition(event);if(!position)return fallback;
    const distance=line=>{
      const dx=line.b.x-line.a.x,dy=line.b.y-line.a.y;
      const t=Math.max(0,Math.min(1,((position.x-line.a.x)*dx+(position.y-line.a.y)*dy)/(dx*dx+dy*dy)));
      return Math.hypot(position.x-line.a.x-t*dx,position.y-line.a.y-t*dy);
    };
    let chosen=fallback,nearest=distance(fallback);
    for(const line of hitLines){const d=distance(line);if(d<nearest-.25){chosen=line;nearest=d;}}
    return chosen;
  }
  function drawSpread({entry,kind,region,sigma},parent=medianPlot,hover=false){
    const d=region.boundary.map((p,i)=>`${i?'L':'M'}${X(p)},${Y(p)}`).join(' ')+'Z';
    return node('path',{d,fill:displayColor(entry.language.key),'fill-opacity':sigma===2?(kind==='fast'?.035:.018):(kind==='fast'?.10:.05),
      stroke:displayColor(entry.language.key),'stroke-opacity':sigma===2?.3:.6,'stroke-width':sigma===2?.9:1.2,
      'stroke-dasharray':sigma===2?'2 5':kind==='small'?'5 4':lineDash(entry.language.key),class:'spread-area',
      'clip-path':languageView?null:'url(#baseline-clip)',
      'data-chart-language':entry.language.key,'data-spread-language':entry.language.key,'data-spread-profile':kind,'data-spread-sigma':sigma,
      'data-hover-spread':hover?'true':null,
      'aria-label':`${shortName(entry.language.key)} ${kind==='fast'?'fastest':fewestName().toLowerCase()} ${sigma}σ covariance area across ${region.n} benchmarks`},parent);
  }
  for(const shape of shapes)drawSpread(shape);
  // Wide line hover targets sit below every marker, preserving point clicks.
  const connectorHits=node('g',{class:'connector-hit-regions'},medianPlot);
  function marker(point,entry,kind,{faint=false,mean=false,program=null,benchmarkKey=null,label=null}={}){
    if(!layers.showMedians)return null;
    const color=displayColor(entry.language.key),size=faint?3.3:mean?state.ellipses.has(entry.language.key)?8.5:7.2:7;
    const attrs={fill:color,stroke:mean&&state.ellipses.has(entry.language.key)?'#f3f3e6':color,'stroke-width':mean?1:.7,
      opacity:1,class:`endpoint ${mean?'mean-mark':''}`,'data-language':entry.language.key,'data-profile':kind,
      'data-chart-language':entry.language.key,style:'--chart-opacity:1',
      'data-program':program?.key??null,'data-mean':mean?'true':null,'data-profile-median':'true',tabindex:0,role:'button'};
    const name=label??`${shortName(entry.language.key)} · ${kind==='fast'?'fastest':fewestName().toLowerCase()}`;
    const description=program?`${name}\n${benchmark(benchmarkKey).title} · ${program.loc} ${metricUnit()} · ${seconds(program.seconds)}\n${program.samples.length} ${program.timing_alias_of?'shared timing samples':'timing samples'}`:`${name}\n${ratio(point.x)} ${metricUnit()} · ${ratio(point.y)} time\n${coverageLabel(entry)} selected benchmarks${partialEntry(entry)?` · missing ${missingNames(entry)}`:''}`;
    attrs['aria-label']=description.replaceAll('\n',', ');
    const mark=kind==='small'?node('rect',{...attrs,x:X(point)-size,y:Y(point)-size,width:size*2,height:size*2},medianPlot):node('circle',{...attrs,cx:X(point),cy:Y(point),r:size},medianPlot);
    if(!faint)labelObstacles.push({x:X(point)-size-2,y:Y(point)-size-2,width:size*2+4,height:size*2+4});
    const info={language:entry.language.key,kind,program:program?.key,benchmark:benchmarkKey,aggregate:mean};
    const hit={x:X(point),y:Y(point),size,faint,kind,info,description};
    if(inFrame(hit.x,hit.y))hitPoints.push(hit);
    else mark.setAttribute('tabindex','-1');
    // Dense means can overlap. Pick the closest visible center within that
    // marker layer instead of whichever SVG element happens to be on top.
    mark.addEventListener('click',event=>openPoint(closestMarker(event,hit).info));
    mark.addEventListener('keydown',event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();openPoint(info);}});
    const hover=event=>highlightPointer(event,position=>{const nearest=closestMarker(position,hit);return {language:nearest.info.language,description:nearest.description};});
    mark.addEventListener('pointerenter',hover);mark.addEventListener('pointermove',hover);
    mark.addEventListener('pointerleave',clearHover);
    mark.addEventListener('focus',()=>focusHighlight(entry.language.key,description));
    mark.addEventListener('blur',clearFocus);
    return mark;
  }
  function pair(entry,fast,small,{mean=false,faint=false,benchmarkKey=null,label=null}={}){
    if(!layers.showMedians)return;
    if(state.fast&&state.small&&!same(fast,small)){
      const geometry={x1:X(small),y1:Y(small),x2:X(fast),y2:Y(fast)};
      node('line',{...geometry,stroke:displayColor(entry.language.key),
        'stroke-width':mean&&isMechLanguage(entry.language.key)?2.8:1.9,'stroke-dasharray':lineDash(entry.language.key),opacity:faint?.15:1,
        class:'connector','data-chart-language':entry.language.key,style:`--chart-opacity:${faint?.15:1}`},medianPlot);
      const hit={a:{x:geometry.x1,y:geometry.y1},b:{x:geometry.x2,y:geometry.y2},language:entry.language.key,
        description:`${label??shortName(entry.language.key)}\nFastest: ${ratio(fast.x)} ${metricUnit()} · ${ratio(fast.y)} time\n${fewestName()}: ${ratio(small.x)} ${metricUnit()} · ${ratio(small.y)} time`};
      hitLines.push(hit);
      const target=node('line',{...geometry,class:'connector-hit','data-chart-language':entry.language.key,'data-connector-mean':mean},connectorHits);
      const hover=event=>highlightPointer(event,position=>{const nearest=closestLine(position,hit);return {language:nearest.language,description:nearest.description};});
      target.addEventListener('pointerenter',hover);target.addEventListener('pointermove',hover);target.addEventListener('pointerleave',clearHover);
    }
    if(state.small&&(!state.fast||!same(fast,small)))marker(small,entry,'small',{faint,mean,program:mean?null:small,benchmarkKey});
    if(state.fast)marker(fast,entry,'fast',{faint,mean,program:mean?null:fast,benchmarkKey,label});
    if(label&&!faint&&(state.fast||state.small)){
      const a=state.small?small:fast,b=state.fast?fast:small;
      lineLabels.push({label,language:entry.language.key,benchmark:benchmarkKey,a:{x:X(a),y:Y(a)},b:{x:X(b),y:Y(b)}});
    }
  }
  // Recorded runs supply the background cloud. Keep summary endpoints in Medians.
  const sampleGroups=[];
  let sampleGroup=null;
  for(const point of rawSamples){
    const {program,entry,benchmark:inputBenchmark,run:runNumber,elapsed}=point;
    // Group consecutive runs without changing their SVG paint/hit-test order.
    // Highlighting a language then updates its groups, rather than every dot.
    if(sampleGroup?.dataset.sampleLanguage!==program.language){
      sampleGroup=node('g',{class:'sample-language','data-sample-language':program.language},samplePlot);
      sampleGroups.push({piece:sampleGroup,language:program.language,sample:true,crowded:false});
    }
    // Runs share the program's actual source coordinate; no jitter or invented values.
    if(!sampleNodes.has(program.key))sampleNodes.set(program.key,new Map());
    const programNodes=sampleNodes.get(program.key);
    if(!programNodes.has(runNumber))programNodes.set(runNumber,{node:node('circle',{
      r:2.4,'stroke-width':1.15,class:'timing-run','data-sample':'true',
      'data-chart-language':program.language,'data-program':program.key,'data-timing-run':runNumber,
      'data-run-seconds':elapsed,'data-observation-source':timingOwner(program),tabindex:0,role:'button'})});
    const cached=programNodes.get(runNumber),run=cached.node,x=X(point),y=Y(point),color=displayColor(entry.language.key);
    const tabIndex=inFrame(x,y)?0:-1;
    if(cached.tabIndex!==tabIndex){run.setAttribute('tabindex',tabIndex);cached.tabIndex=tabIndex;}
    if(cached.x!==x){run.setAttribute('cx',x);cached.x=x;}
    if(cached.y!==y){run.setAttribute('cy',y);cached.y=y;}
    if(cached.color!==color){run.setAttribute('fill',color);run.setAttribute('stroke',color);cached.color=color;}
    if(cached.ratioX!==point.x){run.setAttribute('data-ratio-x',point.x);cached.ratioX=point.x;}
    if(cached.loc!==program.loc||cached.ratioY!==point.y||cached.metric!==state.locMetric){
      cached.description=`${shortName(program.language)} · ${inputBenchmark.title}\n${program.id} · run ${runNumber}: ${seconds(elapsed)} · ${program.loc} ${metricUnit()}${program.timing_alias_of?` · shared from ${program.timing_alias_of}`:''}\nRun time / fixed benchmark median baseline: ${ratio(point.y)}`;
      run.setAttribute('aria-label',cached.description.replaceAll('\n',', '));
      run.setAttribute('data-ratio-y',point.y);cached.ratioY=point.y;cached.loc=program.loc;cached.metric=state.locMetric;
    }
    sampleRecords.set(run,{point,description:cached.description});
    sampleGroup.append(run);
  }
  // Each new layer owns its current records and handlers. Reused circles carry
  // no callbacks from earlier selections, and Off attaches no sample circles.
  const sampleFor=event=>sampleRecords.get(event.target);
  const inspectSample=record=>{const {program}=record.point;openPoint({language:program.language,benchmark:program.benchmark,program:program.key});};
  const hoverSample=event=>{const record=sampleFor(event);if(record)highlightPointer(event,record.point.program.language,record.description);};
  samplePlot.addEventListener('click',event=>{const record=sampleFor(event);if(record)inspectSample(record);});
  samplePlot.addEventListener('keydown',event=>{const record=sampleFor(event);if(record&&(event.key==='Enter'||event.key===' ')){event.preventDefault();inspectSample(record);}});
  samplePlot.addEventListener('pointerover',hoverSample);
  samplePlot.addEventListener('pointerout',event=>{if(sampleFor(event))clearHover();});
  samplePlot.addEventListener('focusin',event=>{const record=sampleFor(event);if(record)focusHighlight(record.point.program.language,record.description);});
  samplePlot.addEventListener('focusout',event=>{if(sampleFor(event))clearFocus();});
  if(layers.showMedians&&(languageView||selectedComparison)){
    const seenPrograms=new Set();
    for(const {program,entry} of sampleInputs){
      if(seenPrograms.has(program.key)||!(languageView?selectedKeys.has(entry.language.key):entry.language.key===selectedComparison.language))continue;
      seenPrograms.add(program.key);
      const mark=marker(program,entry,state.fast?'fast':'small',{faint:true,program,benchmarkKey:program.benchmark,label:`${shortName(program.language)} · ${program.id} median`});
      mark.classList.add('overview-program-median');mark.removeAttribute('data-sample');
    }
  }
  for(const entry of entries){
    if(single||isMech||languageView&&selectedKeys.has(entry.language.key))for(const input of entry.inputs)pair(entry,input.fast,input.small,{benchmarkKey:input.benchmark.key,label:isMech||languageView?`${input.benchmark.title} · ${entry.language.variant_label??chartName(entry.language.key)}`:chartName(entry.language.key)});
    if(!single)pair(entry,entry.fast,entry.small,{mean:true,label:isMech?`${entry.language.execution??'AOT'} geometric mean`:meanChartName(entry)});
  }
  if(layers.showGlobal)for(const {entry,statistics} of overlayEntries)for(const kind of visibleKinds){
    if(!statistics[kind])continue;
    const statistic='median',point=statistics[kind].median,x=X(point),y=Y(point),size=8;
    const name=`${entry?shortName(entry.language.key):'Global'} ${kind==='fast'?'fastest':fewestName().toLowerCase()} median`;
    const description=`${name}\n${ratio(point.x)} ${metricUnit()} · ${ratio(point.y)} time\n${statistics[kind].n} ${languageView?'benchmarks':'visible execution variants'}, equal weight`;
    const color=entry?displayColor(entry.language.key):kind==='fast'?'#edf3f6':'#f6c04e';
    const mark=node('path',{d:`M${x},${y-size}l${size},${size}l${-size},${size}l${-size},${-size}Z`,
      class:'global-center','data-global-profile':kind,'data-global-statistic':statistic,
      'data-ratio-x':point.x,'data-ratio-y':point.y,'data-median-language':entry?.language.key??null,fill:color,
      stroke:'#151b21','stroke-width':2,tabindex:inFrame(x,y)?0:-1,role:'img','aria-label':description.replaceAll('\n',', ')},globalPlot);
    if(state.labels)text(globalPlot,`${entry?`${entry.language.variant_label??chartName(entry.language.key)} · `:''}${kind==='fast'?'Fastest':fewestName()} median`,x+12,y-12,{class:'median-label',fill:color});
    labelObstacles.push({x:x-size-3,y:y-size-3,width:2*size+6,height:2*size+6});
    const hover=event=>highlightPointer(event,entry?.language.key??null,description);
    mark.addEventListener('pointerenter',hover);mark.addEventListener('pointerleave',clearHover);
    mark.addEventListener('focus',()=>focusHighlight(entry?.language.key??null,description));
    mark.addEventListener('blur',clearFocus);
  }
  // Label only the visible profiles, not their faint benchmark samples. Prefer
  // a nearby offset along the line and avoid covering another label or marker.
  const labels=node('g',{class:'line-labels'},medianPlot),pendingLabels=[];
  for(const item of state.labels?lineLabels:[]){
    // A means-focused range can crop benchmark pairs. Keep their labels with
    // their lines rather than pinning labels for offscreen pairs to the border.
    if(Math.max(item.a.x,item.b.x)<margins.left||Math.min(item.a.x,item.b.x)>margins.left+w||
      Math.max(item.a.y,item.b.y)<margins.top||Math.min(item.a.y,item.b.y)>margins.top+h)continue;
    const label=text(labels,item.label,0,0,{class:'line-label clickable-chart-label',fill:displayColor(item.language),'data-label-language':item.language,'data-chart-language':item.language,tabindex:0,role:'button','aria-label':item.benchmark?`Inspect ${shortName(item.language)} ${benchmark(item.benchmark).title}`:`Open ${shortName(item.language)} language overview`});
    const activate=()=>item.benchmark?openPoint({language:item.language,benchmark:item.benchmark}):showLanguageOverview(item.language);
    label.addEventListener('click',activate);label.addEventListener('keydown',event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();activate();}});
    label.addEventListener('pointerenter',event=>highlightPointer(event,item.language,item.benchmark?`${shortName(item.language)} · ${benchmark(item.benchmark).title}\nClick to inspect its programs.`:`${shortName(item.language)}\nClick for all timings, programs and comparisons.`));label.addEventListener('pointerleave',clearHover);
    label.addEventListener('focus',()=>focusHighlight(item.language,item.benchmark?`${shortName(item.language)} · ${benchmark(item.benchmark).title}\nPress Enter to inspect its programs.`:`${shortName(item.language)}\nPress Enter for all timings, programs and comparisons.`));label.addEventListener('blur',clearFocus);
    pendingLabels.push({item,label});
  }
  // Attach all text, measure it together, then position it. Alternating each
  // SVG insertion/getBBox/write forces a separate layout for every label.
  const measuredLabels=pendingLabels.map(value=>({...value,box:value.label.getBBox()}));
  const placeLabel=createLabelPlacer({left:margins.left,top:margins.top,width:w,height:h,obstacles:labelObstacles});
  for(const {item,label,box} of measuredLabels){
    const lw=box.width,lh=box.height;
    const best=placeLabel(item,box);
    label.setAttribute('x',best.x-box.x);label.setAttribute('y',best.y-box.y);
    const crowded=w<500&&best.collisions>0;
    label.classList.toggle('label-crowded',crowded);
    const nearest={x:Math.max(best.x,Math.min(best.x+lw,best.anchor.x)),y:Math.max(best.y,Math.min(best.y+lh,best.anchor.y))};
    if(Math.hypot(nearest.x-best.anchor.x,nearest.y-best.anchor.y)>19){
      const guide=node('line',{x1:best.anchor.x,y1:best.anchor.y,x2:nearest.x,y2:nearest.y,stroke:displayColor(item.language),class:'label-guide','data-chart-language':item.language},labels);
      guide.classList.toggle('label-crowded',crowded);
      labels.insertBefore(guide,label);
    }
  }
  if(single){
    const baseline=plotData().benchmarks.find(b=>b.key===state.focus);
    text(svg,`1× = ${baseline.baseline_loc??'—'} ${metricUnit()} · ${seconds(baseline.baseline_seconds)}`,margins.left,16,{class:'chart-symbol-legend'});
  }
  else if(shapes.length){
    const counts=shapes.map(s=>s.region.n),min=Math.min(...counts),max=Math.max(...counts);
    text(svg,`${new Set(shapes.map(s=>s.entry.language.key)).size} language spread${new Set(shapes.map(s=>s.entry.language.key)).size===1?'':'s'} · n = ${min===max?min:`${min}–${max}`}`,margins.left,16,{class:'chart-symbol-legend'});
  }
  chartPieces=[...sampleGroups,...[...plot.querySelectorAll('[data-chart-language]')].filter(piece=>!piece.classList.contains('timing-run')).map(piece=>({piece,language:piece.dataset.chartLanguage,sample:false,crowded:piece.classList.contains('label-crowded')}))];
  for(const item of chartPieces){
    if(!piecesByLanguage.has(item.language))piecesByLanguage.set(item.language,[]);
    piecesByLanguage.get(item.language).push(item);
  }
  updateHighlight();
  scatterController=attachScatterControls({svg,domain:currentDomain,fitted,limits,bounds,plotContent:plot,heat:heatContent,updateTicks,
    onStart(){
      clearHover();clearHoverDetails();
    },
    onCommit(viewport){
      state.viewport=viewport;
      renderChart();
      queueViewLink();
    }
  });
}
function syncSampleInspector(){
  const inspector=$('#inspector'),preview=sourcePreview();
  const host=preview?$('#language-results'):state.view==='data'?$('#data-inspector-host'):$('#chart-detail-layout');
  if(inspector.parentNode!==host){
    if(preview)host.prepend(inspector);
    else host.append(inspector);
  }
}
function currentDataRows(){
  return sortSamples(filterSamples(sampleDataset,{languages:effectiveLanguages(),benchmarks:effectiveBenchmarks(),
    disabled:state.disabled,query:state.dataQuery}),tableSort.data);
}
let reproductionPromise=null,reproductionLoaded=false;
function ensureReproduction(){
  if(reproductionLoaded)return Promise.resolve();
  if(reproductionPromise)return reproductionPromise;
  const url=new URL('./reproduction.json',import.meta.url);url.search=new URL(import.meta.url).search;
  reproductionPromise=fetch(url).then(response=>{if(!response.ok)throw new Error('Recorded reproduction details could not be loaded.');return response.json();}).then(index=>{
    for(const [key,p] of Object.entries(programCatalog)){
      if(JSON.stringify(index.programs?.[key]?.source_sha256)!==JSON.stringify(p.files))throw new Error('Reproduction source revision does not match the displayed dataset. Reload this page.');
    }
    data.reproducibility=index.programs;reproductionLoaded=true;sampleDataset=sampleRows(data,programCatalog);
    if(state.view==='data')renderSampleTable();
    if($('#inspector').open){const open=$('#reproduction-details')?.open;renderInspector({renderRelated:false});if(open&&$('#reproduction-details'))$('#reproduction-details').open=true;}
  }).catch(error=>{reproductionPromise=null;throw error;});
  return reproductionPromise;
}
function requestReproduction(){
  void ensureReproduction().catch(error=>{const status=$('#sample-export-status');if(status)status.textContent=error.message;const recipe=$('#reproduction-details .recipe-loading');if(recipe)recipe.textContent=error.message;});
}
function dataBrowsingPrograms(){
  return [...new Map(currentDataRows().flatMap(r=>r.implementations).map(p=>[p.key,p])).values()];
}
function sampleImplementationLink(program){
  const url=new URL(location.href);url.searchParams.delete('embed');url.hash=encodeView({...viewDefaults,view:'data',inspectorOpen:true,
    detail:{language:program.language,benchmark:program.benchmark,program:program.key,kind:'fast',file:0,aggregate:false}},viewDefaults);
  return url.href;
}
function renderSampleTable(){
  if(!reproductionLoaded)requestReproduction();
  const rows=currentDataRows(),pages=Math.max(1,Math.ceil(rows.length/state.dataPageSize));
  state.dataPage=Math.min(state.dataPage,pages-1);
  const start=state.dataPage*state.dataPageSize,visible=rows.slice(start,start+state.dataPageSize),selected=new Set(state.dataSelected);
  $('#sample-data-summary').textContent=`${rows.length.toLocaleString()} / ${sampleDataset.length.toLocaleString()} recorded runs · ${new Set(rows.map(r=>r.program)).size.toLocaleString()} measured implementations`;
  $('#sample-data-search').value=state.dataQuery;$('#sample-page-size').value=String(state.dataPageSize);
  $('#sample-page-status').textContent=`${rows.length?start+1:0}–${Math.min(start+state.dataPageSize,rows.length)} · Page ${state.dataPage+1} / ${pages}`;
  for(const button of document.querySelectorAll('[data-sample-page]'))button.disabled=['first','previous'].includes(button.dataset.samplePage)?state.dataPage===0:state.dataPage===pages-1;
  $('#sample-data-table thead').innerHTML='<tr><th scope="col"><input id="select-sample-page" type="checkbox" aria-label="Select this page"></th>'+sampleColumns.map(([key,label])=>sortHeader('data',key,label)).join('')+'</tr>';
  const selectPage=$('#select-sample-page'),checked=visible.filter(r=>selected.has(r.id)).length;
  selectPage.checked=visible.length>0&&checked===visible.length;selectPage.indeterminate=checked>0&&checked<visible.length;selectPage.disabled=!visible.length;
  const cell=(r,key)=>{
    if(key==='implementation')return r.implementations.map((p,i)=>`<a class="sample-implementation" data-sample-program="${esc(p.key)}" href="${esc(sampleImplementationLink(p))}">${esc(p.id)}</a>${i?' <small>(shared runs)</small>':''}`).join('<br>');
    if(key==='language_label')return `<button data-open-language="${esc(r.language)}">${esc(r[key])}</button>`;
    if(key==='authorship'){
      return esc(r.authorship);
    }
    if(key==='original_source')return r.original_sources.length?r.original_sources.map(s=>`<a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.label)}</a>${s.via_program?`<br><small>via ${esc(s.via_program.split(':').at(-1))}</small>`:''}`).join('<br>')+(r.implementations[0].authorship?.origin_status==='unresolved'?'<br><small>Earlier origin unverified</small>':''):
      r.implementations[0].authorship?.origin_status==='suite-authored'?`<a href="${esc(r.implementations[0].authorship.retained_sources[0]?.url)}" target="_blank" rel="noopener">Suite authored</a>`:'Not established';
    if(key==='reproduction_status')return `<a class="sample-reproduction" data-sample-program="${esc(r.program)}" href="${esc(sampleImplementationLink(r.implementations[0]))}">${esc(r.reproduction_status)}</a>`;
    if(key==='recorded_at')return r.recorded_at?`<time title="${esc(r.recorded_at)}">${esc(r.recorded_at.slice(0,10))}</time>`:'Not recorded';
    if(key==='license'){
      const terms=r.implementations[0].authorship?.license;
      return terms?.licenses?.length?terms.licenses.filter((l,i,a)=>a.findIndex(x=>x.id===l.id)===i).map(l=>`<a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.id)}</a>`).join(' + ')+(terms.status==='partial'?'<br><small>Upstream terms unverified</small>':''):esc(r.license);
    }
    if(key==='loc')return `<span title="Retained count rule: ${esc(r.normalized_loc_rule)}. Not uniformly recertified logical LOC.">${r.loc}</span>`;
    if(key==='normalized_loc_rule')return `<span title="${esc(r.normalized_loc_status)}">${esc(r.normalized_loc_rule)}</span>`;
    if(key==='formatted_loc')return r.formatted_loc==null?`<span title="${esc(r.formatted_loc_status)}">—</span>`:`<span title="Qualified native formatter output; ${esc(r.formatted_loc_status)}">${r.formatted_loc}</span>`;
    if(key==='qualified_logical_units')return r.qualified_logical_units==null?'<span title="No exact-source native owner qualification; no retained-LOC fallback.">—</span>':`<span title="Native parse/owner policy: ${esc(r.logical_units_policy)}. Partial source coverage; separate from formatted lines.">${r.qualified_logical_units}</span>`;
    const value=r[key];
    if(value==null)return '—';
    if(['seconds','median_seconds','sd_seconds'].includes(key))return `<span title="${esc(value)}">${Number(value.toPrecision(6))}</span>`;
    if(key==='time_x_best')return `<span title="${esc(value)}">${Number(value.toPrecision(4))}×</span>`;
    return esc(value);
  };
  $('#sample-data-table tbody').innerHTML=visible.map(r=>`<tr data-sample-id="${esc(r.id)}" class="${selected.has(r.id)?'sample-selected':''}"><td><input type="checkbox" data-select-sample="${esc(r.id)}" aria-label="Select ${esc(r.implementation)} run ${r.run}" ${selected.has(r.id)?'checked':''}></td>${sampleColumns.map(([key])=>`<td class="sample-column-${key} ${typeof r[key]==='number'?'sample-numeric':''}">${cell(r,key)}</td>`).join('')}</tr>`).join('');
  $('#sample-data-empty').hidden=rows.length>0;
  $('#sample-selection-count').textContent=`${selected.size.toLocaleString()} selected${selected.size?` · ${rows.filter(r=>selected.has(r.id)).length.toLocaleString()} in current filters`:''}`;
  $('#clear-selected-samples').disabled=!selected.size;$('#select-filtered-samples').disabled=!rows.length;
  updateSampleExportButton();
}
function updateSampleExportButton(){
  const scope=$('#sample-export-scope').value;
  $('#download-samples').disabled=scope==='selected'?!state.dataSelected.length:scope==='filtered'?!currentDataRows().length:false;
}
function initSampleTable(){
  const refresh=()=>{renderSampleTable();queueViewLink();};
  $('#sample-data-search').oninput=event=>{state.dataQuery=event.target.value;state.dataPage=0;refresh();};
  $('#sample-page-size').onchange=event=>{state.dataPageSize=Number(event.target.value);state.dataPage=0;refresh();};
  $('#reset-sample-data').onclick=()=>{
    pauseYears();fullReleaseWindow();state.languages=new Set(data.languages.map(l=>l.key));state.benchmarks=new Set(data.benchmarks.map(b=>b.key));
    state.traits=emptyTraitFilters();state.benchmarkFilters=emptyBenchmarkFilters();state.disabled.clear();
    state.dataQuery='';state.dataPage=0;update();
  };
  $('#select-filtered-samples').onclick=()=>{state.dataSelected=[...new Set([...state.dataSelected,...currentDataRows().map(r=>r.id)])];refresh();};
  $('#clear-selected-samples').onclick=()=>{state.dataSelected=[];refresh();};
  $('#sample-export-scope').onchange=updateSampleExportButton;
  $('#download-samples').onclick=async()=>{
    $('#download-samples').disabled=true;
    try{
    await ensureReproduction();
    writeViewLink({force:true});
    const scope=$('#sample-export-scope').value,format=$('#sample-export-format').value,selected=new Set(state.dataSelected);
    const rows=scope==='all'?sortSamples(sampleDataset,tableSort.data):scope==='selected'?sortSamples(sampleDataset.filter(r=>selected.has(r.id)),tableSort.data):currentDataRows();
    const records=exportRows(rows,sampleImplementationLink);
    const programs=Object.fromEntries([...new Map(rows.flatMap(r=>r.implementations).map(p=>[p.key,p]))].map(([key,p])=>{
      const {samples,sample_details,...metadata}=p;return [key,metadata];
    }));
    const content=format==='csv'?samplesCSV(records):JSON.stringify({schema:'benchmark-samples.v1',view_url:location.href,
      scope,row_count:records.length,protocol:data.protocol,source_metrics:data.source_metrics??null,
      logical_source_units:data.logical_source_units??null,rows:records,programs,
      languages:data.languages.filter(l=>rows.some(r=>r.language===l.key)),
      benchmarks:data.benchmarks.filter(b=>rows.some(r=>r.benchmark===b.key)).map(({groups,...metadata})=>metadata),
      files:Object.fromEntries([...new Set(Object.values(programs).flatMap(p=>p.files))].map(key=>[key,data.files[key]]))},null,2)+'\n';
    downloadSamples(content,`benchmark-samples-${scope}.${format}`,format==='csv'?'text/csv;charset=utf-8':'application/json');
    $('#sample-export-status').textContent=`Exported ${records.length.toLocaleString()} rows`;
    }catch(error){$('#sample-export-status').textContent=error.message;}
    finally{updateSampleExportButton();}
  };
  document.addEventListener('click',event=>{
    const program=event.target.closest('[data-sample-program]');
    if(program&&!event.ctrlKey&&!event.metaKey&&!event.shiftKey&&!event.altKey&&event.button===0){event.preventDefault();openPoint({program:program.dataset.sampleProgram});
      if(program.classList.contains('sample-reproduction')){const recipe=$('#reproduction-details');if(recipe){recipe.open=true;recipe.scrollIntoView({block:'start'});}}return;}
    const page=event.target.closest('[data-sample-page]');
    if(page&&!page.disabled){const last=Math.max(0,Math.ceil(currentDataRows().length/state.dataPageSize)-1);
      state.dataPage=({first:0,previous:state.dataPage-1,next:state.dataPage+1,last})[page.dataset.samplePage];refresh();}
  });
  document.addEventListener('change',event=>{
    const id=event.target.dataset.selectSample,all=event.target.id==='select-sample-page';
    if(!id&&!all)return;
    const rows=all?currentDataRows().slice(state.dataPage*state.dataPageSize,(state.dataPage+1)*state.dataPageSize).map(r=>r.id):[id];
    const selected=new Set(state.dataSelected);for(const key of rows)event.target.checked?selected.add(key):selected.delete(key);
    state.dataSelected=[...selected];refresh();
  });
}
function renderTable(){
  const entries=sortedRows('comparison',currentEntries().map(entry=>({...entry,metrics:comparisonMetrics(entry)})),(entry,key)=>key==='language'?shortName(entry.language.key):entry.metrics[key]);
  $('#mean-table thead').innerHTML='<tr>'+[
    sortHeader('comparison','language','Language'),
    sortHeader('comparison','loc',`${metricLabel()} ×`),sortHeader('comparison','fastest','Time × best'),
    sortHeader('comparison','slope','Slope'),sortHeader('comparison','length','Length'),
    sortHeader('comparison','areaFast','2σ area','Fastest'),
    sortHeader('comparison','areaSmall','2σ area',fewestName())].join('')+'</tr>';
  $('#table-metric-note').textContent=`${metricLabel()} × uses the ${fewestName().toLowerCase()} endpoint; Time × best uses the fastest-time endpoint. 1× is the full admitted cohort baseline for this measure. Slope and length describe their connecting line in log₂ source/time coordinates; a point has length 0 and no slope. The 2σ area columns measure the full covariance ellipse for each profile in squared doublings across the selected benchmarks. At least two benchmarks are required.`;
  const slope=value=>value==null?'—':Number.isFinite(value)?summaryNumber(value):value<0?'−∞':'∞';
  const area=value=>value==null?'—':summaryNumber(value);
  $('#mean-table tbody').innerHTML=entries.map(entry=>`<tr><td><button data-table-language="${entry.language.key}" class="table-language"><span class="color-key" style="${colorKeyStyle(entry.language.key)}"></span>${esc(shortName(entry.language.key))}${partialEntry(entry)?` <small class="coverage-badge" title="${esc(`${coverageLabel(entry)} selected benchmarks; missing ${missingNames(entry)}`)}">${coverageLabel(entry)}</small>`:''}</button></td><td class="ratio">${ratio(entry.metrics.loc)}</td><td class="ratio">${ratio(entry.metrics.fastest)}</td><td class="ratio" title="${entry.metrics.slope==null?'Same endpoint: no line slope':`Change in log₂ time divided by change in log₂ ${metricUnit()}`}">${slope(entry.metrics.slope)}</td><td class="ratio" title="Euclidean distance between endpoints in log₂ coordinates">${summaryNumber(entry.metrics.length)}</td><td class="ratio" data-area-profile="fast" title="Fastest-profile 2σ covariance ellipse area in squared doublings">${area(entry.metrics.areaFast)}</td><td class="ratio" data-area-profile="small" title="${fewestName()} profile 2σ covariance ellipse area in squared doublings">${area(entry.metrics.areaSmall)}</td></tr>`).join('');
}
function selectedProgram(){
  if(state.detail.program)return catalogProgram(state.detail.program);
  if(sourceOnly(language(state.detail.language)))return benchmarkPrograms(state.detail.benchmark,state.detail.language)[0]??null;
  const viewData=plotData();
  const group=viewData.benchmarks.find(b=>b.key===state.detail.benchmark)?.groups.find(g=>g.language===state.detail.language);
  if(!group)return null;
  let candidates=group.programs.filter(k=>!state.disabled.has(k)).map(k=>viewData.programs[k]).filter(p=>eligibleForChart(p)&&Number.isFinite(p.loc)&&p.loc>0&&Number.isFinite(p.x)&&p.x>0);
  if(!candidates.length){
    const original=comparisonData().benchmarks.find(b=>b.key===state.detail.benchmark)?.groups.find(g=>g.language===state.detail.language);
    return catalogProgram(original?.[state.detail.kind]??original?.small);
  }
  if(state.detail.kind==='fast'&&candidates.some(p=>p.seconds!=null))candidates=candidates.filter(p=>p.seconds!=null);
  const selected=candidates.reduce((a,b)=>state.detail.kind==='fast'?(b.seconds<a.seconds||b.seconds===a.seconds&&b.loc<a.loc?b:a):(b.loc<a.loc||b.loc===a.loc&&b.seconds<a.seconds?b:a));
  return catalogProgram(selected.key);
}
function renderAliasDisclosure(program){
  if(program.timing_alias_of){
    const owner=catalogProgram(program.timing_alias_of);
    const target=owner?`<button data-inspect-program="${esc(owner.key)}">${esc(owner.id)}</button>`:esc(program.timing_alias_of);
    return `<p class="profile-note timing-alias">Reuses the ${program.samples.length} runs recorded for ${target}; no additional runs.</p>`;
  }
  if(program.source_alias_of){
    const reference=program.source_alias_of;
    const owner=catalogProgram(reference)??benchmarkPrograms(program.benchmark,program.language).find(p=>p.id===reference);
    const target=owner&&owner.key!==program.key?`<button data-inspect-program="${esc(owner.key)}">${esc(owner.id)}</button>`:esc(reference);
    return `<p class="profile-note source-alias">Shares authored source with ${target}.${measuredTiming(program)?' Its recorded timings are independent.':''}</p>`;
  }
  return '';
}
function programSource(program,key){
  const file=data.files[key],metadata=program.file_roles?.[key];
  const details=metadata&&typeof metadata==='object'?metadata:{};
  const sourceURL=program.files.length===1&&program.source_url&&
    (program.preview_label||/\/blob\/[0-9a-f]{40}\//.test(program.source_url))?program.source_url:
    details.source_path&&data.repository?.url?`${data.repository.url.replace(/\/$/,'')}/blob/main/${details.source_path.split('/').map(encodeURIComponent).join('/')}`:program.source_url;
  return {...file,...details,role:typeof metadata==='string'?metadata:details.role??file.role,source_url:sourceURL};
}
function sourceRoleLabel(role){
  return role==='runtime-support'?' · support (excluded)':role==='application-helper'?' · application helper':role==='application-launcher'?' · application launcher':'';
}
function renderAuthorship(program){
  const a=program.authorship;if(!a)return '';
  const ai=a.ai,terms=a.license;
  const models=ai.status==='not-applicable'?'Upstream submission; no local AI authorship claimed.':
    ai.models.length?`${ai.models.join(', ')} · exact source-write evidence for ${ai.matched_source_files.length}/${ai.total_source_files} files. These are verified contributors; unverified files may have other contributors.`:
      ai.model_family?`${ai.model_family} family identified for this adaptation; the exact model version and earlier contributors remain unverified.`:ai.tool?'OpenAI Codex · exact model unverified for this retained source revision.':'Exact source-write authorship has not been established for this retained revision.';
  const sourceLinks=[...a.sources,...(a.parent_sources??[])].map(s=>`<li><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.label)}</a> · ${esc(s.relationship)}${s.via_program?` · via ${esc(s.via_program)}`:''}${s.upstream_sha256?`<br><small>Upstream SHA-256: ${esc(s.upstream_sha256)}</small>`:''}</li>`).join('');
  const licenseLinks=terms.licenses.map(l=>`<li><a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.id)}</a> · ${esc(l.scope)}</li>`).join('');
  const notices=a.attribution_notices.map(n=>`<li>${esc(n.text)} <small>(${esc(data.files[n.source_sha256]?.name??n.source_sha256)}, line ${n.line})</small></li>`).join('');
  const retained=(a.retained_sources??[]).map(s=>`<li><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(data.files[s.source_sha256]?.name??'Retained source')}</a><br><small>SHA-256: ${esc(s.source_sha256)}</small></li>`).join('');
  return `<section class="detail-section source-authorship"><h3>Authorship and license</h3><p><strong>${esc(a.label)}</strong></p>${(a.origin_gaps??[]).map(gap=>`<p class="profile-note">${esc(gap)}</p>`).join('')}<p class="profile-note">${esc(models)}</p>${sourceLinks?`<ul>${sourceLinks}</ul>`:''}${retained?`<details><summary>Exact source revisions</summary><ul>${retained}</ul></details>`:''}<p class="profile-note">Source license evidence: ${esc(terms.status)}. Runtime and external library licenses are separate.</p>${licenseLinks?`<ul>${licenseLinks}</ul>`:''}${terms.unresolved.map(note=>`<p class="profile-note">${esc(note)}</p>`).join('')}${notices?`<details><summary>Original attribution notices</summary><ul>${notices}</ul></details>`:''}</section>`;
}
function renderReproduction(program){
  const preview=sourceOnly(language(program.language));
  const r=data.reproducibility?.[program.key];if(!r)return '';
  if(!r.versions){requestReproduction();return `<section class="detail-section source-reproduction"><details id="reproduction-details"><summary>Reproduce this ${preview?'check':'timing'}</summary><p class="recipe-loading">Loading recorded reproduction details…</p></details></section>`;}
  const json=value=>esc(JSON.stringify(value,null,2));
  const versions=r.versions.map(v=>`<li>${esc(v.component)} · ${esc(v.value)}<br><small>${esc(v.scope)}${v.evidence?` · <a href="${esc(v.evidence.url)}" target="_blank" rel="noopener">saved evidence</a> (${esc(v.evidence.field)})`:''}</small></li>`).join('');
  const commands=r.build_commands.map(c=>{
    const directory=c.cwd?`<p>Build directory <code>${esc(c.cwd)}</code></p>`:'';
    const settings=c.environment&&Object.keys(c.environment).length
      ?`<p>Build environment</p><pre class="build-environment">${json(c.environment)}</pre>`:'';
    return `<p><strong>${esc(c.stage.replaceAll('_',' '))}</strong></p>${directory}${settings}<pre>${json(c.command)}</pre>`;
  }).join('');
  return `<section class="detail-section source-reproduction"><details id="reproduction-details"><summary>Reproduce this ${preview?'check':'timing'} · ${r.missing.length?`${r.missing.length} gaps`:'recorded recipe'}</summary><p>Versions, commands and paths below are historical records. Relocate paths and install the pinned dependencies before running. Clean-machine replay has not been verified.</p>${versions?`<h4>Compiler and runtime versions</h4><ul>${versions}</ul>`:'<p>Exact version not recorded.</p>'}<h4>Input and timing</h4><p>${esc(r.parameters.workload??'')}</p><p>${esc(typeof r.timing_boundary==='string'?r.timing_boundary:JSON.stringify(r.timing_boundary))}</p><h4>Build and run</h4>${commands||'<p>Build command not recovered.</p>'}<p>${preview?'Validation':'Timed'} command</p><pre>${json(r.command)}</pre><p>Working directory: ${esc(r.cwd??'Not recorded')}</p><h4>Platform and environment</h4><pre>${json({host:r.host,environment:r.environment})}</pre><details><summary>Inputs, dependency pins, compiler identity and output checks</summary><pre>${json({parameters:r.parameters,inputs:r.input_records,dependencies:r.dependencies,compiler_identity:r.compiler_identity,binary_sha256:r.binary_sha256,samples:r.samples,output_validation:r.output_validation})}</pre></details>${r.missing.length?`<h4>Missing information</h4><ul>${r.missing.map(m=>`<li>${esc(m)}</li>`).join('')}</ul>`:''}<h4>Saved reports</h4><ul>${r.evidence.map(e=>`<li><a href="${esc(e.url)}" target="_blank" rel="noopener">${esc(e.path)}</a>${e.field?` · ${esc(e.field)}`:''}<br><small>SHA-256: ${esc(e.sha256)}</small></li>`).join('')}</ul><p><a href="${esc(r.methodology_url)}" target="_blank" rel="noopener">Measurement and validation methodology</a></p></details></section>`;
}
function renderLocAudit(program){
  if(program.source_accounting){
    const accounting=program.source_accounting;
    const support=accounting.support_loc==null?'Reusable support excluded; its complete normalized size is unavailable.':`${accounting.support_loc} normalized LOC of reusable support excluded.`;
    const previous=Number.isFinite(accounting.previous_loc)&&accounting.previous_loc!==program.loc?` Previous count: ${accounting.previous_loc} LOC.`:'';
    const lexical=accounting.lexical_correction?` A ${Math.abs(accounting.lexical_correction)}-line comment-counting error is also corrected.`:'';
    const sourceRows=accounting.files.map(file=>`<tr><td>${esc(file.name)}</td><td>${file.application_loc??'—'}</td><td>${file.support_loc??'—'}</td><td>${file.support_line_ranges?.map(span=>`${span.start}–${span.end}`).join(', ')??'Whole support file'}</td></tr>`).join('');
    const policyURL=`${data.repository.url.replace(/\/$/,'')}/blob/main/docs/source-size-correction.md`;
    return `<details class="loc-audit source-accounting" open><summary>${program.loc} normalized application LOC · retained rules · support excluded</summary><p class="profile-note">${esc(support+previous+lexical)} Workload algorithms, input/output construction and meaningful directives remain counted. All source files remain inspectable below. <a href="${esc(policyURL)}" target="_blank" rel="noopener">Counting policy and corrected counts</a></p><div class="timings-table-wrap"><table><thead><tr><th>Reviewed source</th><th>Normalized app LOC</th><th>Support LOC</th><th>Excluded lines</th></tr></thead><tbody>${sourceRows}</tbody></table></div></details>`;
  }
  if(!Array.isArray(program.loc_expansions)||!program.loc_expansions.length)return '';
  if(program.loc_expansion_format!=='source-bound-canonical-owner-audit-v1'&&program.loc_expansions?.some(source=>typeof source.source==='string'&&Array.isArray(source.expansions))){
    return `<details class="loc-audit"><summary>LOC audit: ${program.physical_loc} physical lines → ${program.loc} normalized LOC (retained rules)</summary><p class="profile-note">The recorded entries show retained owner units, including wrapped lines counted within another entry. Application and support boundaries follow the retained review.</p>${program.loc_expansions.map(source=>{
      const key=program.files.find(key=>source.source.endsWith('/'+data.files[key].path));
      const file=key?programSource(program,key):null;
      const name=file?.name??source.source.split('/').pop();
      return `<details><summary>${esc(name)}${sourceRoleLabel(file?.role)}${file?.normalized_loc!=null?` · ${file.physical_loc} physical lines → ${file.normalized_loc} normalized LOC (retained rules)`:''}</summary>${source.expansions.map(entry=>`<p class="profile-note">Line ${entry.line} · ${entry.units} normalized LOC (retained rules)</p><pre>${esc(entry.original??entry.reason??'')}</pre>`).join('')}</details>`;
    }).join('')}</details>`;
  }
  if(program.loc_expansion_format==='source-bound-canonical-owner-audit-v1'){
    return `<details class="loc-audit"><summary>LOC audit: ${program.physical_loc} physical lines → ${program.loc} normalized LOC (retained rules)</summary><p class="profile-note">Reviewed owners from every counted source and helper. Owner units are shown directly; they are not inferred extra physical lines. This is retained source-bound evidence, not a whole-language grammar certificate.</p>${program.loc_expansions.map(source=>{
      const file=data.files[source.sha256];
      const owners=source.source_language==='gleam'?source.expansions:source.canonical_events;
      return `<details><summary>${esc(source.name)} · ${source.physical_loc} physical lines → ${source.normalized_loc} normalized LOC (retained rules)</summary>${owners.map(owner=>{
        const start=source.source_language==='gleam'?owner.full_owner_start:owner.start;
        const line=file.code.slice(0,start).split('\n').length;
        return `<p class="profile-note">Line ${line} · ${esc(owner.kind)} · ${owner.units} normalized LOC (retained rules)${owner.units===0?' (structural, uncounted)':''}</p><pre>${esc(owner.original_source)}</pre>`;
      }).join('')}</details>`;
    }).join('')}</details>`;
  }
  return program.physical_loc!=null&&program.physical_loc!==program.loc?`<details class="loc-audit"><summary>LOC audit: ${program.physical_loc} physical lines → ${program.loc} normalized LOC</summary><p class="profile-note">Packed sequential statements and nested assignments count separately. The original source is preserved below.</p>${program.loc_expansions.map(e=>`<p class="profile-note">Source line ${e.line}: ${e.extra_lines} extra LOC</p><pre>${esc(Array.isArray(e.units)?e.units.join('\n'):e.reason??e.original??'')}</pre>`).join('')}</details>`:'';
}
function renderSourceMetrics(program,sourceHash){
  const metrics=program.source_metrics;
  if(!metrics)return '<section class="detail-section source-metrics"><h3>Source size</h3><p class="profile-note">Bound byte, gzip and BPE measurements are unavailable. Retained LOC is not a substitute for these counts.</p></section>';
  const number=value=>value==null?'—':Number(value).toLocaleString('en');
  const scopes=[['application','Application'],['submitted','Submitted bundle'],['excluded_support','Excluded support']];
  const table=value=>`<div class="timings-table-wrap"><table class="source-metrics-table"><thead><tr><th>Scope</th><th>UTF-8 bytes</th><th>gzip bytes</th><th>BPE tokens<br><small>cl100k_base</small></th></tr></thead><tbody>${scopes.map(([key,label])=>`<tr><th scope="row">${label}</th><td>${number(value[key]?.utf8_bytes)}</td><td>${number(value[key]?.gzip_bytes)}</td><td>${number(value[key]?.cl100k_base_tokens)}</td></tr>`).join('')}</tbody></table></div>`;
  const file=metrics.files.find(file=>file.source_sha256===sourceHash);
  const ranges=spans=>spans?.length?spans.map(({start,end})=>start===end?start:`${start}–${end}`).join(', '):'None';
  const partition=file?`<details class="source-partitions"><summary>Selected file partition · ${esc(file.name)}</summary><p>Role: ${esc(file.role)}. Application lines: ${esc(ranges(file.application_line_ranges))}. Embedded support lines removed: ${esc(ranges(file.embedded_support_line_ranges))}.</p>${table(file)}<p class="source-meta">Original source SHA-256: ${esc(file.source_sha256)}<br>Application fragment SHA-256: ${esc(file.application.sha256)}<br>Excluded fragment SHA-256: ${esc(file.excluded_support.sha256)}</p></details>`:'';
  const tokenizer=data.source_metrics?.tokenizer;
  const policyURL=data.repository?.url?`${data.repository.url.replace(/\/$/,'')}/blob/main/docs/source-metrics.md`:null;
  return `<section class="detail-section source-metrics"><h3>Source size</h3><p class="profile-note"><strong>${program.loc} normalized application LOC</strong> · retained rule: ${esc(metrics.retained_application_loc.metric)}. These cohort rules have not been uniformly recertified as logical LOC. Qualified formatted LOC is a separate, incomplete metric.</p>${table(metrics)}<p class="profile-note">Application sizes use the actual included source lines, including their comments and whitespace. Submitted sizes include every attached source file and excluded support. These byte, gzip and BPE counts measure source text; they are not language lexical tokens or logical statements.</p><p class="profile-note">gzip uses level 9, zero timestamp and no filename; bundle sizes sum separately compressed nonempty file fragments. cl100k_base BPE depends on vocabulary and Unicode spelling and is not a language-neutral fairness score.${tokenizer?.status!=='available'?` Tokenizer unavailable: ${esc(tokenizer?.reason??'No qualified tokenizer measurement.')} Blank token cells are not estimated.`:''} ${policyURL?`<a href="${esc(policyURL)}" target="_blank" rel="noopener">Metric definitions and evidence gaps</a>`:''}</p>${partition}<p class="source-meta">Metrics report SHA-256: ${esc(data.source_metrics?.report_sha256??'Unavailable')}</p></section>`;
}
function renderLogicalSourceUnits(program,sourceHash){
  const count=program.logical_source_units,metadata=data.logical_source_units;
  if(count?.status!=='qualified')return '<section class="detail-section logical-source-units"><h3>Qualified logical units · partial coverage</h3><p class="profile-note">Unavailable for this exact source bundle. Native parse/owner review currently covers a subset of Python, Julia and Clojure sources. Retained LOC and formatted lines do not supply a fallback count.</p></section>';
  const policy={...metadata?.policies?.[count.policy],...count.evidence},number=value=>value==null?'—':Number(value).toLocaleString('en');
  const evidenceURL=policy?.evidence_path&&data.repository?.url?`${data.repository.url.replace(/\/$/,'')}/blob/main/${policy.evidence_path}`:null;
  const selected=count.sources.find(source=>source.source_sha256===sourceHash);
  return `<section class="detail-section logical-source-units"><h3>Qualified logical units · partial coverage</h3><p><strong>${number(count.application)} application logical units</strong> · ${esc(count.policy)}</p><p class="profile-note">${esc(policy?.definition??'Exact-source native parse/owner qualification.')} These are written-source owners, separately from formatter lines and retained cohort LOC. Independent statements and bindings remain visible when packed; literal row wrapping adds no units. Conditional, definition and loop choices are policy-specific; there is no whole-language certificate or universal fairness claim.</p><p class="profile-note">Submitted bundle: ${number(count.submitted)} logical units · excluded support: ${number(count.excluded_support)}. Blank scope counts are unavailable.${selected?` Selected file application: ${number(selected.application)} units; application projection SHA-256: ${esc(selected.application_projection_sha256??'No application fragment')}.`:''}</p><p class="profile-note">${esc(policy?.native_parsers??'Native evidence unavailable.')}${evidenceURL?` <a href="${esc(evidenceURL)}" target="_blank" rel="noopener">Owner rules, fixtures and evidence limits</a>`:''}</p><p class="source-meta">Qualification report SHA-256: ${esc(policy?.report_sha256??'Unavailable')}${policy?.independent_review_sha256?`<br>Independent review SHA-256: ${esc(policy.independent_review_sha256)}`:''}</p></section>`;
}
function renderInspector({renderRelated=true}={}){
  const program=selectedProgram();
  if(!program){$('#inspector-context').textContent='Program unavailable';$('#inspector-title').textContent='Program details';$('#inspector-body').replaceChildren();return;}
  const b=benchmark(program.benchmark),lang=language(program.language),group=plotData().benchmarks.find(item=>item.key===b.key)?.groups.find(g=>g.language===program.language);
  const entry=model.entries.find(e=>e.language.key===program.language);
  const pending=program.seconds==null,preview=sourceOnly(lang);
  if(inLanguageView()&&focusKeys().has(program.language)){
    state.languageFocus.program=program.key;state.languageFocus.variant=program.language;state.languageFocus.benchmark=program.benchmark;
  }
  if(pending)state.detail.kind='small';
  const available=data.benchmarks.filter(item=>item.groups.some(g=>g.language===program.language)||benchmarkPrograms(item.key,program.language).length);
  $('#inspector-context').textContent=state.detail.aggregate?'Geometric mean contributors':b.title;
  $('#inspector-title').textContent=lang.label;
  const aggregate=state.detail.aggregate&&entry?`<p class="profile-note">${state.detail.kind==='fast'?'Fastest':fewestName()} profile: <strong>${ratio(entry[state.detail.kind].x)} ${metricUnit()} · ${ratio(entry[state.detail.kind].y)} time</strong>, geometric means across ${coverageLabel(entry)} selected benchmarks.${partialEntry(entry)?` Missing: ${esc(missingNames(entry))}.`:''} Choose a benchmark below to inspect a contributor.</p>`:'';
  const sourceHash=program.files[Math.min(state.detail.file,program.files.length-1)],file=programSource(program,sourceHash);
  if(tableSort.timings.key==='wall_seconds')tableSort.timings.key='elapsed';
  const samples=sortedRows('timings',program.samples.map((elapsed,i)=>({...program.sample_details?.[i],run:i+1,elapsed})),(sample,key)=>sample[key]);
  const availablePrograms=benchmarkPrograms(b.key,program.language);
  const implementations=sortedRows('implementations',availablePrograms,(item,key)=>({show:state.disabled.has(item.key)?1:0,program:item.id,loc:item.loc,median:item.seconds})[key]);
  const canonicalProgram=group?.programs.includes(program.key)??false;
  const browsing=state.view==='data'?dataBrowsingPrograms():state.languageFocus&&focusKeys().has(program.language)?focusPrograms():availablePrograms;
  const browsingIndex=browsing.findIndex(p=>p.key===program.key);
  const navigation=`<div class="program-navigation"><button class="quiet-button" data-step-program="-1" ${browsingIndex<=0?'disabled':''}>Previous program</button><span>${browsingIndex+1} / ${browsing.length} published programs</span><button class="quiet-button" data-step-program="1" ${browsingIndex>=browsing.length-1?'disabled':''}>Next program</button></div>${preview?'':state.languageFocus&&focusKeys().has(program.language)?`<button class="inspector-comparison quiet-button" data-compare-program="${program.key}">Compare this benchmark</button>`:`<button class="inspector-comparison quiet-button" data-open-language="${program.language}">Open language overview</button>`}`;
  const bestComparison=pending||!eligibleForChart(program)?'':`<p class="profile-note best-comparison">This program: <strong>${program.seconds.toFixed(6)} s</strong> · <strong>${(program.seconds/b.baseline_seconds).toFixed(3)}× best time</strong>, against this benchmark’s fixed best-time baseline (<strong>${b.baseline_seconds.toFixed(6)} s</strong>).</p>`;
  const formattedNote=`<p class="profile-note formatted-source-count">${esc(formattedText(program))}. ${esc((program.formatted_loc_evidence?.reasons??[]).join(' '))}${state.locMetric==='formatted'&&!plottable(plotProgram(program))?' This program has no eligible formatted chart coordinate; its original source and measured timing remain available.':''}</p>`;
  const sizeNote=isSourceSizeMetric(state.locMetric)?`<p class="profile-note source-axis-count">Selected source metric: ${esc(sourceValueText(program))}.${!plottable(plotProgram(program))?' No eligible coordinate is available; missing counts are not estimated.':''}</p>`:'';
  const controls=`<div class="inspector-controls"><label>Benchmark<select id="detail-benchmark">${available.map(item=>`<option value="${item.key}" ${item.key===b.key?'selected':''}>${esc(item.title)}</option>`).join('')}</select></label>${preview?'':`<label>Profile<select id="detail-profile"><option value="fast" ${pending?'disabled':''} ${state.detail.kind==='fast'?'selected':''}>Fastest</option><option value="small" ${state.detail.kind==='small'?'selected':''}>${fewestName()}</option></select></label>`}<label class="program-choice">Program<select id="detail-program">${availablePrograms.map(p=>`<option value="${p.key}" ${program.key===p.key?'selected':''}>${preview?`${esc(p.preview_label??p.id)} · ${p.loc} LOC`:`${esc(p.id)} · ${esc(sourceValueText(p))} · ${seconds(p.seconds)}`}</option>`).join('')}</select></label></div>`;
  const sourcePanel=`<section class="detail-section"><div class="code-toolbar"><select id="detail-file" aria-label="Source file">${program.files.map((key,i)=>`<option value="${i}" ${i===Math.min(state.detail.file,program.files.length-1)?'selected':''}>${esc(data.files[key].name)}${sourceRoleLabel(programSource(program,key).role)}</option>`).join('')}</select><a id="download-source" href="#">Download source</a>${file.source_url?`<a href="${esc(file.source_url)}" target="_blank" rel="noopener">${esc(program.source_link_label??'Upstream listing')}</a>`:''}${program.license_url?`<a href="${esc(program.license_url)}" target="_blank" rel="noopener">License</a>`:''}</div><pre><code id="source-code"></code></pre><div class="source-meta">${file.loc_note?esc(file.loc_note)+'<br>':''}Verified source SHA-256: ${file.sha256}${program.report?`<br>${preview?'Output check':'Timing report'}: ${esc(program.report)}`:''}</div></section>`;
  $('#inspector-body').innerHTML=preview?`${navigation}${controls}
    <p class="profile-note"><strong class="validation-time">${checkDuration(program)}</strong> · Full-input output check · Unranked</p>
    <p class="profile-note">${esc(b.workload)}</p>
    ${sourcePanel}${renderAuthorship(program)}${renderReproduction(program)}
    ${renderLocAudit(program)}${renderLogicalSourceUnits(program,sourceHash)}${renderSourceMetrics(program,sourceHash)}`:
    `${aggregate}${navigation}${controls}
    ${canonicalProgram?`<label class="inclusion"><input id="include-program" type="checkbox" ${pending||!eligibleForChart(program)||inLanguageView()?'disabled':''} ${pending||!eligibleForChart(program)||state.disabled.has(program.key)?'':'checked'}>Include this program in the speed comparison${inLanguageView()?' · all published programs shown in this view':''}</label>`:`<p class="profile-note">This program remains available in the language overview. The main comparison selects eligible fastest and ${esc(fewestName().toLowerCase())} endpoints under the selected source measure.</p>`}<p class="profile-note">${esc(b.workload)}</p>
    <div class="detail-stats"><div class="detail-stat"><strong>${program.loc}</strong><span>normalized app LOC · retained rules</span></div><div class="detail-stat"><strong>${formattedValue(program)}</strong><span>qualified formatted app LOC</span></div><div class="detail-stat"><strong>${seconds(program.seconds)}</strong><span>${program.timing_alias_of?'shared median time':'median measured time'}</span></div><div class="detail-stat"><strong>${pending?'Not measured':seconds(program.timing_sd)}</strong><span>${program.timing_alias_of?'shared run-to-run SD':'run-to-run SD'}</span></div></div>
    ${formattedNote}${sizeNote}${renderAliasDisclosure(program)}${renderAuthorship(program)}${renderReproduction(program)}
    ${!eligibleForChart(program)?`<p class="profile-note publication-exclusion">Excluded from charts and comparisons. ${esc(program.exclusion_reason??'Publication qualification is incomplete.')} Saved timings and sources remain available for inspection.</p>`:''}
    ${bestComparison}
    ${program.timing_summary?`<p class="profile-note timing-boundary">${esc(program.timing_summary)}</p>`:''}
    <section class="detail-section"><h3>${program.timing_alias_of?'Shared recorded timing samples':'Recorded timing samples'}</h3>${pending?'<p class="profile-note">No qualified timing median is available. Any retained successful samples below do not supply a speed ratio, geometric mean, or standard-deviation ellipse.</p>':''}${program.samples.length?`<div class="timings-table-wrap"><table class="timings-table"><thead><tr>${sortHeader('timings','run','Run')}${sortHeader('timings','elapsed','Whole process seconds')}<th scope="col">${program.samples.length} ${program.timing_alias_of?'shared samples':'samples'}</th></tr></thead><tbody>${samples.map(sample=>`<tr><td>${sample.run}</td><td class="sample-value">${sample.elapsed.toFixed(6)}</td><td><div class="sample-bar" style="width:${sample.elapsed/Math.max(...program.samples)*100}%"></div></td></tr>`).join('')}</tbody></table></div>`:''}</section>
    ${renderLocAudit(program)}
    ${renderLogicalSourceUnits(program,sourceHash)}
    ${renderSourceMetrics(program,sourceHash)}
    ${sourcePanel}
    ${program.local_adaptation?`<p class="profile-note source-provenance">${program.source_accounting?.removed_loc?'Recorded admission notes (previous LOC policy): ':''}${esc(program.source_provenance)}</p>`:''}${program.algorithm?.reason?`<p class="profile-note">${esc(program.algorithm.reason)}</p>`:''}${program.runtime_policy?`<p class="profile-note">Runtime policy: ${esc(program.runtime_policy)}</p>`:''}${program.runtime_support?`<p class="profile-note">${esc(program.runtime_support)}</p>`:''}
    <section class="detail-section"><h3>Benchmark programs</h3><div class="variant-list"><table><thead><tr>${sortHeader('implementations','show','Show')}${sortHeader('implementations','program','Program')}${sortHeader('implementations','loc','LOC')}${sortHeader('implementations','median','Median')}</tr></thead><tbody>${implementations.map(item=>`<tr class="${item.key===program.key?'chosen':''}"><td><label><input data-toggle-program="${item.key}" type="checkbox" aria-label="Include ${esc(item.id)}" ${item.seconds==null||!eligibleForChart(item)||inLanguageView()||!group?.programs.includes(item.key)?'disabled':''} ${item.seconds==null||!eligibleForChart(item)||state.disabled.has(item.key)?'':'checked'}></label></td><td><button data-inspect-program="${item.key}">${esc(item.id)}</button></td><td>${item.loc}</td><td>${seconds(item.seconds)}</td></tr>`).join('')}</tbody></table></div></section>`;
  $('#source-code').textContent=file.code;
  if(renderRelated){
    renderLanguageOverview();
    if(languageOverviewVisible())renderMedianRankings();
  }
  $('#download-source').onclick=event=>{event.preventDefault();const url=URL.createObjectURL(new Blob([file.code],{type:'text/plain'}));const link=document.createElement('a');link.href=url;link.download=file.name;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
  queueViewLink();
}
function reset({rankings=false,render=true}={}){
  const focus=state.languageFocus;
  pauseYears();
  state.benchmarks=new Set(data.benchmarks.map(b=>b.key));state.languages=new Set(data.languages.map(l=>l.key));
  state.viewport=null;viewportScope=null;
  state.disabled.clear();state.ellipses=new Set(['mech']);state.view=rankings?'rankings':'summary';state.focus='nbody';state.languageFocus=null;
  state.collapsedFamilies.clear();
  state.traits=emptyTraitFilters();
  state.benchmarkFilters=emptyBenchmarkFilters();
  Object.assign(state,{locMetric:'canonical',fast:true,small:true,sampleMode:'dim',medianMode:'highlight',densityMode:'off',focusMeans:true,global:false,labels:true,swapped:false});fullReleaseWindow();
  if(focus){state.languageFocus={...focus,program:null,savedDetail:null,savedInspectorOpen:false};showLanguageOverview(focus.selectionKey,{family:focus.family});}
  else if(render)update();
}
function setLOCMetric(metric){
  if(!sourceMetricKeys.includes(metric))throw new Error('Unknown source metric.');
  state.locMetric=metric;update();
}
function registerTools(){
  if(!document.modelContext?.registerTool)return;
  const controller=new AbortController();
  const tool={name:'configure_benchmark_chart',title:'Configure benchmark chart',
    description:'Select the benchmarks, languages, and standard-deviation ellipses shown in the explorer.',
    inputSchema:{type:'object',properties:{benchmarks:{type:'array',items:{type:'string'}},languages:{type:'array',items:{type:'string'}},ellipses:{type:'array',items:{type:'string'}}},additionalProperties:false},
    annotations:{readOnlyHint:false,untrustedContentHint:false},
    execute(input){
      if(!input||typeof input!=='object'||Array.isArray(input))throw new Error('Expected a selection object.');
      const allowed={benchmarks:data.benchmarks.map(b=>b.key),languages:data.languages.map(l=>l.key),ellipses:data.languages.map(l=>l.key)};
      for(const key of Object.keys(input))if(!allowed[key])throw new Error('Unknown selection field.');
      for(const [key,values] of Object.entries(input))if(!Array.isArray(values)||values.some(v=>typeof v!=='string'||!allowed[key].includes(v)))throw new Error(`Invalid ${key} selection.`);
      for(const [key,values] of Object.entries(input))state[key]=new Set(values);
      if(input.languages)state.traits=emptyTraitFilters();
      if(input.benchmarks)state.benchmarkFilters=emptyBenchmarkFilters();
      state.languageFocus=null;state.view='summary';update();return {benchmarks:[...effectiveBenchmarks()],languages:model.entries.map(e=>e.language.key),ellipses:[...state.ellipses]};
    }};
  try{Promise.resolve(document.modelContext.registerTool(tool,{signal:controller.signal})).catch(()=>{});}catch{}
  addEventListener('pagehide',()=>controller.abort(),{once:true});
}
function sameJSONValue(left,right){
  if(left===right)return true;
  if(left===null||right===null||typeof left!=='object'||typeof right!=='object'||Array.isArray(left)!==Array.isArray(right))return false;
  const keys=Object.keys(left),otherKeys=Object.keys(right);
  return keys.length===otherKeys.length&&keys.every((key,index)=>key===otherKeys[index]&&sameJSONValue(left[key],right[key]));
}
function initExplorerChrome(){
  const expanded=$('#expanded-chart'),card=$('.chart-card');
  const method=$('#method-dialog'),share=$('#share-dialog');
  for(const panel of [method,share]){
    panel.querySelector('.close-button').onclick=()=>panel.close();
    panel.addEventListener('click',event=>{
      if(event.target!==panel)return;
      const box=panel.getBoundingClientRect();
      if(event.clientX<box.left||event.clientX>box.right||event.clientY<box.top||event.clientY>box.bottom)panel.close();
    });
  }
  const methodCopy=$('.method-copy');
  method.onclose=()=>$('.method').append(methodCopy);
  chartActions=bindChartActions({
    onClear:clearHoverDetails,
    onEscape:()=>!$('#inspector').open&&!share.open&&!method.open,
    onMethod(){
      $('#method-content').append(methodCopy);
      method.showModal();
      method.scrollTop=0;
    },
    onExport:exportChart,
    onShare(){
      writeViewLink({force:true});
      shareChart({url:location.href,title:$('#chart-title').textContent+' · Benchmarks Game',
        openDialog(title,html){
          $('#chart-share-fields').innerHTML=html;
          share.showModal();
          return share;
        }});
    },
    onExpand(on){
      if(on){
        expanded.append(card);
        expanded.showModal();
      }else{
        expanded.close();
        expanded.before(card);
      }
      if(!card.hidden){
        renderChart();
        $('#enlarge').focus({preventScroll:true});
      }
    }
  });
  expanded.addEventListener('cancel',event=>{
    event.preventDefault();
    if($('#inspector').open)closeInspector();
    else chartActions.setExpanded(false);
  });
}
async function exportChart(){
  const button=$('#export');
  const samples=currentSampleInputs();
  const ids=new Set(samples.map(({program,run})=>timingOwner(program)+'#'+run));
  button.disabled=true;
  try{
    await ensureReproduction();
    const rows=sampleDataset.filter(row=>ids.has(row.id));
    const content=samplesCSV(exportRows(rows,sampleImplementationLink));
    downloadSamples(content,'benchmark-chart.csv','text/csv;charset=utf-8');
  }catch(error){showHoverDetails(error.message);}
  finally{button.disabled=!currentSampleInputs().length;}
}
function downloadSamples(content,name,type){
  const url=URL.createObjectURL(new Blob([content],{type}));
  const a=document.createElement('a');a.href=url;a.download=name;a.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
export async function start(){
  document.body.classList.toggle('chart-only',standaloneChart);
  mountHeader();
  for(const button of document.querySelectorAll('#tabs [data-view]')){
    const name=button.dataset.view;
    button.insertAdjacentHTML('afterbegin',explorerIcon(name==='summary'?'scatter':name));
  }
  mountTabs($('#tabs'));
  $('#open-filters').insertAdjacentHTML('afterbegin',explorerIcon('filters'));
  $('#swap').innerHTML=explorerIcon('swap');
  $('.search').insertAdjacentHTML('afterbegin',explorerIcon('search'));
  const dataURL=new URL('./data.json',import.meta.url),assetVersion=new URL(import.meta.url).searchParams.get('v');
  if(assetVersion)dataURL.searchParams.set('v',assetVersion);
  const controller=new AbortController();
  const timeout=setTimeout(()=>controller.abort(),45000);
  try{
    const response=await fetch(dataURL,{signal:controller.signal});
    if(!response.ok)throw new Error('Could not load measured benchmark data.');
    data=await response.json();
  }finally{
    clearTimeout(timeout);
  }
  languageIndex=new Map(data.languages.map(item=>[item.key,item]));
  benchmarkIndex=new Map(data.benchmarks.map(item=>[item.key,item]));
  familyIndex=languageFamilies(data.languages).map(f=>({...f,label:f.members.length>1?f.label:shortName(f.members[0].key)}))
    .sort((a,b)=>a.label.localeCompare(b.label,'en',{sensitivity:'base'}));
  // The qualified inventory keeps source navigation complete without changing
  // the canonical comparison pool or its immutable normalization baselines.
  const inventory=data.program_inventory??{};
  if(typeof inventory!=='object'||Array.isArray(inventory))throw new Error('Invalid qualified program inventory.');
  for(const [key,p] of Object.entries(inventory))if(Object.hasOwn(data.programs,key)){
    const canonical=data.programs[key];
    for(const field of ['id','benchmark','language','loc','physical_loc','x','y','seconds','samples','files','report','binary_sha256','runtime_arguments','command','measured_backend','execution_mode','formatted_loc','formatted_loc_status','formatted_loc_complete','formatted_loc_evidence','formatted_x','eligible_for_chart'])
      if(!sameJSONValue(p[field],canonical[field]))throw new Error(`Conflicting qualified program identity: ${key}.`);
  }
  programCatalog=Object.fromEntries(Object.entries({...inventory,...data.programs}).map(([key,p])=>{
    const b=benchmark(p.benchmark);
    if(Object.hasOwn(p,'eligible_for_chart')&&typeof p.eligible_for_chart!=='boolean')throw new Error(`Invalid publication eligibility: ${key}.`);
    if(p.key!=null&&p.key!==key||!b||!language(p.language)||!Array.isArray(p.files)||!p.files.length||p.files.some(file=>!Object.hasOwn(data.files,file)))throw new Error(`Invalid published program/source identity: ${key}.`);
    if(!Array.isArray(p.samples)||p.seconds!=null&&(!measuredTiming(p)||p.samples.length<3||p.samples.some(sample=>!Number.isFinite(sample)||sample<=0)))throw new Error(`Invalid published timing samples: ${key}.`);
    const x=eligibleForChart(p)?p.x??p.loc/b.baseline_loc:null,y=eligibleForChart(p)&&p.seconds!=null?p.y??p.seconds/b.baseline_seconds:null;
    if(!Number.isSafeInteger(p.loc)||p.loc<=0||eligibleForChart(p)&&(!Number.isFinite(x)||x<=0||p.seconds!=null&&(!Number.isFinite(y)||y<=0)))throw new Error(`Invalid published source/timing coordinates: ${key}.`);
    return [key,{...p,key,x,y}];
  }));
  // Preserve catalog insertion order for defaults and previous/next browsing.
  for(const program of Object.values(programCatalog)){
    if(!programsByBenchmark.has(program.benchmark))programsByBenchmark.set(program.benchmark,new Map());
    const languages=programsByBenchmark.get(program.benchmark);
    if(!languages.has(program.language))languages.set(program.language,[]);
    languages.get(program.language).push(program);
  }
  // Backend aggregates cover the complete qualified inventory, independently
  // of endpoint, LOC metric and visibility selections.
  traits=languageTraits({...data,programs:programCatalog});
  sampleDataset=sampleRows(data,programCatalog);
  for(const l of data.languages)colors[l.key]=darkColor(l.color);
  const yearSources=[...new Map(data.languages.map(l=>[l.release_name,l])).values()].sort((a,b)=>a.release_year-b.release_year||a.release_name.localeCompare(b.release_name));
  $('#release-year-sources').innerHTML=yearSources.map(l=>`<li><a href="${esc(l.release_source)}" target="_blank" rel="noopener">${esc(l.release_name)} · ${l.release_year}</a><span>${esc(l.release_note)}</span></li>`).join('');
  $('#release-decades').innerHTML=Array.from({length:8},(_,index)=>1950+index*10).map(decade=>`<button data-release-decade="${decade}" aria-pressed="false">${decade}s</button>`).join('');
  $('#focused-benchmark').innerHTML=data.benchmarks.map(b=>`<option value="${b.key}">${esc(b.title)}</option>`).join('');
  // Restore before the first render, avoiding an expensive default chart and
  // a flash of unrelated data when opening a shared language or ranking view.
  reset({render:false});registerTools();
  for(const kind of ['benchmark','language']){
    const toggle=$(`#toggle-${kind}-filters`),body=$(`#${kind}-filter-body`);
    const setExpanded=value=>{toggle.setAttribute('aria-expanded',value);body.hidden=!value;};
    setExpanded(true);
    toggle.onclick=()=>{setExpanded(body.hidden);queueViewLink();};
  }
  viewDefaults=captureView();restoreViewLink();
  if(standaloneChart){
    const url=new URL(location.href);
    url.searchParams.delete('embed');
    $('#chart-open-explorer').href=url.href;
    $('#chart-open-explorer').hidden=false;
  }
  let restoreQueued=false;
  const queueRestore=()=>{if(!restoreQueued&&lastViewLink!==location.hash){restoreQueued=true;queueMicrotask(()=>{restoreQueued=false;restoreViewLink();});}};
  addEventListener('popstate',queueRestore);addEventListener('hashchange',queueRestore);
  $('#copy-view-link').onclick=async()=>{
    writeViewLink({force:true});
    try{await navigator.clipboard.writeText(location.href);$('#copy-view-status').textContent='Link copied';}
    catch{const input=$('#view-link-fallback');input.hidden=false;input.value=location.href;input.focus();input.select();$('#copy-view-status').textContent='Copy the selected link';}
  };
  bindZoomButtons(()=>scatterController);
  initExplorerChrome();
  initSampleTable();
  $('#all-benchmarks').onclick=()=>selectBenchmarks(data.benchmarks.map(b=>b.key),{clearFilters:true});
  $('#no-benchmarks').onclick=()=>selectBenchmarks([],{clearFilters:true});
  $('#clear-benchmark-filters').onclick=()=>selectBenchmarks(state.benchmarks,{clearFilters:true});
  $('#all-languages').onclick=()=>{leaveLanguageFocusForSelection();state.traits=emptyTraitFilters();state.languages=new Set(data.languages.map(l=>l.key));if(state.view==='mech')state.view='summary';update();};
  $('#no-languages').onclick=()=>{leaveLanguageFocusForSelection();state.traits=emptyTraitFilters();state.languages.clear();update();};
  $('#only-mech').onclick=()=>{leaveLanguageFocusForSelection();state.traits=emptyTraitFilters();state.languages=new Set(mechKeys());update();};
  $('#clear-traits').onclick=()=>{leaveLanguageFocusForSelection();state.traits=emptyTraitFilters();update();};
  for(const [id,moving] of [['release-year-start','start'],['release-year-end','end']])$('#'+id).oninput=()=>{
    const from=Number($('#release-year-start').value),to=Number($('#release-year-end').value);
    leaveLanguageFocusForSelection();setReleaseWindow(from,to,{moving});
  };
  $('#all-release-years').onclick=()=>{leaveLanguageFocusForSelection();const {min,max}=yearBounds();setReleaseWindow(min,max);};
  $('#play-years').onclick=()=>{leaveLanguageFocusForSelection();playYears();};
  addEventListener('pagehide',pauseYears,{once:true});
  $('#reset').onclick=()=>{closeFilterDrawer();reset();};
  $('#reset-rankings').onclick=()=>reset({rankings:true});
  $('#close-inspector').onclick=closeInspector;
  $('#return-language-overview').onclick=()=>{if(sourcePreview()){reset();return;}const focus=state.languageFocus;showLanguageOverview(focus.selectionKey,{family:focus.family,restoreProgram:true});};
  $('#overview-compare').onclick=()=>compareOverviewProgram();
  $('#overview-inspect').onclick=()=>{
    const focus=state.languageFocus,rows=benchmarkPrograms(focus.benchmark,focus.variant);
    const p=rows.find(p=>p.key===focus.program)??rows[0];if(p)openPoint({language:p.language,benchmark:p.benchmark,program:p.key});
  };
  $('#focused-benchmark').onchange=event=>{state.focus=event.target.value;update();};
  for(const [id,key] of [['fast-profile','fast'],['small-profile','small'],['show-global','global']])$('#'+id).onchange=event=>{if(event.target.disabled)return;state[key]=event.target.checked;updatePlot();};
  $('#loc-metric').onchange=event=>setLOCMetric(event.target.value);
  $('#labels').onchange=event=>{state.labels=event.target.checked;updatePlot();};
  $('#swap').onclick=()=>{
    state.swapped=!state.swapped;
    if(state.viewport)state.viewport=transpose(state.viewport);
    renderControls();updatePlot();
  };
  $('#search').oninput=filterLanguageList;
  $('#chart-axes').onchange=event=>{if(!['means','samples'].includes(event.target.value))return;state.focusMeans=event.target.value==='means';state.viewport=null;updatePlot();};
  for(const [id,key] of [['show-samples','samples'],['show-medians','medians'],['show-density','density']])$('#'+id).onchange=event=>setLayerModes({[key]:event.target.value});
  document.addEventListener('click',event=>{
    const decade=event.target.closest('[data-release-decade]');if(decade&&!decade.disabled){
      const window=decadeWindow(Number(decade.dataset.releaseDecade),yearBounds());
      if(window){leaveLanguageFocusForSelection();setReleaseWindow(window.from,window.to);}return;
    }
    const openLanguage=event.target.closest('[data-open-language]');if(openLanguage){showLanguageOverview(openLanguage.dataset.openLanguage);return;}
    const openFamily=event.target.closest('[data-open-family]');if(openFamily){showLanguageOverview(openFamily.dataset.openFamily,{family:true});return;}
    const compareLanguage=event.target.closest('[data-compare-language]');if(compareLanguage&&!compareLanguage.disabled){compareOverviewLanguage(compareLanguage.dataset.compareLanguage);return;}
    const compareProgram=event.target.closest('[data-compare-program]');if(compareProgram){compareOverviewProgram(compareProgram.dataset.compareProgram);return;}
    const stepProgram=event.target.closest('[data-step-program]');if(stepProgram&&!stepProgram.disabled){
      const current=selectedProgram(),browsing=state.view==='data'?dataBrowsingPrograms():state.languageFocus&&focusKeys().has(current.language)?focusPrograms():benchmarkPrograms(current.benchmark,current.language);
      const p=browsing[browsing.findIndex(p=>p.key===current.key)+Number(stepProgram.dataset.stepProgram)];
      if(p)openPoint({language:p.language,benchmark:p.benchmark,program:p.key});return;
    }
    const disclosure=event.target.closest('[data-toggle-family]');if(disclosure){
      const key=disclosure.dataset.toggleFamily;state.collapsedFamilies.has(key)?state.collapsedFamilies.delete(key):state.collapsedFamilies.add(key);
      renderControls();queueViewLink();$(`[data-toggle-family="${key}"]`).focus({preventScroll:true});return;
    }
    const sort=event.target.closest('[data-sort-table]');if(sort){sortTable(sort);return;}
    const view=event.target.closest('[data-view]');if(view){selectView(view.dataset.view);return;}
    const inspect=event.target.closest('[data-inspect-benchmark]');if(inspect){leaveLanguageFocusForSelection();state.focus=inspect.dataset.inspectBenchmark;state.view='benchmark';update();openPoint({language:'mech',benchmark:state.focus});}
    const spread=event.target.closest('[data-spread]');if(spread){const key=spread.dataset.spread;state.ellipses.has(key)?state.ellipses.delete(key):state.ellipses.add(key);spread.setAttribute('aria-pressed',state.ellipses.has(key));updatePlot();}
    const table=event.target.closest('[data-table-language]');if(table){showLanguageOverview(table.dataset.tableLanguage);return;}
    const program=event.target.closest('[data-inspect-program]');if(program){const p=catalogProgram(program.dataset.inspectProgram);openPoint({language:p.language,benchmark:p.benchmark,program:p.key});}
  });
  document.addEventListener('change',event=>{
    const element=event.target;
    if(element.disabled)return;
    if(element.id==='overview-comparison-language'&&state.languageFocus){state.languageFocus.comparisonLanguage=element.value;queueViewLink();return;}
    if(element.id==='overview-variant'||element.id==='overview-benchmark'){
      const focus=state.languageFocus;if(!focus)return;
      focus[element.id==='overview-variant'?'variant':'benchmark']=element.value;focus.program=null;
      if(inLanguageView()&&$('#inspector').open)state.detail={...state.detail,language:focus.variant,benchmark:focus.benchmark,program:null,file:0};
      if(focus.comparison&&element.id==='overview-variant')showLanguageOverview(focus.selectionKey,{family:focus.family});else update();return;
    }
    if(element.dataset.family){
      leaveLanguageFocusForSelection();
      const family=families().find(f=>f.key===element.dataset.family),allowed=yearKeys();
      for(const l of family.members)if(matchesTraits(traits.get(l.key),state.traits)&&allowed.has(l.key)&&(state.view!=='mech'||isMechLanguage(l.key)))element.checked?state.languages.add(l.key):state.languages.delete(l.key);
      update();return;
    }
    if(element.dataset.traitOption){
      leaveLanguageFocusForSelection();
      const [dimension,option]=element.dataset.traitOption.split(':');
      element.checked?state.traits[dimension].add(option):state.traits[dimension].delete(option);
      update();return;
    }
    if(element.dataset.benchmarkFacet){
      const [dimension,option]=element.dataset.benchmarkFacet.split(':');
      selectBenchmarkFacet(dimension,option,element.checked);return;
    }
    if(element.dataset.benchmark){const selected=new Set(state.benchmarks);element.checked?selected.add(element.dataset.benchmark):selected.delete(element.dataset.benchmark);selectBenchmarks(selected);}
    if(element.dataset.language){leaveLanguageFocusForSelection();element.checked?state.languages.add(element.dataset.language):state.languages.delete(element.dataset.language);update();}
    const key=element.dataset.toggleProgram??(element.id==='include-program'?selectedProgram().key:null);
    if(key){state.detail.program=selectedProgram().key;element.checked?state.disabled.delete(key):state.disabled.add(key);update();}
    if(element.id==='detail-benchmark'){state.detail.benchmark=element.value;state.detail.program=null;state.detail.file=0;renderInspector();}
    if(element.id==='detail-profile'){state.detail.kind=element.value;state.detail.program=null;state.detail.file=0;renderInspector();}
    if(element.id==='detail-program'){state.detail.program=element.value;state.detail.file=0;renderInspector();}
    if(element.id==='detail-file'){state.detail.file=Number(element.value);renderInspector();}
  });
  document.addEventListener('keydown',event=>{if(event.key==='Escape'&&$('#inspector').open&&!$('#share-dialog').open&&!$('#method-dialog').open)closeInspector();});
  const chartSizeChanged=()=>!sourcePreview()&&!['rankings','data'].includes(state.view)&&
    (Math.max(290,$('#chart').clientWidth)!==renderedChartWidth||(innerWidth<=720)!==renderedChartMobile||
      ((standaloneChart||$('#expanded-chart').open)&&Math.max(260,$('#chart-wrap').clientHeight)!==renderedChartHeight));
  new ResizeObserver(()=>{
    if(!chartSizeChanged()||chartResizeFrame!==null)return;
    chartResizeFrame=requestAnimationFrame(()=>{chartResizeFrame=null;if(chartSizeChanged())renderChart();});
  }).observe($('#chart-wrap'));
  let rankingWidth=-1;
  new ResizeObserver(entries=>{const width=entries[0].contentRect.width;if(width!==rankingWidth){rankingWidth=width;requestAnimationFrame(renderMedianRankings);}}).observe($('#median-ranking-cards'));
  window.benchmarkExplorer={getSelection:()=>({benchmarks:[...effectiveBenchmarks()],selectedBenchmarks:[...state.benchmarks],benchmarkFilters:Object.fromEntries(benchmarkDimensions.map(({key})=>[key,[...state.benchmarkFilters[key]]])),languages:[...effectiveLanguages()],selectedLanguages:[...state.languages],traits:Object.fromEntries(traitDimensions.map(({key})=>[key,[...state.traits[key]]])),releaseYearStart:state.releaseYearStart,releaseYear:state.releaseYear,shownReleaseYear:shownReleaseYear(),playbackYear:state.playbackYear,ellipses:[...state.ellipses],disabled:[...state.disabled],view:state.view,locMetric:state.locMetric,languageFocus:state.languageFocus?{keys:[...state.languageFocus.keys],program:state.languageFocus.program,comparison:state.languageFocus.comparison}:null,samples:samplesVisible(),sampleMode:state.sampleMode,medianMode:state.medianMode,densityMode:state.densityMode,focusMeans:state.focusMeans,global:state.global,playing:state.playing}),
    getSampleData:()=>({total:sampleDataset.length,filtered:currentDataRows().map(r=>r.id),selected:[...state.dataSelected]}),
    getViewState:captureView,getShareURL:()=>{writeViewLink({force:true});return location.href;},
    getDensity:()=>structuredClone(currentDensityField()),
    setLayerModes,
    getMedianRankings:currentRankings,
    getGlobalStatistics:()=>structuredClone(inLanguageView()?currentEntries().filter(e=>focusKeys().has(e.language.key)).map(entry=>({language:entry.language.key,statistics:languageMedianStatistics(entry)})):currentGlobalStatistics()),
    getDomains:()=>({...currentDomain}),
    getSummary:()=>model.entries.map(e=>({language:e.language.key,fast:e.fast,small:e.small,n:e.inputs.length,selected:e.coverage.selected,missing:e.coverage.missing.map(b=>b.key),metrics:comparisonMetrics(e)})),setReleaseYear,setReleaseWindow,setLOCMetric,inspectProgram:key=>{const program=catalogProgram(key);if(!program)throw new Error('Unknown program.');openPoint({language:program.language,benchmark:program.benchmark,program:key});}};
}
