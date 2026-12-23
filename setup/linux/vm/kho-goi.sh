#!/bin/bash
set -eu
kho=/opt/kho-goi
mkdir -p $kho
cd $kho
apt-get download -qq hello sl figlet ncdu htop bc libncurses6 libnl-3-200 libnl-genl-3-200

goi() {
  local ten=$1 ban=$2 can=$3 mo_ta=$4 thu_muc
  thu_muc=$(mktemp -d)
  mkdir -p "$thu_muc/DEBIAN" "$thu_muc/usr/bin" "$thu_muc/usr/share/$ten" "$thu_muc/etc"
  printf 'Package: %s\nVersion: %s\nArchitecture: all\nMaintainer: Phong tap <lab@localhost>\nSection: misc\nPriority: optional\n' "$ten" "$ban" > "$thu_muc/DEBIAN/control"
  [ -z "$can" ] || printf 'Depends: %s\n' "$can" >> "$thu_muc/DEBIAN/control"
  printf 'Description: %s\n' "$mo_ta" >> "$thu_muc/DEBIAN/control"
  printf '#!/bin/sh\necho "%s %s"\n' "$ten" "$ban" > "$thu_muc/usr/bin/$ten"
  chmod 755 "$thu_muc/usr/bin/$ten"
  echo "$ban" > "$thu_muc/usr/share/$ten/ban"
  echo "mau = xanh" > "$thu_muc/etc/$ten.conf"
  echo "/etc/$ten.conf" > "$thu_muc/DEBIAN/conffiles"
  dpkg-deb --root-owner-group -b "$thu_muc" "$kho/${ten}_${ban}_all.deb" > /dev/null
  rm -r "$thu_muc"
}

goi chu-mau 1.0 "" "bang mau cho chu, thu vien dung chung"
for ban in 1.0 1.4 2.0; do
  goi in-nhan "$ban" "chu-mau" "in nhan dan gia sach"
done
goi dem-kho 0.9 "" "dem so sach con trong kho"
goi dem-kho 1.2 "" "dem so sach con trong kho"
goi gui-thu 3.1 "" "gui thu nhac khach tra sach"
goi doi-ten-anh 1.0 "" "doi ten anh bia theo ma sach"

dpkg-scanpackages -m . > Packages 2> /dev/null
apt-get clean
rm -rf /var/lib/apt/lists/*
echo "deb [trusted=yes] file:$kho ./" > /etc/apt/sources.list
apt-get update -qq
