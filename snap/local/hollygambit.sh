#!/bin/sh
# Point ALSA at the desktop's sound server, then start the game.
for dir in "$SNAP"/usr/lib/*-linux-gnu*; do
	LD_LIBRARY_PATH="${LD_LIBRARY_PATH:+$LD_LIBRARY_PATH:}$dir:$dir/pulseaudio"
done
export LD_LIBRARY_PATH
export ALSA_CONFIG_PATH="$SNAP/etc/asound.conf"

# A snap has its own runtime folder; the sound server's socket is one level up
if [ -z "$PULSE_SERVER" ] && [ -S "$XDG_RUNTIME_DIR/../pulse/native" ]; then
	export PULSE_SERVER="unix:$XDG_RUNTIME_DIR/../pulse/native"
fi

exec "$SNAP/bin/hollygambit-bin" "$@"
