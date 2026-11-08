# Source dependency design

Extend MC's build entry with an automatic dependency preparation layer. Prefer managed source/cache/build/install
directories under .deps and ordinary CMake imported/exported targets. Pin the complete used source graph, including
implicit CMake modules and code generators. Keep public dependency configuration separate from build results.

Initial ORT API target is 1.20.1, CPU native library with Python/training/unused EPs disabled. The researched
toolchain meets its minimum requirements; explicitly select a CMake >=3.26 instead of /usr/bin/cmake3.22.
Build host protoc from protobuf source. ORT concurrency is independently configurable and initially conservative.
Pinocchio uses a minimal C++/URDF build with Python/collision/examples/docs disabled. Version selection and the full
compatible transitive graph are completed here and locked before declaring the source build reproducible.

Cache identity includes source revision/checksum, architecture, toolchain and build flags. Use validation, process
locking and atomic installation. Reject corrupt output and uncontrolled system find_package fallbacks. Header-only
dependencies are pinned source integrations. Existing binary caches can remain unused; no automatic binary fallback.

Install necessary runtime libraries with discoverable loader paths and source/license records. Runtime policy loading
never downloads dependencies. Allow documented local source-cache overrides under the same provenance rules.
See parent research/source-build.md for verified upstream links and current machine facts.
