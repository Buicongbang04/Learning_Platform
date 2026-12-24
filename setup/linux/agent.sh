#!/bin/sh
mkdir -p /run/lab
mkfifo -m 622 /run/lab/request
mkdir /run/lab/replies
chmod 777 /run/lab/replies
chmod 622 /run/lab/request
cp -a /etc/skel/. /home/hoc/
chown -R hoc:hoc /home/hoc
if [ "$1" = sudo ]; then
  echo 'hoc ALL=(ALL:ALL) NOPASSWD:ALL' > /etc/sudoers.d/hoc
  chmod 440 /etc/sudoers.d/hoc
fi
(while :; do cat /run/lab/request; done) &
echo ready
exec cat > /dev/null
