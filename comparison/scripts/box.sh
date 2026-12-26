#!/bin/bash
# box.sh WORKDIR CMD...: run CMD in WORKDIR with no network, an empty home and no secrets.
# Only the system, this repo's toolchains (read-only), ~/.blood (read-only) and WORKDIR (writable) are visible.
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd -P)
work=$(cd "$1" && pwd -P); shift
clever=$(echo "$repo"/toolchains/clever/*)
lean=$(echo "$repo"/toolchains/lean/*)
blood=(); [ -d "$HOME/.blood" ] && blood=(--ro-bind "$HOME/.blood" /opt/blood)
exec bwrap --unshare-all --die-with-parent --new-session --clearenv \
  --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
  --ro-bind-try /etc/alternatives /etc/alternatives \
  --proc /proc --dev /dev --tmpfs /tmp \
  --ro-bind "$repo/toolchains" /opt/tc --ro-bind "$clever" /opt/clever --ro-bind "$lean" /opt/lean "${blood[@]}" \
  --bind "$work" /work --chdir /work --setenv HOME /tmp \
  --setenv PATH /opt/clever/bin:/opt/lean/bin:/opt/blood/bin:/opt/tc/ailang/bin:/opt/tc/vera/bin:/usr/lib/llvm-18/bin:/usr/bin:/bin \
  --setenv CLEVER_LEAN /opt/lean/bin/lean \
  timeout "${BOX_TIMEOUT:-300}" "$@"
