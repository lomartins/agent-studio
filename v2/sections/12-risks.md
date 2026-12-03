## 12. Risks

| Risk | Likelihood | Impact | Mitigation | Early signal |
|---|---|---|---|---|
| JetBrains closes the gap (agent-driven iOS verification in Air/Junie with the KMP plugin) | High | High | Speed to beta; agent neutrality; depth on KMP review and grounding; consider the MCP server route (8.3) | KMP plugin and Air release notes |
| iOS frame capture breaks on Xcode updates (Device Hub, idb compatibility) | High | High | Three paths with automatic fallback (7.3); degraded screenshot mode always works | Spike S0(a); each Xcode beta |
| Provider terms change (Anthropic changed twice in 2026; OpenAI client IDs gated) | Medium | High | BYOK default; never handle subscription credentials; written confirmations | Terms pages diff monthly (`verify/terms.md` URLs) |
| Market too small to fund development (KMP developer count unpublished) | Medium | High | Free tier and pilot before billing; Team tier; MCP distribution; stop rule (8.4) | Pilot activation and willingness to pay |
| Machine load: Gradle about 6 GB plus AVD 3-4 GB plus iOS simulator and Xcode build | Medium | Medium | Memory budget view; one platform at a time; named OOM failures | `mac-validate.sh` on a 16 GB Mac |
| Screenshot-verified is not correct (UI renders, logic wrong) | Medium | High | Tests in the Run plan; review by source set; human rating in the benchmark | Benchmark false positives |
| Agent runs shell commands; v1 approvals fail open | Medium | High | ADR 0017 fail closed, release-blocking test, scoped allowlists, cwd jail | Mutation test E6 |
| Scope creep into an IDE | Medium | Medium | ADR 0012: read-only viewer and Open in Android Studio/Xcode | Feature requests for editing |
| Name or mascot conflicts with a trademark | Low | Medium | Trademark search before launch (open validation) | Search result |
| Competitor screenshots in this report | Low | Low | Reduced size, attribution and source link per image, commentary use | Takedown request |
