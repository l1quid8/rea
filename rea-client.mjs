import { Client } from '/Users/tylercaldwell/.npm/_npx/99336612077b7094/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js';
import { StdioClientTransport } from '/Users/tylercaldwell/.npm/_npx/99336612077b7094/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js';
import { writeFile, readFile } from 'node:fs/promises';
const client = new Client({name:'null-rea-inspection',version:'1.0'});
const transport = new StdioClientTransport({command:process.execPath,args:['/Users/tylercaldwell/.npm/_npx/af752b90495482d7/node_modules/rea-agents/scripts/rea.mjs','mcp'],stderr:'pipe'});
await client.connect(transport);
try {
if(process.argv[2]==='batch') {
const target=process.argv[3];
for(const [name,args] of [['open_binary',{path:target}],['binary_session',{}],['binary_overview',{}],['inspect_artifact',{}],['get_evidence_bundle',{}]]) {
 const result=await client.callTool({name,arguments:args},undefined,{timeout:120000});
 await writeFile(`evidence/${process.argv[4]||'batch'}-${name}.json`,JSON.stringify(result,null,2));
 console.log(name,JSON.stringify(result).slice(0,1800));
}
} else {
const name=process.argv[2];
const result=name ? await client.callTool({name,arguments:JSON.parse(process.argv[3]?.startsWith('@') ? await readFile(process.argv[3].slice(1),'utf8') : process.argv[3]||'{}')},undefined,{timeout:120000}) : await client.listTools();
await writeFile(process.argv[4]||'evidence/tools.json',JSON.stringify(result,null,2));
console.log(JSON.stringify(result,null,2));
}
} finally { await client.close(); }
