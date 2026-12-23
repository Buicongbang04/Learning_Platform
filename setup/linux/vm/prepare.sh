#!/bin/bash
set -eux
export DEBIAN_FRONTEND=noninteractive
printf 'Acquire::Retries "5";\nAcquire::http::Timeout "30";\n' > /etc/apt/apt.conf.d/90-lab

rm -rf /etc/apt/sources.list.d/* /etc/apt/mirrors
kho='[check-valid-until=no] http://snapshot.debian.org/archive'
cat > /etc/apt/sources.list <<HET
deb $kho/debian/20261201T000000Z bookworm main
deb $kho/debian/20261201T000000Z bookworm-updates main
deb $kho/debian-security/20261201T000000Z bookworm-security main
HET
apt-get update -qq
apt-get install -y -qq --no-install-recommends \
  man-db manpages less sudo vim nano tmux bash-completion jq strace lsof tree file procps psmisc xz-utils zstd zip unzip bzip2 \
  lvm2 parted gdisk nftables rsync openssh-server openssh-client dnsutils traceroute tcpdump iproute2 iputils-ping iputils-arping \
  netcat-openbsd curl sysstat shellcheck dpkg-dev
apt-get purge -y -qq unattended-upgrades || true

userdel -rf fde
useradd -m -u 1000 -s /bin/bash hoc
echo 'hoc ALL=(ALL:ALL) NOPASSWD:ALL' > /etc/sudoers.d/hoc
echo 'Defaults !lecture' > /etc/sudoers.d/lab
rm -f /etc/sudoers.d/90-cloud-init-users
chmod 440 /etc/sudoers.d/*
usermod -aG adm,systemd-journal hoc
echo root:lab | chpasswd
echo hoc >> /etc/hushlogins
sed -i 's|^HUSHLOGIN_FILE.*|HUSHLOGIN_FILE /etc/hushlogins|' /etc/login.defs
echo 'LANG=C.UTF-8' > /etc/default/locale

chmod 755 /opt/lab /opt/lab/login
cat /opt/lab/lab.bashrc >> /etc/bash.bashrc
echo lab > /etc/hostname
printf '127.0.0.1 localhost\n127.0.1.1 lab\n' > /etc/hosts

touch /etc/cloud/cloud-init.disabled
systemctl mask systemd-networkd-wait-online.service apt-daily.timer apt-daily-upgrade.timer man-db.timer dpkg-db-backup.timer e2scrub_all.timer
systemctl enable lab-agent.service
systemctl disable ssh.service nftables.service || true
rm -f /etc/netplan/* /etc/network/interfaces.d/*

bash /opt/lab/kho-goi.sh
echo GRUB_TIMEOUT=5 > /etc/default/grub.d/15_timeout.cfg
update-grub
sed -i 's/set timeout=5$/set timeout=0/' /boot/grub/grub.cfg
rm -f /etc/apt/apt.conf.d/90-lab
rm -rf /var/lib/cloud /root/.ssh
journalctl --rotate
journalctl --vacuum-size=1
fstrim -av || true
sync
echo LINUXKIT-XONG
sync
