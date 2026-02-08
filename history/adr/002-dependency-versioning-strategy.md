# ADR 002: Dependency Versioning Strategy

**Status**: Accepted
**Date**: 2026-02-06
**Deciders**: Backend Development Team
**Context**: Backend Dependency Resolution and Environment Stability (Feature 012)

## Context and Problem Statement

The backend `requirements.txt` currently uses a mix of exact version pinning (`package==x.y.z`) and flexible version constraints (`package>=x.y.z`, `package>=x,<y`). This inconsistency creates variability in dependency resolution across different installation times and developer machines, potentially leading to "works on my machine" problems.

**Current State Analysis**:
- 17 out of 21 packages (81%) use exact pinning
- 4 out of 21 packages (19%) use flexible constraints:
  - `pydantic>=2.12.3,<3.0.0`
  - `pydantic-settings>=2.1.0`
  - `openai>=2.9.0,<3.0.0`
  - `openai-agents>=0.6.0`

We need to decide on a consistent versioning strategy that balances reproducibility, security updates, and maintenance overhead.

## Decision Drivers

* **Reproducibility**: Installations must be identical across all environments
* **Debugging**: Issues should be reproducible on any developer machine
* **Security**: Critical security patches should be obtainable
* **Stability**: Avoid surprise breakages from automatic updates
* **Simplicity**: Easy for developers to understand and maintain
* **Compliance**: Meet requirement FR-001 (exact version numbers in requirements.txt)
* **Team Coordination**: Prevent version drift between team members

## Options Considered

### Option 1: Exact Pinning (`package==x.y.z`)

**Description**: Pin all dependencies to exact versions using `==` operator.

**Example**:
```txt
fastapi==0.109.0
pydantic==2.12.3
openai==2.9.0
```

**Pros**:
* ✅ **Maximum Reproducibility**: Identical installations every time
* ✅ **Deterministic Builds**: CI/CD produces same results as local
* ✅ **Easy Debugging**: Everyone has exact same versions
* ✅ **No Surprise Updates**: Versions only change when explicitly updated
* ✅ **Meets Requirements**: Satisfies FR-001 specification
* ✅ **Simple to Understand**: Clear what version will be installed
* ✅ **Faster pip Resolution**: No version solving required

**Cons**:
* ❌ **Manual Security Updates**: Must manually update for patches
* ❌ **Maintenance Overhead**: Requires explicit version bumps
* ❌ **No Automatic Fixes**: Won't get bug fixes automatically
* ❌ **Dependency Conflicts**: May need manual resolution for transitive dependencies

**Assessment**: Best choice for reproducibility and aligns with project requirements.

### Option 2: Compatible Release (`package~=x.y.z`)

**Description**: Allow automatic patch updates using `~=` operator (e.g., `~=2.1.0` allows `>=2.1.0, ==2.1.*`).

**Example**:
```txt
fastapi~=0.109.0  # Allows 0.109.1, 0.109.2, but not 0.110.0
pydantic~=2.12.3  # Allows 2.12.4, 2.12.5, but not 2.13.0
```

**Pros**:
* ✅ **Automatic Patch Updates**: Gets bug fixes and security patches
* ✅ **Semantic Versioning Compatibility**: Assumes projects follow semver
* ✅ **Less Manual Maintenance**: Fewer explicit version updates needed

**Cons**:
* ❌ **Less Deterministic**: Different installations may get different patch versions
* ❌ **Potential Breakages**: Even patch versions can introduce bugs
* ❌ **Violates Requirements**: FR-001 requires exact versions
* ❌ **Debugging Harder**: "Works on my machine" issues reappear
* ❌ **Not All Projects Follow Semver**: Assumptions may not hold

**Assessment**: Offers convenience but sacrifices reproducibility. Violates specification.

### Option 3: Minimum Version (`package>=x.y.z`)

**Description**: Specify only minimum version using `>=` operator.

**Example**:
```txt
fastapi>=0.109.0
pydantic>=2.12.3
```

