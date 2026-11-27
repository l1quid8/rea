from pathlib import Path
import json,hashlib
base=Path('evidence/dot-start-aeon/source');out=Path('evidence/dot-start-aeon');items=[]
initial='/webview/assets/app-initial-c95ddb62696e.js';shared='/webview/assets/app-shared-2eda13eb7044.js';main='/.vite/build/main-JI9qDiXp.js';native='/.vite/build/src-CsH31EEu.js';transport='/.vite/build/src-CSKkIr_z.js';network='/.vite/build/application-network-startup-BG13czUt.js'
def take(id,path,start,end=None,length=None):
 b=(base/path.lstrip('/')).read_bytes();s=b.decode();a=s.index(start);z=s.index(end,a+len(start)) if end else a+length;frag=s[a:z];off=len(s[:a].encode());items.append(dict(id=id,path=path,byteOffset=off,byteLength=len(frag.encode()),sourceSHA256=hashlib.sha256(b).hexdigest(),excerptSHA256=hashlib.sha256(frag.encode()).hexdigest(),code=frag))
take('01-request-builder',shared,'async function $ot(','function est(')
take('02-instruction-tool-preparation',initial,'async function Han(','function Uan(')
take('03-builder-aeon-gates',initial,'async buildNewConversationParams(','async prepareConversation(')
take('04-aeon-defaults',initial,'function lan(','function uan(')
take('05-aeon-skills-model-policy',initial,'function $an(','function ton(')
take('06-durable-filter',initial,'function Cpn(','async function Epn(')
take('07-start-request-finalization',initial,'async function Dpn(','function Opn(')
take('08-send-start-request',initial,'async createConversation(e,t,n,r,i,a){',length=2900)
take('09-memory-pipeline-gate',initial,'async readCreationInputs(e,t){','async readInputs(')
take('10-memory-pipeline-selection',initial,'async function FBo(','var ') # ends before next var; captures adjacent helper if any
# explicit object shaping helpers
take('11-network-config',initial,'function ton(','var non;')
take('12-host-mcp-selection',initial,'function gDn(','function _Dn(')
take('13-dynamic-tool-builder',initial,'function plu(','var mlu;')
take('14-dynamic-namespaces',initial,'function T1l(','var E1l,')
take('15-dynamic-tool-filter',shared,'function kit(','var Ait,')
take('16-dynamic-enabled-tools-key',shared,'function Oit(','var Ait,')
take('17-dynamic-request-bridge',initial,'function fDn(','function pDn(')
take('18-dynamic-request-handler',initial,'case`dynamic-tools-for-thread-start-requested`:',length=3400)
take('19-thread-configuration-bridge',main,'var ZI=class','QI=')
take('20-mcp-config-builder',main,'async buildMcpCodexConfig(','async ensureDirectory(')
take('21-host-request-transport',main,'var Rue=','Bue=')
take('22-bridge-cloud-adapter',main,'case`mcp-request`:',length=2200)
take('23-cloud-request-adapter',transport,'Jr=new Set(', 'function Zr(')
take('24-wire-serializer',transport,'function Zr(','function Qr(')
take('25-message-delivery',native,'sendMessage(e,t,r){let i=this.options.getConnection();','observeIncomingMessage(')
take('26-durable-endpoint',main,'var _ue=','var vue=')
take('27-transport-selection-auth',main,'function L5(','var r1e=')
take('28-http-read-wrapper',main,'JZe=class','r8=class')
take('29-wrapper-read-schema',main,'UZe=',length=1200)
take('30-websocket-connect',network,'var qo=','function Yo(')
take('31-native-start-dispatch',native,'async function HM(','var UM=')
(out/'excerpts.json').write_text(json.dumps(items,indent=2))
lines=['Exact excerpts from the installed archive. UTF-8 byte offsets are within each entry.','']
for item in items:
 lines += [item['id'],item['path'],f"byteOffset={item['byteOffset']} byteLength={item['byteLength']}",f"sourceSHA256={item['sourceSHA256']}",item['code'],'']
(out/'excerpts.txt').write_text('\n'.join(lines))
print(json.dumps([{'id':x['id'],'size':x['byteLength']} for x in items],indent=2))
