# MC managed source dependencies

## 1. Scope / Trigger

MC owns the native inference/FK dependency graph and its installed shared-library closure.
Changes to versions, compiler selection, flags, caches, launch paths or packaging require this contract.
ROS 2, compiler/platform runtime and build tools are prerequisites. The selected third-party graph is
locked in `anakin_mc/cmake/dependencies.lock.json`; binaries from wheels/NuGet/system Eigen/Boost are not inputs.

## 2. Signatures

```sh
./boostup.sh [--source-cache DIR] [--offline]
./build.sh [all|sdk|env|mc] --jobs 2 --test
cd anakin_mc
python3 scripts/setup_deps.py [--offline] [--check] [--source-cache DIR] [--jobs N] [--ort-jobs N]
ANAKIN_DEPS_OFFLINE=1 ./build.sh --jobs 2 --test
python3 scripts/verify_runtime_deps.py --prefix install/anakin_mc
ANAKIN_LAUNCH_CHECK_ONLY=1 ./em_run.sh
```

`ANAKIN_CMAKE` selects CMake >=3.26. `ANAKIN_SOURCE_CACHE` supplies exact lock-named source archives;
`ANAKIN_DEPS_BUILD_JOBS` and `ANAKIN_ORT_BUILD_JOBS` default to two independently of MC build jobs.
Root bootstrap's `--offline` applies to MC downloads; Git/submodule/Unitree initialization is separate.

## 3. Contracts

- `.deps/cache/source`, sources, build trees and immutable installs stay inside MC. A process lock serializes preparation.
- Archive SHA256, extracted/patched tree integrity, compiler/tool identity, flags and dependency identities determine reuse.
- Native protoc/FlatBuffers tools are source-built. Pinocchio uses the exact JRL revision and shared PIC Boost.
- ORT's managed source guard requires local verified dependency source directories, including after a CMake cache reset.
- Publish managed state only after successful build/install/hash checks. Cache migration of an already source-built
  local product is an audited development action, not a production binary fallback.
- Install the selected source lock/provenance/licenses and closure into MC; executables use `$ORIGIN/deps`,
  dependencies `$ORIGIN`. The launcher verifies installed records/hashes and selects that installed closure first.
- Startup performs no downloads/builds or training imports. `ONNXRUNTIME_ROOT` and old `--ort-archive` are rejected.
- Root bootstrap preserves its dirty-submodule refusal; do not run it to reset authorized in-progress work.

## 4. Validation & Error Matrix

| Condition | Result |
| --- | --- |
| Missing archive in offline mode | Fail with the missing path; no fallback |
| Changed archive/source/install hash | Reject reuse; do not bless changed bytes |
| CMake below 3.26 | Fail with the required version/override |
| ORT dependency escapes managed source directories | Fail configure, including cache reconfigure |
| Installed lock/provenance/library mismatch | Fail launch preflight |
| Non-platform library resolves outside installed closure | Fail closure verification |
| Dirty child during root bootstrap | Stop before submodule update |

## 5. Good / Base / Bad Cases

- Base: cold preparation downloads checksummed source, builds and installs it inside MC.
- Good: an offline warm build reuses validated source products and the installed runtime works after relocation.
- Bad: accepting a regenerated upstream archive by deleting its checksum. Independently verify its fixed commit/content,
  review and pin a new digest explicitly; retain the reason in the lock.
- Bad: normalizing an equivalent compiler alias in CMake without preserving cache types. CMake may clear the cache;
  source-only requirements must survive that reset.

## 6. Tests Required

Run `source_dependency_cache_contracts` for tampering/guard/runtime checks and the normal offline MC build.
Inspect actual `ldd`/RUNPATH, installed checker and relocation results; a fake-library fixture alone is insufficient.
Root `tests/unitree_setup.py` verifies source-cache/offline forwarding, NuGet rejection, dirty protection and SDK reuse.
Root `tests/orchestration.py` verifies build order, preflight, arguments and owned-process cleanup.

## 7. Wrong vs Correct

Wrong: discover an arbitrary system ORT/Boost after a cache miss, or prepend an old NuGet directory at runtime.

Correct: consume the pinned source graph, validate the selected immutable install, package the closure and verify the
installed runtime paths. A successful compile does not establish which shared objects an installed process loads.
