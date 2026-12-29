#!/bin/bash
# bash tools/models/build.sh <workdir> [names]    builds every model with Blender (or only the named ones) and packs them into web/data/models.bin
ALL="recruit raider heavy boss tyre chunk splinter postblue postred rifle jeep bike heli tank bay cables canyon divider dividerend"
W="$(mkdir -p "$1" && cd "$1" && pwd)"; shift; cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; BL="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
N="$*"; for n in $ALL; do [ -f "$W/$n.json" ] || case " $N " in *" $n "*) ;; *) N="$N $n";; esac; done
echo $N | tr ' ' '\n' | xargs -P 6 -I{} "$BL" -b --factory-startup --python-exit-code 1 --python build.py -- "$W" {} 2>&1 | grep -E "MODEL|Error|error|line "
python3 pack.py "$W" ../../web/data
