// HP2: apply names/comments from a TSV: address \t func|data \t name (Class::Method allowed) \t comment
//@category HP2
import ghidra.app.script.GhidraScript;
import ghidra.app.util.NamespaceUtils;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;

import java.io.*;
import java.nio.charset.StandardCharsets;

public class HP2Names extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        File tsv = args.length > 0 ? new File(args[0]) : askFile("Names TSV (names_merged.tsv)", "Apply");
        SymbolTable st = currentProgram.getSymbolTable();
        Listing listing = currentProgram.getListing();
        int ok = 0, fail = 0;
        try (BufferedReader r = new BufferedReader(new InputStreamReader(new FileInputStream(tsv), StandardCharsets.UTF_8))) {
            String line;
            while ((line = r.readLine()) != null) {
                String[] p = line.split("\t", -1);
                if (p.length < 3) continue;
                Address a = toAddr(Long.parseLong(p[0], 16));
                String kind = p[1], full = p[2], comment = p.length > 3 ? p[3] : "";
                try {
                    Namespace ns = currentProgram.getGlobalNamespace();
                    String name = full;
                    int i = full.lastIndexOf("::");
                    if (i > 0) {
                        ns = NamespaceUtils.createNamespaceHierarchy(full.substring(0, i), null, currentProgram, SourceType.USER_DEFINED);
                        name = full.substring(i + 2);
                    }
                    if (kind.equals("func")) {
                        Function f = getFunctionAt(a);
                        if (f == null) {
                            if (listing.getInstructionAt(a) == null) disassemble(a);
                            f = createFunction(a, null);
                        }
                        if (f == null) { fail++; continue; }
                        f.setParentNamespace(ns);
                        f.setName(name, SourceType.USER_DEFINED);
                        if (!comment.isEmpty()) f.setComment(comment);
                    } else {
                        Symbol s = st.createLabel(a, name, ns, SourceType.USER_DEFINED);
                        s.setPrimary();
                        if (!comment.isEmpty()) listing.setComment(a, CodeUnit.PLATE_COMMENT, comment);
                    }
                    ok++;
                } catch (Exception ex) {
                    fail++;
                    println("HP2Names: failed " + p[0] + " " + full + ": " + ex.getMessage());
                }
            }
        }
        println("HP2Names: applied " + ok + ", failed " + fail);
    }
}
