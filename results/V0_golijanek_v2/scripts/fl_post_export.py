# Fluent in-process Python: re-export full-field CSVs (all interior faces) from the saved case/data files.
# List: 05_solve/post_list.json = ["S3_4", ...]
import json
import os
W = r"C:\cfdwork\ied_v2"
OUT = W + r"\05_solve"
RES = W + r"\06_results\csv"
LOG = open(W + r"\logs\fl_post_export.log", "a")
s = solver
for jid in json.load(open(OUT + r"\post_list.json")):
    try:
        s.file.read_case_data(file_name=(OUT + "\\%s.cas.h5" % jid).replace("\\", "/"))
        names = list(s.setup.boundary_conditions.interior.keys())
        fn = RES + "\\%s_field.csv" % jid
        if os.path.exists(fn):
            os.remove(fn)
        surf = []
        for k in names:                      # the big interior zone is "interior-<body>", not listed in the keys
            surf += [k, "interior-" + k] if not k.startswith("interior-") else [k]
        s.execute_tui('/file/export/ascii "%s" %s () yes '
                      'pressure axial-velocity radial-velocity velocity-magnitude q yes' % (fn.replace("\\", "/"), " ".join(surf)))
        LOG.write("%s exported (interiors %s, %d bytes)\n" % (jid, names, os.path.getsize(fn)))
    except Exception as ex:
        LOG.write("%s FAILED %s\n" % (jid, ex))
    LOG.flush()
LOG.write("post export done\n")
LOG.close()
open(W + r"\logs\fl_post_export.done", "w").write("done\n")
