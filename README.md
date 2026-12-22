# SlackProfile

SlackProfile is a lightweight package inventory and installation profile management utility for Slackware Linux.

Slackware's tagfiles provide a convenient way to customize package selections during installation. However, over time, systems evolve. Additional packages are installed, original tagfiles become outdated, and sometimes those tagfiles are lost altogether.

SlackProfile helps bridge the gap between your original installation profile and the actual package selections on your running systems.

With SlackProfile, you can:

- Reconstruct lost or outdated tagfiles from existing Slackware installations.
- Capture and preserve package inventories before retiring or rebuilding systems.
- Incrementally merge package selections from multiple systems into a master installation profile.
- Review and approve proposed package additions before modifying existing tagfiles.
- Detect potentially full installations to avoid unintentionally expanding a carefully curated profile.
- Identify installed packages outside the standard Slackware distribution.

SlackProfile is designed to complement Slackware's native package management and installation tools, rather than replace them.

It reproduces package selections, not complete system images, configuration files or exact installed package versions.
