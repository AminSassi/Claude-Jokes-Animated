#!/bin/bash
# quick1.sh NN shots : photos in the background, a few pictures wide
exec timeout ${T:-150} bash engine/quick.sh "$@"
