FROM debian:12@sha256:b67460dbc208490b4a9bc304fbf64bdbba683ac535343686e2fe5639eeffd9e6

RUN rm -f /etc/dpkg/dpkg.cfg.d/docker* /etc/apt/sources.list.d/* \
 && echo 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261201T000000Z bookworm main' > /etc/apt/sources.list \
 && apt-get update -qq \
 && export DEBIAN_FRONTEND=noninteractive \
 && apt-get install -y -qq --no-install-recommends --reinstall $(dpkg-query -W -f '${Package} ') > /dev/null \
 && apt-get install -y -qq --no-install-recommends \
    man-db manpages less sudo vim nano tmux bash-completion jq strace lsof tree file procps psmisc \
    xz-utils zstd zip unzip bzip2 shellcheck > /dev/null \
 && mandb -cq \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -m -s /bin/bash hoc \
 && echo 'Defaults !lecture' > /etc/sudoers.d/lab \
 && chmod 440 /etc/sudoers.d/lab

COPY agent.sh /opt/lab/agent
COPY lab.bashrc /opt/lab/lab.bashrc
RUN chmod 755 /opt/lab /opt/lab/agent \
 && chmod 644 /opt/lab/lab.bashrc \
 && cat /opt/lab/lab.bashrc >> /etc/bash.bashrc \
 && printf '. /etc/bash.bashrc\n. /etc/skel/.bashrc\n' > /opt/lab/clean.bashrc

ENV LANG=C.UTF-8
