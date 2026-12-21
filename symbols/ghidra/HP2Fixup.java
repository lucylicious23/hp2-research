// HP2: create functions Ghidra missed (vtable slots, callback tables) from missing_funcs.tsv, then re-analyze changes.
// TSV: address \t missing|inside \t containing \t sources   (only "missing" rows are used)
//@category HP2
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.*;

import java.io.*;
import java.nio.charset.StandardCharsets;

public class HP2Fixup extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        File tsv = args.length > 0 ? new File(args[0]) : askFile("Missing functions TSV (missing_funcs.tsv)", "Create");
        Listing listing = currentProgram.getListing();
        int created = 0, existed = 0, failed = 0;
        try (BufferedReader r = new BufferedReader(new InputStreamReader(new FileInputStream(tsv), StandardCharsets.UTF_8))) {
            String line;
            while ((line = r.readLine()) != null) {
                String[] p = line.split("\t", -1);
                if (p.length < 2 || !p[1].equals("missing")) continue;
                Address a = toAddr(Long.parseLong(p[0], 16));
                if (getFunctionAt(a) != null) { existed++; continue; }
                if (getFunctionContaining(a) != null) { failed++; continue; }
                if (listing.getInstructionAt(a) == null) {
                    if (listing.getDefinedDataContaining(a) != null) clearListing(a);
                    disassemble(a);
                }
                Function f = listing.getInstructionAt(a) != null ? createFunction(a, null) : null;
                if (f != null) created++; else failed++;
            }
        }
        println("HP2Fixup: created " + created + ", existed " + existed + ", failed " + failed);
        analyzeChanges(currentProgram);
        println("HP2Fixup: analysis of changes done, functions now " + currentProgram.getFunctionManager().getFunctionCount());
    }
}
