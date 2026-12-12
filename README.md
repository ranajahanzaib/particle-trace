# Particle Trace

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Dataset: CERN ColliderML Release 1](https://img.shields.io/badge/Dataset-CERN%20ColliderML%20Release%201-orange.svg)](https://huggingface.co/datasets/CERN/ColliderML-Release-1)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.9-blue?logo=typescript)](https://www.typescriptlang.org/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-19-blue?logo=react)](https://react.dev/)
[![Three.js](https://img.shields.io/badge/Three.js-r174-black?logo=three.js)](https://threejs.org/)

**Particle Trace** is an interactive full-stack scientific application for investigating individual simulated particles across different detector representations in high-energy physics collision events.

Built for physicists, students, scientific software engineers, and machine learning researchers exploring open data from CERN, Particle Trace connects truth-level particles, tracker measurements, calorimeter energy deposits, reconstructed tracks, and decay ancestry into a synchronized, interactive workspace.

**Live Preview / Demo:** [particle-trace.r4na.workers.dev](https://particle-trace.r4na.workers.dev)

---

## The Core Investigation Workflow

```text
Select Particle -> Trace Detector Hits -> Inspect Reconstructed Track -> Explore Showers -> Follow Ancestry
```

Whenever you select a particle, the entire interface synchronizes:

- **3D Detector Scene:** Highlights the particle's measured tracker hits in vibrant emerald green, shows calorimeter cell deposits scaled by energy contribution, illuminates the production vertex, and renders a trajectory guide.
- **Particle Browser:** Displays searchable, filterable particle lists with standard PDG classification, electric charges, and kinematics.
- **Particle Inspector:** Shows total momentum, transverse momentum $p_T$, pseudorapidity $\eta$, azimuthal angle $\phi$, rest mass, and 3D production coordinates.
- **Tracker Explorer:** Compares measured positions $(x, y, z)$ against true pre-digitization coordinates $(x_{\mathrm{true}}, y_{\mathrm{true}}, z_{\mathrm{true}})$ and computes 3D residuals $\Delta r$.
- **Calorimeter Explorer:** Resolves multi-particle cell contributions, displaying particle-specific deposited energy, shower timing, and energy-weighted mean times.
- **Reconstructed Tracks:** Surfaces tracks associated via `majority_particle_id` with derived track momentum, $p_T$, and impact parameters.
- **Decay Ancestry Tree:** Explores parent-child decays, grandparents, and decay products with full bidirectional navigation.
- **Scientific Charts:** Dynamic Apache ECharts visualizations of momentum vectors, transverse/longitudinal coordinate projections, and timing profiles.

---

## Application Screenshots

### Scientific Investigation Workspace

![Particle Trace Workspace](docs/screenshots/workspace.png)

### Interactive 3D Open Data Detector Visualization

![Detector View](docs/screenshots/detector-view.png)

### Particle Inspector & Detector Interactions

![Particle Inspector](docs/screenshots/particle-inspector.png)

### Particle Decay Lineage Tree

![Particle Ancestry](docs/screenshots/ancestry.png)

---

## Scientific Data Model & Correctness Principles

Particle Trace adheres strictly to scientific correctness and CERN ColliderML conventions:

1. **64-Bit Integer Precision:**
   Particle IDs, parent references, and majority particle IDs are documented unsigned 64-bit integers. To eliminate JavaScript IEEE-754 precision loss, all identifiers are normalized and serialized as **decimal strings** in JSON bundles and compared as strings.
2. **Measured vs. True Positions:**
   Measured positions $(x, y, z)$ are strictly used for physical detector measurement displays. True positions $(x_{\mathrm{true}}, y_{\mathrm{true}}, z_{\mathrm{true}})$ are preserved in a dedicated comparison layer:

   $$\Delta r = \sqrt{(x - x_{\mathrm{true}})^2 + (y - y_{\mathrm{true}})^2 + (z - z_{\mathrm{true}})^2}$$

3. **Calorimeter Multi-Particle Contributions:**
   A calorimeter cell contains nested parallel arrays of contributions from multiple particles. Particle Trace never assigns the whole cell's `total_energy` to one particle; it extracts only the particle's aligned contribution energy and computes energy-weighted times:

   $$\bar{t} = \frac{\sum_k E_k \cdot t_k}{\sum_k E_k}$$
4. **Majority Truth Association:**
   Reconstructed tracks link to particles via `majority_particle_id`. This is presented as an association rather than a strict 1-to-1 physical identity.
5. **Selective Remote Ingestion:**
   The full ~28 TB dataset is never downloaded locally. Developers ingest configurable, small event samples (e.g. 10–20 events) or run against the bundled offline demo fixtures.

---

## Technology Stack

- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS, Lucide Icons
- **3D Scientific Visualization:** Three.js, React Three Fiber (`@react-three/fiber`), Drei (`@react-three/drei`)
- **Scientific Charting:** Apache ECharts, `echarts-for-react`
- **Data Pipeline:** Python 3.10+, Pydantic v2, NetworkX, Polars/PyArrow, Boto3, Pytest
- **API & Cloud Hosting:** Cloudflare Workers with static assets; optional R2 support for larger datasets

---

## Getting Started

### Prerequisites

- Node.js >= 20.0.0
- pnpm >= 10.0.0
- Python >= 3.10

### Installation

```bash
# Clone the repository
git clone https://github.com/ranajahanzaib/particle-trace.git
cd particle-trace

# Install frontend dependencies
pnpm install

# Setup Python virtual environment & pipeline dependencies
python3 -m venv .venv
.venv/bin/pip install -e pipeline/
```

### Running Locally (Demo Mode)

Particle Trace includes pre-packaged, verified event fixtures in `apps/web/public/data/` so it runs immediately out of the box without any network or storage prerequisites:

```bash
# Start the local development server
pnpm dev

# Or build and preview production build
pnpm build
pnpm --filter web preview
```

Open `http://localhost:3000` (or `http://localhost:4173`) in your browser.

---

## Data Pipeline CLI Commands

The Python processing pipeline (`pipeline/src/particle_trace`) provides reproducible commands for generating fixtures, ingesting events, validating bundles, and publishing to Cloudflare R2:

Install the optional ColliderML data loader before real ingestion:

```bash
.venv/bin/pip install -e 'pipeline[full]'
```

The `ingest` command downloads only the shards needed to cover the requested event limit, for each object table, using the official ColliderML downloader. It stores raw files under `PARTICLE_TRACE_CACHE_DIR` (default: `.cache/colliderml`) and fails clearly if real data cannot be retrieved. Synthetic events are generated only by the separate `generate-fixtures` command; they are never substituted into an ingestion run.

```bash
# Generate deterministic demo fixtures
.venv/bin/python3 -m particle_trace.cli generate-fixtures --channel ttbar --pileup pu0 --events 3

# Ingest and normalize a bounded real sample
PARTICLE_TRACE_CACHE_DIR="$HOME/.cache/particle-trace/colliderml" \
  PYTHONPATH=pipeline/src .venv/bin/python3 -m particle_trace.cli ingest \
  --channel ttbar --pileup pu0 --events 10 --output-dir ./data/processed --compress

# Validate compressed or uncompressed event bundles
PYTHONPATH=pipeline/src .venv/bin/python3 -m particle_trace.cli validate --target-dir ./data/processed

# Publish processed bundles to Cloudflare R2
.venv/bin/python3 -m particle_trace.cli publish --target-dir ./data/processed --bucket particle-trace-data
```

---

## Testing Suite

### Real Sample Validation

A one-event `ttbar_pu0` ingestion was run against ColliderML Release 1. It produced an application-readable compressed bundle (1,846 particles, 1,636 tracker hits, 9,472 calorimeter cells, and 18 tracks); bundle validation reported zero errors. The sample contained 80 orphan-parent warnings, so ancestry is limited to parent records present in the selected particle collection. Those references are retained and reported, not filled with inferred particles. For this sample, `track.hit_ids` passed both row-bound and majority-particle checks; this validation is event-data evidence and does not establish semantics for every configuration.

### Python Pipeline Tests (100% Passing)

```bash
PYTHONPATH=pipeline/src .venv/bin/pytest pipeline/tests
```

Verifies momentum calculations, pseudorapidity edge cases, track derived parameters, NetworkX ancestry DAGs and cycle detection, calorimeter parallel-list alignment, and bundle serialization.

### Frontend Unit & Component Tests

```bash
pnpm --filter web test
```

Verifies formatters, PDG resolution, tracker tables, calorimeter contribution summaries, particle search and filtering, and user selection synchronization.

---

## Cloudflare Workers Deployment

The demo deploys as a Worker with static assets and does not require R2. Connect the GitHub repository in Cloudflare Workers Builds, set root directory to `/`, build command to `pnpm build`, and deploy command to `pnpm run deploy`. The Worker name must match `particle-trace` in `wrangler.jsonc`. See [the deployment guide](docs/DEPLOYMENT.md) for details.

---

## Dataset Attribution and Citation

Particle Trace uses simulation data from the **CERN ColliderML Release 1** dataset:

- **Repository:** [https://huggingface.co/datasets/CERN/ColliderML-Release-1](https://huggingface.co/datasets/CERN/ColliderML-Release-1)
- **Documentation:** [https://opendatadetector.github.io/ColliderML/](https://opendatadetector.github.io/ColliderML/)
- **License:** Creative Commons Attribution 4.0 International ([CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/))

### Citation

```bibtex
@dataset{colliderml_release1_2024,
  author    = {CERN ColliderML Collaboration},
  title     = {ColliderML Release 1: Simulated High-Energy Physics Collision Events},
  year      = {2024},
  publisher = {Hugging Face},
  url       = {https://huggingface.co/datasets/CERN/ColliderML-Release-1}
}
```

---

## License & Custom Work

[![Hire me](https://img.shields.io/badge/Open%20to%20work-work%40withrana.com-brightgreen)](mailto:work@withrana.com) [![LinkedIn](https://img.shields.io/badge/LinkedIn-workwithrana-0A66C2?style=flat&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/workwithrana)
[![Upwork](https://img.shields.io/badge/Upwork-Hire%20Me-14A800?style=flat&logo=upwork&logoColor=white)](https://www.upwork.com/freelancers/~01bbcf6edb91a8df5f)
[![Contra](https://img.shields.io/badge/Contra-Hire%20Me-000000?style=flat)](https://contra.com/ranajahanzaib/)

**License:** MIT, see [LICENSE](LICENSE). Free for personal and commercial use.

**Author:** Rana Jahanzaib

**Need this built for your stack?** Email me what you're working on: work@withrana.com
