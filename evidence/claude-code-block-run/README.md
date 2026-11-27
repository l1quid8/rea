# Claude.app code-block "Run" (Play icon) — static REA notes
Source: /Applications/Claude.app/Contents/Resources/ion-dist/assets/v1 (loose, not app.asar). Read-only.
- c368fdb57-DsTPtGNL.js: code-block component. Hover toolbar `absolute top-2 end-2`: Play button (aria "Run in terminal", only when runnable) BEFORE Copy button. onClick -> ctx.run(blockId, code.trimEnd()). Output shown under block in max-h 160px scrolling <pre> from store `inlineRun{id,output,altScreen,error,errorKind,settled}`, with dismissInlineRun.
- Gate: ctx non-null AND (shell language, or PowerShell when on Windows, or untagged/"text" block that looks like a command) AND two further exclusion checks. c19e90103 variant also treats a `!`-prefixed "text" block as a command.
- c11959232-DoFe4ab2.js: provider. run(e,t) -> runInline in the session's shell PTY (writeShellPty); openInTerminal / openTerminal; cancel writes to the PTY + cancelInlineRun. runCaptured (local sessions only) captures output, used by "Run in terminal and send output to Claude" (c19e90103, id p7SQEoFLRf). Telemetry tag "code_block_run".
- c03935b01: terminal tab store; evicting a session cancels its inline run.
