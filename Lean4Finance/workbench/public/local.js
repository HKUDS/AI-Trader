// Opt-in browser persistence. PDFs are never part of a draft API request.
function transaction(mode,fn){
 return new Promise((resolve,reject)=>{
    const open=indexedDB.open('FinLeanLocal',1)
    open.onupgradeneeded=()=>open.result.createObjectStore('drafts',{keyPath:'key'})
    open.onerror=()=>reject(new Error('无法访问本机草稿存储'))
    open.onsuccess=()=>{
       const db=open.result,tx=db.transaction('drafts',mode),store=tx.objectStore('drafts')
       const q=fn(store)
       tx.oncomplete=()=>{resolve(q.result);db.close()}
       tx.onabort=tx.onerror=()=>{db.close();reject(new Error('保存失败，请检查浏览器可用空间'))}
    }
 })
}
export const drafts=()=>transaction('readonly',s=>s.getAll())
export const persist=data=>transaction('readwrite',s=>s.put(data))
export const remove=key=>transaction('readwrite',s=>s.delete(key))

