# N25-02 • 2 AM history recovery protocol

Night 20261225, December 26 Central. Continue the unchanged opening plan from d7dc564f1bbb4445a46093c5173c177d1152a3b8. Both prior CI checks passed.

Hypothesis is that the exact NBA_R4_history_through_20261105.csv input, or a clearly named November 6 NBA history reference, survives in the private December 15 modeldata snapshot. SHA-256 0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f, 250,294,272 bytes.

Use SQLite mode=ro and query_only. Search source metadata by exact basename, then NBA history/date filename patterns without outcomes or performance filtering. Search NBA md_model_runs joined to md_run_inputs by matching stage paths and the selected model-source hashes. Whitelist names, paths, hashes, bytes, chunk counts, registered time, sensitivity and source_files Library pointers. Never read environment_json, notes, scorer_json, source_row_json, probability, EV or accounts.

For selected model-history hashes, verify retained chunk count and total lengths only. Do not read payload bytes until an exact or unambiguous original history candidate is selected. Record parents and member paths without reading unrelated parent contents. Publish a deterministic function, safe aggregate and blocker/next task. No model evaluation or admission from metadata alone. Fingerprint the database before and after.
