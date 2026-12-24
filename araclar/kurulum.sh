#!/bin/bash
# Sabit sürümler. Bir araç kurulamazsa oturum yine açılır.
pip install -q 'markitdown[all]' || true
uv tool install -q graphifyy==0.9.133 || true
uv tool install -q --python 3.13 git+https://github.com/NVIDIA/skillspector.git@c41a67a6e4a1832d0af964e4880f3f930863f602 || true
npm install -g --silent @playwright/cli@0.1.27 || true
mkdir -p ~/.playwright ~/.local/bin
echo '{"browser":{"browserName":"chromium","launchOptions":{"executablePath":"/opt/pw-browsers/chromium","chromiumSandbox":false}}}' > ~/.playwright/cli.config.json
T=$(mktemp -d)
curl -sSfL -o "$T/rtk.tgz" https://github.com/rtk-ai/rtk/releases/download/v1.4.0/rtk-x86_64-unknown-linux-musl.tar.gz \
  && echo "de84bd34266d0bcf78b7a33c94e603611ad29df3eacf8cc24cec411466d141c9  $T/rtk.tgz" | sha256sum -c --quiet \
  && tar xzf "$T/rtk.tgz" -C ~/.local/bin rtk || true
rm -rf "$T"
exit 0
