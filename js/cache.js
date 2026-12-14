const TTL=24*60*60*1000;
export class Cache{
constructor(){this.memory=new Map();this.db=typeof indexedDB==='undefined'?Promise.resolve(null):new Promise(resolve=>{try{const r=indexedDB.open('nwrTimeLine',1);r.onupgradeneeded=()=>r.result.createObjectStore('records');r.onsuccess=()=>{r.result.onversionchange=()=>r.result.close();resolve(r.result)};r.onerror=()=>resolve(null);r.onblocked=()=>resolve(null)}catch{resolve(null)}})}
async operation(mode,fn){try{const db=await this.db;if(!db)return;return await new Promise(resolve=>{const tx=db.transaction('records',mode);const r=fn(tx.objectStore('records'));tx.oncomplete=()=>resolve(r.result);tx.onerror=tx.onabort=()=>resolve(undefined)})}catch{return undefined}}
async get(key,asOf){const record=this.memory.get(key)||await this.operation('readonly',s=>s.get(key));if(record&&Date.now()-record.time<TTL&&(!asOf||record.time>=Date.parse(asOf))){this.memory.set(key,record);return record.data}return undefined}
async put(key,data){const record={time:Date.now(),data};this.memory.set(key,record);await this.operation('readwrite',s=>s.put(record,key));return data}
async clear(){this.memory.clear();await this.operation('readwrite',s=>s.clear())}
}