**Pros**:
* ✅ **Always Gets Latest**: Automatic updates to newest versions
* ✅ **Newest Features**: Access to latest capabilities

**Cons**:
* ❌ **Highly Non-Deterministic**: Different installations get different versions
* ❌ **High Risk of Breakages**: Major version updates can break code
* ❌ **Violates Requirements**: FR-001 requires exact versions
* ❌ **Debugging Nightmare**: Impossible to reproduce issues consistently
* ❌ **CI/CD Instability**: Builds can fail randomly when new versions release

**Assessment**: Dangerous and violates specification. Not recommended.

### Option 4: Constrained Range (`package>=x,<y`)

**Description**: Specify minimum and maximum versions using range constraints.

**Example**:
```txt
fastapi>=0.109.0,<0.110.0
pydantic>=2.12.3,<3.0.0
openai>=2.9.0,<3.0.0
```

**Pros**:
* ✅ **Flexible Within Bounds**: Allows updates within range
* ✅ **Prevents Major Breakages**: Excludes known breaking versions

**Cons**:
* ❌ **Still Non-Deterministic**: Different installations get different versions
* ❌ **Violates Requirements**: FR-001 requires exact versions
* ❌ **Debugging Issues**: Version variability complicates troubleshooting
* ❌ **False Sense of Safety**: Minor versions can still break things

**Assessment**: Current state for some packages. Needs to be replaced with exact pinning.

### Option 5: Mixed Strategy

**Description**: Use exact pinning for critical packages, flexible constraints for less critical ones.

**Example**:
```txt
fastapi==0.109.0      # Critical - exact pin
pydantic==2.12.3      # Critical - exact pin
pytest~=8.0.0         # Dev tool - allow patches
```

**Pros**:
* ✅ **Balanced Approach**: Reproducibility where it matters, flexibility elsewhere

**Cons**:
* ❌ **Complexity**: Developers must understand which strategy applies where
* ❌ **Inconsistency**: No clear rule for categorization
* ❌ **Violates Requirements**: FR-001 requires exact versions for all
* ❌ **Maintenance Confusion**: Unclear when to use each strategy

**Assessment**: Added complexity without clear benefit for this project.

## Decision Outcome

**Chosen Option**: **Exact Pinning (`package==x.y.z`)** - Option 1

### Rationale

Exact version pinning is selected for all dependencies because:

1. **Meets Specification**: FR-001 explicitly requires "exact version numbers" in requirements.txt
2. **Maximizes Reproducibility**: Achieves 100% deterministic builds (SC-007)
3. **Simplifies Debugging**: All developers have identical environments
4. **Prevents Surprises**: No unexpected breakages from automatic updates
5. **Clear Mental Model**: Simple rule ("always use `==`") - no exceptions
6. **Small Dependency Count**: With only ~20 packages, manual updates are manageable
7. **Explicit Control**: Team decides when to update, not package maintainers

### Implementation Strategy

1. **Update All Flexible Constraints** (Phase 2, T010-T013):
   - `pydantic>=2.12.3,<3.0.0` → `pydantic==2.12.3`
   - `pydantic-settings>=2.1.0` → `pydantic-settings==2.1.0`
   - `openai>=2.9.0,<3.0.0` → `openai==2.9.0`
   - `openai-agents>=0.6.0` → `openai-agents==0.6.0`

2. **Enforce Going Forward**:
   - All new dependencies must use exact pinning
   - PR reviews check for `==` operator
   - Documentation specifies exact pinning requirement

3. **Version Update Process**:
   ```bash
   # When updating a package:
   1. Test new version in isolation
   2. Update requirements.txt with exact version
   3. Test full application
   4. Commit with clear changelog note
   ```

4. **Security Update Process**:
   - Monitor security advisories for dependencies
   - When critical CVE found, test patched version
   - Update requirements.txt and deploy
   - Document CVE number and fix in commit message

### Trade-offs Accepted

