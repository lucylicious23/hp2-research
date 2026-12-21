// HP2: name functions from EA debug strings, build indexes, decompile everything in parallel.
// Output goes to <folder of NFSHP2.exe>\_RE\ unless a folder is given as the first script argument.
//@category HP2
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.app.decompiler.parallel.*;
import ghidra.app.util.NamespaceUtils;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
import ghidra.util.task.TaskMonitor;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;

public class HP2Export extends GhidraScript {

    private static PrintWriter pw(File f) throws IOException {
        return new PrintWriter(new BufferedWriter(new OutputStreamWriter(new FileOutputStream(f), StandardCharsets.UTF_8)));
    }

    private static String esc(String s) {
        return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\r", "\\r").replace("\n", "\\n");
    }

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        File outDir;
        if (args.length > 0) {
            outDir = new File(args[0]);
        } else {
            String exe = currentProgram.getExecutablePath();
            if (exe.matches("^/[A-Za-z]:.*")) exe = exe.substring(1);
            outDir = new File(new File(exe).getParentFile(), "_RE");
        }
        outDir.mkdirs();
        println("HP2Export output: " + outDir.getAbsolutePath());

        Program p = currentProgram;
        Listing listing = p.getListing();
        FunctionManager fm = p.getFunctionManager();
        ReferenceManager rm = p.getReferenceManager();

        // ---- 1. strings -> referencing functions
        Map<Function, List<String>> fnStrings = new HashMap<>();
        try (PrintWriter sx = pw(new File(outDir, "strings_xref.tsv"))) {
            sx.println("address\tstring\tfunctions");
            DataIterator it = listing.getDefinedData(true);
            while (it.hasNext() && !monitor.isCancelled()) {
                Data d = it.next();
                Object v = d.getValue();
                if (!(v instanceof String)) continue;
                String s = (String) v;
                Set<String> users = new LinkedHashSet<>();
                for (Reference r : rm.getReferencesTo(d.getAddress())) {
                    Function f = fm.getFunctionContaining(r.getFromAddress());
                    if (f != null) {
                        fnStrings.computeIfAbsent(f, k -> new ArrayList<>()).add(s);
                        users.add(f.getEntryPoint().toString());
                    }
                }
                sx.println(d.getAddress() + "\t" + esc(s) + "\t" + String.join(",", users));
            }
        }

        // ---- 2. rename FUN_xxx functions that reference exactly one "Class::Method" string
        Pattern classMethod = Pattern.compile("^([A-Z][A-Za-z0-9_]*)::(~?[A-Z][A-Za-z0-9_]*)$");
        int renamed = 0;
        try (PrintWriter rx = pw(new File(outDir, "auto_renamed.tsv"))) {
            rx.println("entry\tnew_name\tsource_string");
            for (Map.Entry<Function, List<String>> e : fnStrings.entrySet()) {
                Function f = e.getKey();
                if (f.getSymbol().getSource() != SourceType.DEFAULT) continue;
                Set<String> cands = new LinkedHashSet<>();
                for (String s : e.getValue()) {
                    Matcher m = classMethod.matcher(s.trim());
                    if (m.matches()) cands.add(s.trim());
                }
                if (cands.size() != 1) continue;
                String full = cands.iterator().next();
                String[] parts = full.split("::");
                try {
                    Namespace ns = NamespaceUtils.createNamespaceHierarchy(parts[0], null, p, SourceType.ANALYSIS);
                    f.setParentNamespace(ns);
                    f.setName(parts[1], SourceType.ANALYSIS);
                    renamed++;
                    rx.println(f.getEntryPoint() + "\t" + full + "\t" + full);
                } catch (Exception ex) {
                    println("rename failed at " + f.getEntryPoint() + ": " + ex.getMessage());
                }
            }
        }
        println("HP2Export: auto-renamed " + renamed + " functions");

        // ---- 3. function index
        List<Function> funcs = new ArrayList<>();
        try (PrintWriter fx = pw(new File(outDir, "functions.tsv"))) {
            fx.println("entry\tname\tsize\tcallers\tcallees\tstrings");
            FunctionIterator fit = fm.getFunctions(true);
            while (fit.hasNext() && !monitor.isCancelled()) {
                Function f = fit.next();
                if (f.isExternal()) continue;
                if (!f.isThunk()) funcs.add(f);
                List<String> ss = fnStrings.getOrDefault(f, Collections.emptyList());
                StringBuilder sb = new StringBuilder();
                for (int i = 0; i < Math.min(12, ss.size()); i++) {
                    if (i > 0) sb.append(" | ");
                    sb.append(esc(ss.get(i)));
                }
                fx.println(f.getEntryPoint() + "\t" + f.getName(true) + "\t" + f.getBody().getNumAddresses() + "\t"
                        + f.getCallingFunctions(monitor).size() + "\t" + f.getCalledFunctions(monitor).size() + "\t" + sb);
            }
        }
        println("HP2Export: " + funcs.size() + " functions to decompile");

        // ---- 4. parallel decompile
        DecompileConfigurer cfg = d -> {
            DecompileOptions o = new DecompileOptions();
            o.grabFromProgram(p);
            d.setOptions(o);
            d.toggleCCode(true);
            d.toggleSyntaxTree(false);
            d.setSimplificationStyle("decompile");
        };
        DecompilerCallback<String[]> cb = new DecompilerCallback<>(p, cfg) {
            @Override
            public String[] process(DecompileResults r, TaskMonitor m) {
                Function f = r.getFunction();
                String code = (r.getDecompiledFunction() != null)
                        ? r.getDecompiledFunction().getC()
                        : "/* decompile failed: " + r.getErrorMessage() + " */\n";
                return new String[] {
                        String.format("%08x", f.getEntryPoint().getOffset()),
                        "// ==== " + f.getName(true) + " @ " + f.getEntryPoint() + " ====\n" + code };
            }
        };
        cb.setTimeout(180);
        List<String[]> res = ParallelDecompiler.decompileFunctions(cb, funcs, monitor);
        cb.dispose();
        res.removeIf(Objects::isNull);
        res.sort(Comparator.comparing(a -> a[0]));
        try (PrintWriter c = pw(new File(outDir, "NFSHP2_decompiled.c"))) {
            c.println("// Need for Speed: Hot Pursuit 2 (PC, NFSHP2.exe build 2002-11-21) - Ghidra 11.2 decompilation");
            c.println("// Function names in a Class:: namespace were derived from EA debug strings (heuristic).");
            for (String[] a : res) c.println(a[1]);
        }
        println("HP2Export: wrote " + res.size() + " decompiled functions");
    }
}
