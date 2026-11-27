// Decompile functions whose symbol name contains a pattern, without full auto-analysis.
// Usage (via analyzeHeadless -postScript): DecompileBySymbol.java <pattern> <outfile> [maxFunctions]
// Relies on the Mach-O symbol table (both Research binaries ship unstripped). Function bodies are
// recovered as [symbol address, next symbol address) because ld64 emits n_size=0 for these symbols.

import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressSet;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionManager;
import ghidra.program.model.symbol.SourceType;
import ghidra.program.model.symbol.Symbol;
import ghidra.program.model.symbol.SymbolIterator;
import ghidra.program.model.symbol.SymbolTable;
import ghidra.program.model.symbol.SymbolType;
import ghidra.program.disassemble.Disassembler;

import java.io.PrintWriter;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

public class DecompileBySymbol extends GhidraScript {

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        String pattern = args.length > 0 ? args[0] : "dispatch_gate";
        String outPath = args.length > 1 ? args[1] : "/tmp/decomp.txt";
        int maxFunctions = args.length > 2 ? Integer.parseInt(args[2]) : 8;

        // Collect every function symbol, sorted by address, so we can bound each body.
        List<Symbol> functions = new ArrayList<>();
        SymbolTable st = currentProgram.getSymbolTable();
        SymbolIterator it = st.getAllSymbols(true);
        while (it.hasNext()) {
            Symbol s = it.next();
            SymbolType t = s.getSymbolType();
            if (t == SymbolType.FUNCTION || t == SymbolType.LABEL) {
                functions.add(s);
            }
        }
        functions.sort(Comparator.comparing(Symbol::getAddress));
        println("function symbols: " + functions.size());

        // Targets may be given as 0xSTART-0xEND when DWARF knows the exact extent but the
        // Mach-O symbol table does not (ld64 n_size == 0 here).
        List<Symbol> targets = new ArrayList<>();
        List<Address> explicitEnd = new ArrayList<>();
        if (pattern.startsWith("0x")) {
            for (String hex : pattern.split(",")) {
                String h = hex.trim();
                Address endAddr = null;
                if (h.contains("-")) {
                    String[] parts = h.split("-");
                    h = parts[0].trim();
                    endAddr = currentProgram.getAddressFactory().getDefaultAddressSpace()
                            .getAddress(parts[1].trim());
                }
                Address a = currentProgram.getAddressFactory().getDefaultAddressSpace()
                        .getAddress(h);
                Symbol s = st.getPrimarySymbol(a);
                if (s == null) {
                    s = st.createLabel(a, "func_" + h.replace("0x", ""), SourceType.USER_DEFINED);
                }
                targets.add(s);
                explicitEnd.add(endAddr);
            }
        } else {
            for (Symbol s : functions) {
                if (s.getName().contains(pattern)) {
                    targets.add(s);
                    explicitEnd.add(null);
                }
            }
        }
        println("matching '" + pattern + "': " + targets.size());

        DecompInterface ifc = new DecompInterface();
        if (!ifc.openProgram(currentProgram)) {
            println("decompiler failed to open program");
            return;
        }

        FunctionManager fm = currentProgram.getFunctionManager();
        try (PrintWriter out = new PrintWriter(outPath)) {
            out.println("// program: " + currentProgram.getName());
            out.println("// image base: " + currentProgram.getImageBase());
            out.println("// pattern: " + pattern);
            out.println("// matching symbols: " + targets.size());
            int produced = 0;
            for (int ti = 0; ti < targets.size(); ti++) {
                Symbol s = targets.get(ti);
                if (produced >= maxFunctions) {
                    break;
                }
                Address entry = s.getAddress();
                Address end = explicitEnd.get(ti) != null ? explicitEnd.get(ti)
                        : nextFunctionAddress(functions, entry);
                if (end == null) {
                    continue;
                }
                long extent = end.subtract(entry);
                if (extent <= 0 || extent > 0x40000) { // skip bogus extents (>256 KB)
                    out.println("\n// SKIP " + s.getName() + " extent=" + extent);
                    continue;
                }
                Function f = fm.getFunctionAt(entry);
                if (f == null) {
                    try {
                        AddressSet body = new AddressSet(entry, end.subtract(1));
                        Disassembler dis = Disassembler.getDisassembler(currentProgram, monitor, null);
                        dis.disassemble(entry, body, false);
                        f = currentProgram.getListing()
                                .createFunction(s.getName(), entry, body, SourceType.IMPORTED);
                    } catch (Exception e) {
                        out.println("\n// CREATE FAILED " + s.getName() + " : " + e.getMessage());
                        continue;
                    }
                }
                out.println("\n//=== " + s.getName() + " 0x" + entry + " extent=" + extent + " bytes ===");
                DecompileResults dr = ifc.decompileFunction(f, 120, monitor);
                if (dr != null && dr.decompileCompleted()) {
                    out.println(dr.getDecompiledFunction().getC());
                } else {
                    out.println("// decompile incomplete: " + (dr == null ? "null" : dr.getErrorMessage()));
                }
                produced++;
            }
            out.println("\n// produced " + produced + " decompilations");
        }
        ifc.dispose();
        println("wrote " + outPath);
    }

    private Address nextFunctionAddress(List<Symbol> sorted, Address entry) {
        for (Symbol s : sorted) {
            if (s.getAddress().compareTo(entry) > 0) {
                return s.getAddress();
            }
        }
        return null;
    }
}
