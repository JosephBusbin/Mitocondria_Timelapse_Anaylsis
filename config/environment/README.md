# Environment records

Exact software versions behind the reported runs (mito_run1 to mito_run3), copied from the install records
that `scripts/setup_hpc_env.bash` and `scripts/setup_gpu_env.bash` write. Host names and paths are removed.

| File | Contents |
|---|---|
| `tool_versions.txt` | Python, Java, Bio-Formats tools, the SlideBook reader (URL + SHA-256), ilastik, the MitoLandscape commit, Cellpose, PyTorch |
| `mito4d_env_freeze.txt` | `pip freeze` of the CPU environment used by every stage |
| `mito4d_gpu_env_freeze.txt` | `pip freeze` of the optional GPU environment (Cellpose on GPU; not used for reported results) |

`scripts/setup_hpc_env.bash` pins the same Bio-Formats (8.5.0), ilastik (1.4.2) and MitoLandscape commit, but
asks only for minimum versions of the Python packages, so a new install can get newer ones. For the exact
packages, run the setup script and then `pip install -r config/environment/mito4d_env_freeze.txt` inside the
environment it creates (Python 3.12).
