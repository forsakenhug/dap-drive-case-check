# DAP Drive Case Check

Find stack frames that an exact string comparison misses on Windows solely because the drive letter changed case. Give it the editor path and one exported Debug Adapter Protocol `stackTrace` response. The checker uses only the JSON; it does not read any paths in that response, run an adapter, or include source paths in the output.

```powershell
python check_trace.py 'C:\demo\app.js' example.json
python -m unittest -v
```

Frame 1 is reported as `drive-case-only` at line 3; frame 2 has no path. Exit 1 indicates at least one drive-case-only match; 0 means no such matches; 2 means the input could not be checked. Other path differences stay distinct. No blanket lowercasing, URI decoding, separator mapping, or filesystem identity checks.

This synthetic fixture isolates the comparison described in [RSCode #1807](https://github.com/rokartur/rscode/issues/1807). It does not test RSCode's graphical debugger. To diagnose a real session, save one response locally and use your editor's displayed path on the command line; don't post private traces.

Requires Python 3.9+ and no packages.
