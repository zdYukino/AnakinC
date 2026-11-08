# Independent torso and mode integration review

Result: passed the source review and representative offline gate. No unresolved code finding remains at this revision.

The review found a source-continuation admission gap: the destination model could label a target as SOURCE_CONTINUATION, including with no prior producer. The implementation now selects the model constraint by phase: source continuation requires the exact explicitly bound previous producer, and all other phases require the requested destination. The focused regression rejects an arbitrary known model, destination impersonation and an absent producer, then accepts the actual producer. This fix was independently retested.

Independent checks passed: five ENV tests (Foundation runtime, torso contract, mapper, runtime controller and PD), four MC tests (SDK adapter, startup mux, waiting gate and Direct handover), SDK generated-profile consistency and Git whitespace checks in SDK/ENV/MC. The ENV implementation's complete offline build passed 26/26 after this fix; the normal MC source-only build passed 8/8. These latter full-build results were inspected rather than redundantly rebuilt by the reviewer.

The previous legacy, Loco and CR7 numeric gain literals match HEAD exactly. The SDK Foundation contract matches the MC sidecar byte-for-byte. Review followed direct torso reception through immutable pairing, assembly age/skew and consumer-held age, finite preparation failure before MC discovery, active/producing checks and the final SDK writer. Foundation's full29 output, no ASAP upper override, model-selected gains, user-requested independent velocity limits and CR7 neutral rearming are present. The simulator XML changes only the secondary site attachment/position.

UI review confirmed the existing capability-driven action path and distinct requested/current status. The user-owned App/format/untracked formatter test remain byte-identical to the session snapshots; the locale's only semantic additions are FoundationLoco and Requested state. The UI DOM tests do not prove browser rendering, WebGL or robot behavior.

Remaining delivery work belongs to task07: prove normal root launch and the torso-to-666-input/29-action-to-native-SDK-to-simulator-receipt chain, finalize SDK commits/consumer locks/parent gitlinks coherently, and hand off with human acceptance marked pending_user. No hardware or walking-quality acceptance is claimed by this review. See the companion JSON for exact commands, invariants and reviewed source digests.
