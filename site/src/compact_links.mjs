import {compressLink,decompressLink,MAX_LENGTH} from './link_compression.mjs';

// Version 2 stores the existing, catalog-validated v1 parameters with short
// field IDs. IDs are permanent: append new fields; never reorder this list.
// Tabs and row groups stay structured, avoiding repeated percent-encoding.
const fields=['benchmarks','languages','ellipses','disabled','collapsed','view',
  'locMetric','sampleMode','medianMode','densityMode','fast','small','focusMeans',
  'global','benchmarkExpanded','languageExpanded','benchmark','releaseYearStart',
  'releaseYear','playbackYear','traits','benchmarkFilters','language','family',
  'variant','languageBenchmark','languageProgram','compare','with','compareProgram',
  'inspect','detail.language','detail.benchmark','detail.kind','detail.program',
  'detail.file','detail.aggregate','sort.data','sort.comparison','sort.timings',
  'sort.implementations','query','dataPage','dataPageSize','rows','tab','zoom','labels','swapped'];
const ids=new Map(fields.map((field,index)=>[field,index.toString(36)]));
const names=new Map([...ids].map(([field,id])=>[id,field]));
// These wire values, like field IDs, may only be extended.
const values={view:['summary','benchmark','mech','rankings','language','data'],
  locMetric:['canonical','formatted','logical','bytes','gzip','bpe'],
  sampleMode:['off','dim','highlight'],medianMode:['off','dim','highlight'],densityMode:['off','dim','highlight']};

function pack(hash,nested=false){
  const params=new URLSearchParams(hash.replace(/^#/,''));
  if(params.get('v')!=='1')throw new Error('Unsupported view version');
  const result={};
  for(const [field,value] of params){
    if(field==='v')continue;
    if(!ids.has(field)||nested&&field==='tab')throw new Error('Unsupported view field');
    let item=field==='tab'?pack(value,true):field==='rows'?JSON.parse(value):value;
    if(Object.hasOwn(values,field)){
      const index=values[field].indexOf(value);
      if(index<0)throw new Error('Unsupported view value');
      item=String(index);
    }
    result[ids.get(field)]=item;
  }
  return result;
}
function unpack(value,nested=false){
  if(!value||typeof value!=='object'||Array.isArray(value)||Object.keys(value).length>fields.length)
    throw new Error('Invalid view record');
  const params=new URLSearchParams({v:'1'});
  for(const [id,item] of Object.entries(value)){
    const field=names.get(id);
    if(!field||nested&&field==='tab')throw new Error('Invalid view field');
    if(field==='tab')params.set(field,unpack(item,true).slice(1));
    else if(field==='rows'&&Array.isArray(item))params.set(field,JSON.stringify(item));
    else if(typeof item==='string'){
      const decoded=Object.hasOwn(values,field)?values[field][Number(item)]:item;
      if(decoded==null)throw new Error('Invalid view value');
      params.set(field,decoded);
    }
    else throw new Error('Invalid view value');
  }
  const hash='#'+params.toString();
  if(hash.length>MAX_LENGTH)throw new Error('View exceeds link limit');
  return hash;
}
export function compactViewHash(hash){
  if(hash.length>MAX_LENGTH)return hash;
  try{
    const packed=pack(hash),text=JSON.stringify(packed);
    if(text.length>MAX_LENGTH)return hash;
    const compact='#s=2.'+compressLink(text);
    const plain='#s=2~'+new URLSearchParams(Object.entries(packed).map(([id,value])=>
      [id,typeof value==='string'?value:JSON.stringify(value)])).toString();
    // Already-short URLs keep their readable representation.
    return [hash,plain,compact].reduce((best,value)=>value.length<best.length?value:best);
  }catch{return hash;}
}
export function expandViewHash(hash){
  if(typeof hash!=='string'||hash.length>MAX_LENGTH)return null;
  if(!hash.startsWith('#s='))return hash;
  try{
    if(hash.startsWith('#s=2~')){
      const packed=Object.create(null);
      for(const [id,value] of new URLSearchParams(hash.slice(5))){
        const field=names.get(id);
        packed[id]=field==='tab'||field==='rows'?JSON.parse(value):value;
      }
      return unpack(packed);
    }
    if(!hash.startsWith('#s=2.'))return null;
    const text=decompressLink(hash.slice(5));
    return text?unpack(JSON.parse(text)):null;
  }catch{return null;}
}
