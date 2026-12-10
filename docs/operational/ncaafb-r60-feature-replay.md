# R60 — Week 14 feature reconstruction
Fresh extraction of NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip, SHA256 01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247; internal sha256sum checks passed.
Executed tools/refresh_features.py on archived Week 14 schedule, week 14, cutoff and source observed 2026-11-29T16:00:00Z, retrospective mode. Schedule SHA256 fce369d41d9a63edd18d8e8a537010128a9d2a2cb73cb43cb57496018e670d08.
386 historical/target feature rows computed; 10 target rows. Comparison to saved features.csv by game_id: all 10 IDs and 15 columns match; max slope_diff error 2.220446049250313e-14, PFPA zero, z 9.992007221626409e-15. No missing-position or other column differences. Raw SRS rating vector not separately compared.
Schedule includes 764 prior games, 10 target games, 14 local review IDs. All 69 archived Week 13 final rows match schedule by event ID, away/home team and points; 69/69 schedule Week 13 games complete. This checks archived consistency, not independent source authentication or receipt ingestion timing.
Fresh runtime unittest discovery: 51 tests ran, OK, no skips reported.
Scope: retrospective only, no championship calibration certification, no promotion, no changes to frozen runtime. Week 12 champion/challenger remains outstanding. Local source data not committed.
