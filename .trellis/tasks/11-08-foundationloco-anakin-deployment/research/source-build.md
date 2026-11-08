# MC source-build plan and verified constraints

Requirement Q4 includes ORT, Pinocchio, and MC's directly used and transitive third-party libraries.
ROS 2 Humble and the native compiler/build toolchain remain prerequisites; this does not rebuild ROS.
Native inference stays C++/CPU. Export-time training Python packages are not MC runtime libraries.

## ORT baseline

Keep initial ORT API target 1.20.1; migrate from the current NuGet-derived binaries to native CPU source builds.
Pinned upstream source requires CMake >=3.26 and GCC >=9:
https://raw.githubusercontent.com/microsoft/onnxruntime/v1.20.1/cmake/CMakeLists.txt

The checked machine has GCC11.4, Python3.10.12 and PATH CMake3.31.10.
`/usr/bin/cmake` is only 3.22.1: select and record the suitable tool executable explicitly.
Make is available. Ninja and protoc were absent; native host protoc can be built from protobuf source.
Default ORT concurrency should be conservative (e.g. 2), independently configurable from MC compilation.

The upstream source dependency list pins URLs and SHA1:
https://raw.githubusercontent.com/microsoft/onnxruntime/v1.20.1/cmake/deps.txt
It includes ONNX1.16.1, protobuf21.12, abseil20240722.0, flatbuffers23.5.26,
and Eigen commit e7248b26a1ed53fa030c5c459f7ea095dfd276ac.
Record verified SHA256 source identities in MC's own lock. Ensure all actually used code generators,
including protoc, come from source. Do not silently use prebuilt NuGet, pip wheels, system libraries,
unpinned downloads, or a cross-compile binary-protoc convenience path.

## Pinocchio

Minimal native C++/URDF build only: disable Python bindings, collision/SDF support, examples,
documentation, and unneeded optional backends. Upstream v3.8.0 is a researched initial candidate,
not a claim of a completed build:
https://raw.githubusercontent.com/stack-of-tasks/pinocchio/v3.8.0/CMakeLists.txt

Lock the selected Pinocchio revision and its used Eigen, Boost, URDF parser, XML/console libraries,
and JRL CMake modules (including otherwise implicit fetched modules). Header-only libraries are fetched
from pinned sources and integrated locally; they do not need artificial compilation steps.
Exact compatible dependency versions and the full minimal graph are engineering deliverables of child 02;
no product decision remains open, and the final lock/build cannot contain floating revisions.

## Build and runtime ownership

`anakin_mc/build.sh` automatically prepares dependencies before configuring MC. Keep sources, archives,
build directories, local prefixes and logs inside MC's ignored dependency/build directories.
Lock by source identity + platform + toolchain + build options; verify reusable outputs, use atomic staging,
and prevent concurrent cache corruption. First build may fetch sources; a complete warm cache supports rebuilding.
A cold offline build fails clearly. Explicit overrides must satisfy the same source provenance policy.
Existing binary caches may remain on disk but cannot satisfy the new source-build selection.

CMake must resolve MC libraries from the managed prefix, not a coincidental system install.
Install/copy necessary runtime libraries and assets with resolvable loader paths; runtime must not depend
on the training checkout or a manually prepared shell. Check native linkage and record source/build provenance.
No source downloads occur during policy startup/inference.

No dependency download or compilation was performed while creating this plan.
