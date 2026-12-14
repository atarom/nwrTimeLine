import re
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
mock="""window.trace={requests:[],clears:0,version:null,fits:[],reads:0,layerCount:0,sourceCount:0};HTMLCanvasElement.prototype.getContext=()=>({getExtension:()=>null});window.ol={Map:class{constructor(options){trace.layers=options.layers;trace.layerCount=options.layers.length}getSize(){return [800,600]}updateSize(){}},View:class{getProjection(){return 'EPSG:3857'}cancelAnimations(){}fit(e,o){trace.fits.push(o.duration)}},source:{OSM:class{},Vector:class{constructor(){trace.sourceCount++}clear(){trace.clears++;trace.version=null}addFeatures(f){trace.version=f[0].properties.version}getExtent(){return [1,1,2,2]}}},format:{GeoJSON:class{readFeatures(data,options){trace.reads++;trace.projections=options;return data.features}}},layer:{Tile:class{constructor(o){this.options=o}},WebGLVector:class{constructor(o){this.options=o}},Vector:class{}},proj:{fromLonLat:p=>p},extent:{isEmpty:()=>false}};const orig=window.fetch.bind(window);window.fetch=(url,options={})=>{if(!String(url).startsWith('https://api.openstreetmap.org/'))return orig(url,options);const path=new URL(url).pathname.split('/').slice(3).join('/');trace.requests.push(path);const time='2020-01-01T00:00:00Z';const way=(version,nodes,visible=true)=>({type:'way',id:10,version,timestamp:time,nodes,visible});const data=path==='way/10/history.json'?{elements:[way(1,[1,2]),way(2,[1,3]),way(3,[1,4]),way(4,[],false)]}:path.startsWith('node/')?{elements:[{type:'node',id:Number(path.split('/')[1]),version:1,timestamp:time,lat:1,lon:Number(path.split('/')[1]),visible:true}]}:null;return new Promise((resolve,reject)=>{const timer=setTimeout(()=>resolve(new Response(JSON.stringify(data),{status:200})),path==='node/4/history.json'?1200:20);options.signal?.addEventListener('abort',()=>{clearTimeout(timer);reject(options.signal.reason)},{once:true})})};"""
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=which('chromium') or None,args=['--no-sandbox'])
    page=browser.new_page()
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    html=re.sub(r'<script[^>]*>.*?</script>|<link[^>]*>','',(root/'index.html').read_text(),flags=re.S)
    page.set_content(html)
    page.evaluate('()=>{'+mock+'}')
    code='\n'.join(re.sub(r'^import .*?;\n|\bexport (?=(?:async )?(?:class|const|function)\b)','',(root/'js'/name).read_text(),flags=re.M) for name in ['cache.js','osm.js','geometry.js','overpass.js','export.js','map.js','app.js'])
    page.evaluate('()=>{'+code+'}')
    page.fill('#elementId','10')
    page.select_option('#engine','osm')
    page.click('#loadElement')
    page.wait_for_function('trace.version===1')
    assert page.locator('#versionList li').nth(0).locator('.way-length').inner_text()!='—'
    assert page.locator('#versionList li').nth(0).locator('.way-delta').inner_text()=='—'
    assert page.locator('#versionList li').nth(1).locator('.way-length').inner_text()=='—'
    assert page.locator('#calculateLengths').is_visible()
    def move(i,release=False):
        return page.evaluate('''([i,release])=>{const s=document.querySelector('#slider');s.value=i;s.dispatchEvent(new Event('input',{bubbles:true}));if(release)s.dispatchEvent(new Event('change',{bubbles:true}));return {version:trace.version,clears:trace.clears,requests:trace.requests.length,selection:document.querySelector('#selection').textContent,geo:document.querySelector('#geo').disabled}}''',[i,release])
    before=page.evaluate('trace.clears')
    state=move(1,True)
    assert state['version']==1 and state['clears']==before and state['geo'] and 'mapa: v1' in state['selection'],state
    page.wait_for_function('trace.version===2')
    assert page.locator('#versionList li').nth(1).locator('.way-delta').inner_text().startswith('+')
    assert 'increase' in page.locator('#versionList li').nth(1).locator('.way-delta').get_attribute('class')
    state=move(0)
    assert state['version']==1 and not state['geo'],state
    state=move(1)
    assert state['version']==2 and not state['geo'],state
    assert page.evaluate('trace.fits.every(v=>v===0)')
    assert page.evaluate('trace.reads===2 && trace.sourceCount===1 && trace.layerCount===2 && trace.projections.featureProjection==="EPSG:3857"')
    page.click('#toggleZoomLock')
    fits=page.evaluate('trace.fits.length')
    move(0)
    assert page.evaluate('trace.fits.length')==fits
    move(1)
    page.click('#toggleZoomLock')
    before=page.evaluate('trace.requests.length')
    state=move(2)
    assert state['version']==2 and state['requests']==before and state['geo'],state
    move(0)
    page.wait_for_timeout(250)
    assert page.evaluate('trace.version===1 && !trace.requests.includes("node/4/history.json")')
    move(2,True)
    page.wait_for_function('trace.requests.includes("node/4/history.json")')
    state=move(1)
    assert state['version']==2 and not state['geo'],state
    page.wait_for_timeout(1300)
    assert page.evaluate('trace.version===2')
    move(3)
    page.wait_for_function('trace.version===null && document.querySelector("#selection").textContent.includes("Eliminado")')
    assert page.locator('#geo').is_disabled()
    assert page.locator('#versionList li').nth(3).locator('.way-length').inner_text()=='—'
    before=page.evaluate('trace.clears')
    page.click('#calculateLengths')
    page.wait_for_function('trace.requests.filter(v=>v==="node/4/history.json").length===2')
    page.click('#cancel')
    assert page.locator('#versionList li').nth(2).locator('.way-length').inner_text()=='—'
    page.click('#calculateLengths')
    page.wait_for_function('document.querySelector("#status").textContent.includes("3/3 versiones disponibles")')
    assert page.locator('#versionList li').nth(2).locator('.way-delta').inner_text().startswith('+')
    assert page.locator('#calculateLengths').is_disabled()
    assert page.evaluate('trace.version===null && trace.clears==='+str(before))
    assert page.locator('#geo').is_disabled()
    assert not errors,errors
    print('Slider: caché inmediata, sin borrado anticipado, cancelación, capa persistente, proyección, bloqueo, cambio sin animación y versión eliminada: OK')
    browser.close()
