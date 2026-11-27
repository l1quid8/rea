// @bun @bytecode
// (c) Anthropic PBC. All rights reserved. Use is subject to the Legal Agreements outlined here: https://code.claude.com/docs/en/legal-and-compliance.

// Version: 2.1.332
import{b,Do}from"/$bunfs/root/chunk-kn4g4q73.js";import{c,m}from"/$bunfs/root/chunk-ggw9fgdz.js";import{t}from"/$bunfs/root/chunk-7f9wwz2z.js";import{nt}from"/$bunfs/root/chunk-gsfsf27m.js";import{it}from"/$bunfs/root/chunk-dym8vc70.js";import{Ef}from"/$bunfs/root/chunk-e49737k9.js";import{vt}from"/$bunfs/root/chunk-fapcxpyn.js";import{Rt}from"/$bunfs/root/chunk-bvxf13mq.js";import{K1e}from"/$bunfs/root/chunk-jv6re4pn.js";import{gMe}from"/$bunfs/root/chunk-nrrqg1hm.js";import{xIt}from"/$bunfs/root/chunk-ejppqm0g.js";import{ne}from"/$bunfs/root/chunk-wcztpp57.js";import{promises as n}from"fs";import*as w from"os";import*as o from"path";var bJs="com.anthropic.claude-code-url-handler",f="Claude Code URL Handler",h="claude-code-url-handler.desktop",P="Claude Code URL Handler.app",d=o.join(w.homedir(),"Applications",P),u=o.join(d,"Contents","MacOS","claude");function l(){return o.join(xIt(),"applications",h)}var p=`HKEY_CURRENT_USER\\Software\\Classes\\${K1e}`,k=`${p}\\shell\\open\\command`,g=86400000;function y(e){return`Exec="${e}" --handle-uri %u`}function C(e){return`"${e}" --handle-uri "%1"`}async function D(e){let r=o.join(d,"Contents");try{await n.rm(d,{recursive:!0})}catch(s){if(b(s)!=="ENOENT")throw s}await n.mkdir(o.dirname(u),{recursive:!0});let i=`<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleIdentifier</key>
  <string>${bJs}</string>
  <key>CFBundleName</key>
  <string>${f}</string>
  <key>CFBundleExecutable</key>
  <string>claude</string>
  <key>CFBundleVersion</key>
  <string>1.0</string>
  <key>CFBundlePackageType</key>
  <string>APPL</string>
  <key>LSBackgroundOnly</key>
  <true/>
  <key>CFBundleURLTypes</key>
  <array>
    <dict>
      <key>CFBundleURLName</key>
      <string>Claude Code Deep Link</string>
      <key>CFBundleURLSchemes</key>
      <array>
        <string>${K1e}</string>
      </array>
    </dict>
  </array>
</dict>
</plist>`;await n.writeFile(o.join(r,"Info.plist"),i),await n.symlink(e,u),await vt("/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister",["-R",d],{useCwd:!1}),t(`Registered ${K1e}:// protocol handler at ${d}`)}async function _(e){await n.mkdir(o.dirname(l()),{recursive:!0});let r=`[Desktop Entry]
Name=${f}
Comment=Handle ${K1e}:// deep links for Claude Code
${y(e)}
Type=Application
NoDisplay=true
MimeType=x-scheme-handler/${K1e};
`;await n.writeFile(l(),r);let i=await Ef("xdg-mime");if(i){let{code:a}=await vt(i,["default",h,`x-scheme-handler/${K1e}`],{useCwd:!1});if(a!==0)throw Object.assign(Error(`xdg-mime exited with code ${a}`),{code:"XDG_MIME_FAILED"})}t(`Registered ${K1e}:// protocol handler at ${l()}`)}async function F(e){for(let r of[["add",p,"/ve","/d",`URL:${f}`,"/f"],["add",p,"/v","URL Protocol","/d","","/f"],["add",k,"/ve","/d",C(e),"/f"]]){let{code:i}=await vt("reg",r,{useCwd:!1});if(i!==0)throw Object.assign(Error(`reg add exited with code ${i}`),{code:"REG_FAILED"})}t(`Registered ${K1e}:// protocol handler in Windows registry`)}async function L(e){let r=e??await E();switch("darwin"){case"darwin":await D(r);break;case"linux":await _(r);break;case"win32":await F(r);break;default:throw Error("Unsupported platform: darwin")}}async function E(){let e=gMe();try{return await n.realpath(e),e}catch{return process.execPath}}async function S(e){try{switch("darwin"){case"darwin":return await n.readlink(u)===e;case"linux":return(await n.readFile(l(),"utf8")).includes(y(e));case"win32":{let{stdout:r,code:i}=await vt("reg",["query",k,"/ve"],{useCwd:!1});return i===0&&r.includes(C(e))}default:return!1}}catch{return!1}}async function iLa(e){if(Rt().disableDeepLinkRegistration==="disable")return;if(!["darwin","linux","win32"].includes("darwin"))return;let r=await E();if(await S(r))return;let i=o.join(nt(),".deep-link-register-failed");if(ne()&&e!==void 0){let a=await e.stat(it.state("deep-link-register-failed"));if(a.ok&&Date.now()-a.value.mtimeMs<g)return}else try{let a=await n.stat(i);if(Date.now()-a.mtimeMs<g)return}catch{}try{if(await L(r),c("deep_link_register"),t("Auto-registered claude-cli:// deep link protocol handler"),ne()&&e!==void 0)await e.delete(it.state("deep-link-register-failed"));else await n.rm(i,{force:!0}).catch(()=>{})}catch(a){let s=Do(a);if(m("deep_link_register",s??"register_failed"),t(`Failed to auto-register deep link protocol handler: ${a instanceof Error?a.message:String(a)}`,{level:"warn"}),s==="EACCES"||s==="ENOSPC")if(ne()&&e!==void 0)await e.write(it.state("deep-link-register-failed"),"",{publishDiscipline:"inPlace"});else await n.writeFile(i,"").catch(()=>{})}}
export{bJs,iLa};
