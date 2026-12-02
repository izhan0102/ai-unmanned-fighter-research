# Environment decision before preprocessing calls

Date: 2 December 2026. No replay result existed when this decision was recorded.

The downloaded artifact's requirements pin NumPy 2.2.6 and pandas 2.3.3. The default Python 3.14 environment has NumPy 2.4.4 and pandas 3.0.2, so I did not use it for the preprocessing calls. An existing Python 3.13 installation can run the pinned data dependencies. I install those in ignored `.local_runtime/annotation_replay_deps` and bind that path explicitly in the replay process; no global package environment is changed.

Only the reviewed CSV/dataframe/label functions need these dependencies. I do not install or run the artifact's model-training stack or its parquet command-line output. The exact data dependencies and Python runtime are recorded before calls. This is a pinned-data-dependency local replay, not an exact recreation of every aspect of the paper's original machine, Python runtime, pipeline or results.
