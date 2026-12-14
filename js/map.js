export function createMap(target,ol=globalThis.ol){
if(!ol?.Map){target.textContent='OpenLayers no disponible. Comprueba la conexión; el historial y las exportaciones siguen disponibles.';return null}
const source=new ol.source.Vector({wrapX:false}),format=new ol.format.GeoJSON(),view=new ol.View({center:ol.proj.fromLonLat([-3.7,39.4]),zoom:6,minZoom:2,maxZoom:24}),base=new ol.layer.Tile({className:'dark-base-layer',source:new ol.source.OSM({url:'https://tile.openstreetmap.org/{z}/{x}/{y}.png',maxZoom:19,referrerPolicy:'strict-origin-when-cross-origin'})});
const style={'stroke-color':'#1dacd6','stroke-width':4,'fill-color':'rgba(29,172,214,0.25)','circle-radius':6,'circle-fill-color':'#1dacd6','circle-stroke-color':'#08457e','circle-stroke-width':2};
const canvas=document.createElement('canvas'),gl=canvas.getContext('webgl')||canvas.getContext('webgl2');
const webgl=Boolean(gl&&ol.layer.WebGLVector);
gl?.getExtension('WEBGL_lose_context')?.loseContext();
const vector=webgl?new ol.layer.WebGLVector({source,style,disableHitDetection:true}):new ol.layer.Vector({source,style});
const map=new ol.Map({target,layers:[base,vector],view});
const prepared=new WeakMap();
let shown=null;
function clear(){if(shown!==null)source.clear(true);shown=null}
function show(data,locked=false){if(!data.features.length){clear();return false}if(shown!==data){let features=prepared.get(data);if(!features){features=format.readFeatures(data,{dataProjection:'EPSG:4326',featureProjection:view.getProjection()});prepared.set(data,features)}source.clear(true);source.addFeatures(features);shown=data}if(!locked){const extent=source.getExtent(),size=map.getSize();if(size?.[0]>30&&size?.[1]>30&&extent.every(Number.isFinite)&&!ol.extent.isEmpty(extent)){view.cancelAnimations();view.fit(extent,{size,padding:[15,15,15,15],maxZoom:19,duration:0})}}return true}
return {show,clear,resize:()=>map.updateSize(),renderer:webgl?'WebGL':'Canvas'};
}
