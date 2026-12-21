#!/bin/bash
source "$(dirname "$0")/lib.sh"
debian_base
apt-get install -y podman uidmap slirp4netns fuse-overlayfs dbus-user-session golang-github-containernetworking-plugin-dnsname
if ! grep -q "^$LAB_USER:" /etc/subuid; then usermod --add-subuids 100000-165535 "$LAB_USER"; fi
if ! grep -q "^$LAB_USER:" /etc/subgid; then usermod --add-subgids 100000-165535 "$LAB_USER"; fi
echo "podman $(dpkg-query -W -f '${Version}' podman)"
printf '[storage]\ndriver = "overlay"\n' > /etc/containers/storage.conf
rocky_linger
cat >> /etc/environment <<'ENV'
http_proxy="http://10.0.2.100:3128"
https_proxy="http://10.0.2.100:3128"
no_proxy="localhost,127.0.0.1"
ENV
profile_quirks
finalize
