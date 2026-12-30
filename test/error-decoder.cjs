
// Usage: node test/error-decoder.cjs [path/to/error-decoder.js]
const fs=require("fs"),vm=require("vm"),path=require("path"),assert=require("assert");
const file=process.argv[2]||path.join(__dirname,"../site/assets/error-decoder.js");
const source=fs.readFileSync(file,"utf8");
function element(){return {children:[],style:{},textContent:"",value:"",className:"",listeners:{},
 get firstChild(){return this.children[0]||null;},
 appendChild(c){this.children.push(c);return c;},
 removeChild(c){this.children.splice(this.children.indexOf(c),1);return c;},
 addEventListener(n,f){this.listeners[n]=f;}};}
const input=element(),button=element(),out=element();
const document={readyState:"complete",getElementById(id){return {"decoder-input":input,"decoder-run":button,"decoder-out":out}[id];},
 createElement:element,querySelectorAll(){return [];},addEventListener(){}};
vm.runInNewContext(source,{document,location:{hostname:"localhost"},fetch(){throw new Error("unexpected network request");}});
const Q=String.fromCharCode(96);
const q=s=>Q+s+Q;
function decode(text){input.value=text;button.listeners.click();return out.children.map(b=>b.children[0]?b.children[0].textContent:"");}
const cases=[
 ["error: package.blood: 9:9: Grant needs a field 'source'", "Grant is missing source"],
 ["refused request: package.blood: 9:9: Grant needs a field 'source'", "Grant is missing source"],
 ["[check] rejected missing_provider: layer "+q("http.Client.Live")+" needs "+q("tls.Tls")+", which nothing provides here — add a layer for "+q("tls.Tls")+" to the same "+q("provide { ... }"), "Missing tls.Tls capability"],
 ["[check] rejected service_wiring: this call needs "+q("tls.Tls")+", which the enclosing definition does not hold — write "+q("needs { tls.Tls }")+" on it, or provide it at the root", "Missing tls.Tls capability"],
 ["[check] rejected service_wiring: this call needs "+q("crypto.Crypto")+", which the enclosing definition does not hold", "Missing crypto.Crypto capability"],
 ["pkg: official package 'crypto.openssl' not found in workspace.blood of fetched repository", "OpenSSL backend removed in Blood 0.0.28"],
 ["pkg: official package 'tls.openssl' not found in workspace.blood of fetched repository", "OpenSSL backend removed in Blood 0.0.28"],
 ["[load] rejected unbound_name: crypto.openssl.Live is not bound; in 0.0.28: removed with pkg/crypto/openssl", "OpenSSL backend removed in Blood 0.0.28"],
 ["[load] rejected unbound_name: tls.openssl.Live is not bound; in 0.0.28: removed with pkg/tls/openssl", "OpenSSL backend removed in Blood 0.0.28"],
 ["[load] rejected unbound_name: http.ClientTls is not bound; in 0.0.27: removed", "http.ClientTls was removed"],
 ["error: package.lock: external dependency 'csv' in package 'todo' (package.blood) needs blood pkg lock", "package.lock needs to be updated"],
 ["error: package.lock: "+q("tls.openssl")+" exceeds its package.blood edge: the dep has no locked entry", "package.lock needs to be updated"],
 ["error: package.lock: "+q("http")+" exceeds its package.blood edge: the ref pin (expected refs/tags/v0.0.28 for toolchain 0.0.28; run blood pkg update)", "package.lock needs to be updated"],
 ["error: "+q("let mut")+" was removed; write "+q("let")+" instead", "let mut was removed"],
 ["[access] rejected moved_read_param: cannot move out of read parameter "+q("v"), "Moving out of a borrowed parameter"],
 ["[check] rejected service_wiring: this call needs "+q("std.sys.Fs"), "Missing needs"],
 ["trap: bounds_check", "Runtime trap: index out of bounds"],
 ["unbound_name: Some. Hint: Some(x) is .Some(x)", "Some needs a leading dot"]
];
for(const [text,title] of cases){
 const got=decode(text);
 assert(got.includes(title), "Expected "+title+" for "+text+"; got "+JSON.stringify(got));
}
const unrelated=decode("[check] rejected service_wiring: this call needs "+q("std.sys.Fs")+", which the enclosing definition does not hold");
assert.deepEqual(unrelated,["Missing needs"]);
assert(!decode("hello world").some(t=>t && t!==""));
console.log("Decoder tests passed: "+(cases.length+2)+" cases ("+file+")");
