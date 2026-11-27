import { Client } from '/Users/tylercaldwell/.npm/_npx/99336612077b7094/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js';
import { StdioClientTransport } from '/Users/tylercaldwell/.npm/_npx/99336612077b7094/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js';
import { writeFile } from 'node:fs/promises';
import { createInterface } from 'node:readline';
process.env.GHIDRA_INSTALL_DIR='/Users/tylercaldwell/Downloads/REA/tools/ghidra_12.1.4_PUBLIC';
process.env.JAVA_HOME='/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home';
process.env.REA_GHIDRA_STARTUP_TIMEOUT_MS='1800000';
const client=new Client({name:'null-rea-ghidra',version:'1.0'});
const transport=new StdioClientTransport({command:process.execPath,args:['/Users/tylercaldwell/.npm/_npx/af752b90495482d7/node_modules/rea-agents/scripts/rea.mjs','mcp'],env:{...process.env},stderr:'pipe'});
transport.stderr?.on('data', d=>process.stderr.write(d));
await client.connect(transport); console.log('READY');
for await(const line of createInterface({input:process.stdin})) {
 try { const {name,args={},out=name}=JSON.parse(line); if(name==='quit') break;
 const r=await client.callTool({name,arguments:args},undefined,{timeout:1800000});
 await writeFile(`evidence/ghidra-${out}.json`,JSON.stringify(r,null,2));
 console.log('DONE',out,JSON.stringify(r).slice(0,1800));
 } catch(e) { console.error('ERROR',e.message); }
}
await client.close();
