"""Pruebas de integración sin plugin externo. Ejecutar desde cualquier directorio:
    python -m pip install quickjs-ng
    python tests-integration-no-plugin.py
Usa un DOM simulado: no sustituye una prueba en navegador real.
"""
from pathlib import Path
import re
import quickjs

source = (Path(__file__).resolve().parent / "index.html").read_text(encoding="utf-8")
scripts = re.findall(r"<script>(.*?)</script>", source, re.S)
script = scripts[0].replace(
    'const hot=window.claude?.hot;',
    "globalThis.TEST={boot,loadExample,previewLoad,commitPendingLoad,filter:filtered,getPending:()=>pendingLoad,getRows:()=>rows,getVisible:()=>viewRows,getHooks:()=>VisorHooks}; return;\nconst hot=window.claude?.hot;"
)
assert script != scripts[0], "No se localizó el arranque para el arnés"
pre=r'''
const els={};function element(s){if(!els[s])els[s]={value:'',textContent:'',hidden:false,innerHTML:'',open:true,dataset:{},classList:{toggle(){}},addEventListener(type,fn){this['on'+type]=fn},setAttribute(){},scrollIntoView(){},focus(){}};return els[s]};
globalThis.document={querySelector:element,querySelectorAll:()=>[],addEventListener(){},createElement(){return {set src(v){this._src=v},set async(v){},set onload(v){this._load=v},set onerror(v){this._error=v}}},head:{appendChild(n){globalThis.pnode=n}}};
globalThis.URLSearchParams=class{constructor(q){this.q=q}get(k){let m=this.q.match(new RegExp('(?:\\?|&)'+k+'=([^&]*)'));return m?decodeURIComponent(m[1]):null}};globalThis.location={search:'?perfil=alpha'};globalThis.window={};globalThis.navigator={};globalThis.fetch=async url=>{globalThis.requests.push(url);if(url.includes('-alpha'))return {status:404,ok:false};return {status:200,ok:true,text:async()=> 'Cuenta,Ubicación,SKU,Almacén,Cantidad\na,MA01A1,S1,Saldos,2\na,MA02A1,S2,Merma,4'}};globalThis.requests=[];globalThis.console={error(){},info(){}};
globalThis.localStorage={data:{},setItem(k,v){if(this.fail)throw new Error('full');this.data[k]=v},getItem(k){return this.data[k]??null},removeItem(k){delete this.data[k]},key(i){return Object.keys(this.data)[i]??null},get length(){return Object.keys(this.data).length}};globalThis.setTimeout=()=>1;globalThis.clearTimeout=()=>{};
'''

def flush(context):
    while context.execute_pending_job():
        pass

# El perfil intenta cargar un plugin inexistente; no se registra ningún hook.
d = quickjs.Context()
d.eval(pre)
d.eval(script)
d.eval("globalThis.console={error(){globalThis.logged=(globalThis.logged||0)+1},info(){globalThis.logged=(globalThis.logged||0)+1}};pnode._error();TEST.boot({});TEST.loadExample()")
flush(d)
assert d.eval("requests.join('|')") == 'datos-ejemplo-alpha.csv|datos-ejemplo.csv'
assert d.eval("TEST.getHooks().applyPlugin('unknown',false,{})===false")
assert d.eval("TEST.getPending().rows.length===2")
assert d.eval("TEST.getPending().visibleRows.length===2")
assert d.eval("globalThis.logged===undefined")
d.eval("TEST.commitPendingLoad()")
assert d.eval("TEST.getVisible().length===2")
assert d.eval("TEST.filter().length===2")
assert d.eval("JSON.parse(localStorage.data['visorinv.perfil.alpha.datos.v1']).rows.length===2")
assert d.eval("globalThis.logged===undefined")
d.eval("element('#undoLoad').onclick()")
assert d.eval("TEST.getRows().length===0")

# Si el CSV del perfil devuelve un error distinto de 404, no se usa el general.
d.eval("requests=[];globalThis.fetch=async url=>{requests.push(url);return {status:500,ok:false}};TEST.loadExample()")
flush(d)
assert d.eval("requests.length===1")
assert d.eval("element('#loadMsg').textContent.includes('HTTP 500')")

# Al borrar el perfil activo se conservan los datos de otros perfiles.
d.eval("localStorage.data={'visorinv.perfil.alpha.datos.v1':'{}','visorinv.perfil.beta.datos.v1':'{}','visorinv.datos.v1':'{}','other':'ok'};globalThis.confirm=()=>true;element('#btnWipeAll').onclick()")
assert d.eval("localStorage.data['visorinv.perfil.alpha.datos.v1']===undefined")
assert d.eval("localStorage.data['visorinv.perfil.beta.datos.v1']==='{}'")
assert d.eval("localStorage.data['visorinv.datos.v1']==='{}'")
assert d.eval("localStorage.data.other==='ok'")
print('PASS: integración con plugin ausente, carga, respaldo, errores y aislamiento de perfil')
