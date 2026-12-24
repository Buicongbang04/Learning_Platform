#!/bin/bash
if [ -s /opt/lab/size ]; then
  stty $(cat /opt/lab/size)
fi
login -f hoc
if [ "$(systemctl is-system-running)" != stopping ]; then
  echo exit > /run/lab/request
fi