1. **Manual Security Updates**:
   - **Impact**: Security patches require manual intervention
   - **Mitigation**: Monitor GitHub Security Advisories and Dependabot alerts
   - **Mitigation**: Monthly dependency review cycle
   - **Acceptable**: ~20 packages manageable to monitor

2. **Bug Fix Delays**:
   - **Impact**: Won't get bug fixes automatically
   - **Mitigation**: Can quickly update when bug affects us
   - **Mitigation**: Most critical bugs have workarounds
   - **Acceptable**: Stability more important than newest features

3. **Maintenance Overhead**:
   - **Impact**: Requires explicit version bump PRs
   - **Mitigation**: Batch updates monthly unless critical
   - **Mitigation**: Clear documentation of update process
   - **Acceptable**: Small team, manageable overhead

## Consequences

### Positive

* ✅ **100% Reproducibility**: Fresh installs match existing environments exactly
* ✅ **Consistent Debugging**: Issues reproduce identically for all developers
* ✅ **Stable CI/CD**: Builds are deterministic and don't fail randomly
* ✅ **Clear Requirements**: Specification compliance (FR-001)
* ✅ **No Version Drift**: Team stays synchronized on dependencies
* ✅ **Explicit Change Control**: All updates are intentional and tested

### Negative

* ⚠️ **Manual Updates Required**: Security patches need explicit action
* ⚠️ **Update Overhead**: Regular dependency maintenance needed
* ⚠️ **Potential Staleness**: Packages may lag behind latest versions

### Neutral

* 🔵 **No Lock File**: Exact pinning provides similar guarantees to poetry.lock or Pipfile.lock
* 🔵 **Transitive Dependencies**: pip still resolves transitive deps, but top-level packages are pinned

## Validation

**Success Criteria**:
1. ✅ All dependencies in requirements.txt use `==` operator
2. ✅ Fresh installations produce identical package versions
3. ✅ `pip freeze` output matches requirements.txt for pinned packages
4. ✅ No version-related "works on my machine" issues reported
5. ✅ Documentation clearly specifies exact pinning requirement

**Monitoring**:
- Code review checklist includes version pinning check
- Monthly dependency audit to identify outdated packages
- Track security advisories for known CVEs

## Exception Handling

**When to Deviate** (rare):
- Never for production dependencies
- Only for development tools if team consensus
- Must document rationale in requirements.txt comment
- Requires approval in PR review

**Example Exception** (not currently needed):
```txt
# Production dependencies - ALWAYS exact pinning
fastapi==0.109.0
pydantic==2.12.3

# Dev dependencies - EXACT pinning preferred, but...
# Note: pytest allows ~= for patch updates in dev environment only
# Rationale: Test framework updates rarely break tests
pytest~=8.0.0  # Exception: allows 8.0.x patch updates
```

**Current Stance**: No exceptions. All 21 packages use exact pinning.

## Related Decisions

* **ADR-001**: Virtual Environment Tool Selection - venv selected, which doesn't provide lock files (exact pinning compensates)
* **Feature 012 Plan**: Backend Dependency Resolution and Environment Stability
* **FR-001**: System MUST provide exact version numbers in requirements.txt

## Future Considerations

**If Project Scales**:
- With 100+ dependencies, consider migrating to Poetry or Pipenv for lock file management
- Poetry provides deterministic builds while automating updates
- Migration path documented in "Future Enhancements" section of implementation plan

**If Security Burden Increases**:
- Consider automated dependency scanning tools (Dependabot, Snyk)
- Could automate PR creation for security updates
- Team still controls merge timing

## References

* [PEP 440 - Version Identification](https://peps.python.org/pep-0440/)
* [Semantic Versioning 2.0.0](https://semver.org/)
* [Python Packaging User Guide - Requirements Files](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
* [Feature 012 Specification](../../specs/012-backend-dependency-resolution/spec.md)

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-02-06 | Backend Team | Initial decision - exact pinning selected |

---

**Decision**: Use exact version pinning (`package==x.y.z`) for all dependencies in requirements.txt.
**Status**: ✅ Accepted and implemented in Feature 012.
