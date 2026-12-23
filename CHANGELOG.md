# Changelog

All notable changes to SlackProfile will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- Initial SlackProfile command-line utility.
- Capture installed Slackware package inventories in JSON format.
- Record system hostname, Slackware release, and inventory timestamp.
- Generate custom installation tagfiles from existing system inventories.
- Incrementally merge package selections from multiple systems.
- Preserve previously approved package selections during subsequent merges.
- Report package coverage across individual Slackware package series.
- Detect potentially full installations using a configurable threshold.
- Preview proposed SKP-to-ADD changes before modifying tagfiles.
- Support collective and individual approval of package additions.
- Identify installed packages absent from the source package catalog.
- Warn when packages marked ADD in official tagfiles remain unselected.
- Create timestamped backups of existing installation profiles.
- Record profile merge history.
- Prevent accidental overwriting of existing inventory files.
- Generate tagfiles with Unix line endings across supported platforms.
- Support offline operation without external Python dependencies.
- Initial project documentation and MIT license.

### Known Limitations

- Package inventories must correspond to the target Slackware release.
- Source distribution release is not independently verified.
- Package dependency resolution is not performed.
- Only one inventory can be merged per operation.
- Existing ADD selections cannot be removed through the utility.
- Package selections are reproduced, not exact package versions,
  configuration files, or complete system images.
- Automated regression testing and full installation validation
  are pending.
