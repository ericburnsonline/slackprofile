# SlackProfile Roadmap

## Project Vision

SlackProfile aims to provide Slackware administrators with a lightweight,
transparent, and portable way to manage package selections throughout
the system lifecycle.

The project focuses on recovering, maintaining, comparing, and refining
custom installation profiles as systems and infrastructure requirements
evolve.

SlackProfile complements Slackware's native installation and package
management tools without introducing unnecessary dependencies or replacing
the administrator's control over package selection.

## Design Principles

- Preserve compatibility with native Slackware tagfiles.
- Never modify package selections without explicit user approval.
- Preserve existing profiles through automatic backups.
- Support offline operation.
- Minimize external dependencies.
- Prefer transparent and human-readable data formats.
- Support both interactive and command-line workflows.
- Avoid modifying installed systems.
- Maintain compatibility with older Slackware installations where practical.

## Phase 1: Core Functionality (v0.1.0)

Initial implementation of package inventory and profile management.

- [x] Capture installed package inventories.
- [x] Export inventories in JSON format.
- [x] Generate native Slackware tagfiles.
- [x] Incrementally merge package selections.
- [x] Detect potentially full installations.
- [x] Report package coverage by series.
- [x] Preview proposed package additions.
- [x] Support individual and collective approval.
- [x] Report packages outside the official catalog.
- [x] Warn about skipped default ADD packages.
- [x] Back up existing profiles.
- [x] Maintain merge history.
- [ ] Validate source distribution release.
- [ ] Implement automated regression tests.
- [ ] Validate generated tagfiles through actual installations.
- [ ] Provide example inventories and profiles.

## Phase 2: Inventory Comparison and Analysis

Improve the ability to analyze multiple existing systems before
creating or modifying installation profiles.

- [ ] Compare two or more inventories.
- [ ] Identify packages common to all systems.
- [ ] Identify packages unique to individual systems.
- [ ] Identify official packages missing from all systems.
- [ ] Compare package versions and build numbers.
- [ ] Display comparative package coverage by series.
- [ ] Identify and optionally exclude full installations from analysis.
- [ ] Accept multiple inventories in a single operation.
- [ ] Generate human-readable comparison reports.
- [ ] Provide a read-only analysis mode.

## Phase 3: Advanced Profile Management

Provide greater control over the creation and maintenance of
installation profiles.

- [ ] Approve or reject additions by package series.
- [ ] Create profiles without an existing system inventory.
- [ ] Import existing custom tagfiles.
- [ ] Interactively edit package selections.
- [ ] Support both SKP-to-ADD and ADD-to-SKP changes.
- [ ] Display package descriptions from PACKAGES.TXT.
- [ ] Search and filter packages.
- [ ] Maintain permanent package exclusion lists.
- [ ] Compare two installation profiles.
- [ ] Clone an existing profile as a starting point.
- [ ] Restore previous profile versions.
- [ ] Support predefined package-series selections.
- [ ] Support reusable profiles for different system roles.

Potential system profiles include:

- General-purpose server
- Web and database server
- Headless infrastructure server
- Development workstation
- Desktop workstation
- Container and Kubernetes host

## Phase 4: Usability and Portability

Make SlackProfile easier to use across different administrative
environments.

- [ ] Provide an optional interactive menu-driven interface.
- [ ] Retain command-line operations for scripting and automation.
- [ ] Provide a standalone POSIX shell inventory collector.
- [ ] Support inventory collection without Python.
- [ ] Support importing plain-text package inventories.
- [ ] Support inventory capture from mounted offline systems.
- [ ] Improve Windows compatibility for offline profile management.
- [ ] Provide Markdown, CSV, and JSON report exports.
- [ ] Expand documentation and usage examples.

## Phase 5: Cross-Version Migration

Investigate using inventories from older Slackware releases to
generate installation profiles for newer releases.

- [ ] Import historical Slackware package catalogs.
- [ ] Track package availability across Slackware releases.
- [ ] Support exact-name matching across releases.
- [ ] Identify documented package renames and replacements.
- [ ] Identify packages that have been split or consolidated.
- [ ] Suggest potential replacements using name similarity.
- [ ] Require approval for uncertain package mappings.
- [ ] Remember previously approved mappings.
- [ ] Identify obsolete and discontinued packages.
- [ ] Identify newly introduced packages requiring review.
- [ ] Calculate full-installation coverage using the source release.
- [ ] Support migration across multiple intermediate releases.

Potential sources of migration information include:

- PACKAGES.TXT
- CHANGES_AND_HINTS.TXT
- ChangeLog.txt
- UPGRADE.TXT
- MANIFEST.bz2

Cross-version support will be developed when suitable real-world
migration scenarios are available for testing.

## Phase 6: Installation Validation and Integration

Explore additional capabilities for repeatable and reliable
Slackware deployments.

- [ ] Validate package selections against the target distribution.
- [ ] Identify potentially missing runtime dependencies.
- [ ] Report packages that may be required by selected applications.
- [ ] Generate third-party package installation reports.
- [ ] Track packages installed outside the standard distribution.
- [ ] Support local Slackware package mirrors.
- [ ] Export profiles for USB-based installations.
- [ ] Explore integration with automated provisioning workflows.
- [ ] Document installation validation procedures.

Dependency analysis is intended to assist administrators rather
than introduce automatic dependency resolution without approval.

## Non-Goals

SlackProfile is not intended to become:

- A replacement for Slackware's native package management tools.
- An alternative Linux distribution installer.
- A complete disk imaging or system cloning utility.
- A configuration management platform.
- A third-party package manager.
- A backup solution for application data or system configuration.
- A tool that silently installs or removes packages.

## Contributing

Feature requests, bug reports, compatibility reports, and
contributions from the Slackware community are welcome.

Development priorities may change based on real-world usage,
community feedback, and available testing environments.

This roadmap represents planned directions rather than guaranteed
features or release dates.
