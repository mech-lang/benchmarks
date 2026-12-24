import assert from 'node:assert/strict';
import {cameraDomain,clampScatterDomain,scatterCoordinates,tickStep} from '../src/scatter_controls.mjs';

const bounds={left:80,top:30,w:800,h:500};
const fitted={xMin:0,xMax:8,yMin:0,yMax:10};
const limits={xMin:0,xMax:10,yMin:0,yMax:16};
const point={x:280,y:330};
const coordinates=scatterCoordinates(fitted,bounds);
assert.equal(coordinates.x(2),point.x);
assert.equal(coordinates.y(4),point.y);

const zoomed=cameraDomain(fitted,fitted,limits,bounds,point,point,2);
assert.deepEqual(zoomed,{xMin:1,xMax:5,yMin:2,yMax:7});
const dragged=cameraDomain(zoomed,fitted,limits,bounds,point,{x:480,y:430},1);
assert.deepEqual(dragged,{xMin:0,xMax:4,yMin:3,yMax:8});
const pinned=cameraDomain(limits,fitted,limits,bounds,point,{x:0,y:1000},1);
assert.deepEqual(pinned,limits);
assert.deepEqual(cameraDomain(fitted,fitted,limits,bounds,point,point,0),limits);
const deep=cameraDomain(fitted,fitted,limits,bounds,point,point,1e9);
assert.equal(deep.xMax-deep.xMin,8/64);
assert.equal(deep.yMax-deep.yMin,10/64);
assert.deepEqual(clampScatterDomain({xMin:-9,xMax:23,yMin:100,yMax:104},limits,fitted),
  {xMin:0,xMax:10,yMin:12,yMax:16});
assert.equal(tickStep(1,800,64,true),.125);
assert.equal(tickStep(1,800,64,false),1);
console.log('Scatter controls: zoom anchors, inverted Y, limits and adaptive ticks PASS');
