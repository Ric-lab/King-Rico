#!/bin/bash
# Compares RicoEconomy.cs with the web engine round by round: node writes the reference, the Unity
# image's Roslyn and .NET 6 run the C# port, and the two files must be identical.
# Usage: lab/Tools/economy/check.sh [rounds=200000] [seed=912]   (needs node and docker)
set -e
N=${1:-200000};SEED=${2:-912}
HERE=$(cd "$(dirname "$0")" && pwd);SCRIPTS=$(cd "$HERE/../../Assets/Scripts" && pwd)
OUT=$(mktemp -d);trap 'rm -rf "$OUT"' EXIT
cp "$HERE/Program.cs" "$OUT/"
node "$HERE/ref.cjs" "$N" "$SEED" "$OUT/web.txt"
IMG=unityci/editor@sha256:432daf3e52ae17f34f4fe49f2064a924cd2c18f3b3ae6d4d264bf840af5a32ec
docker run --rm --entrypoint bash -v "$SCRIPTS":/src:ro -v "$OUT":/w $IMG -c '
D=/opt/unity/Editor/Data;R=$D/NetCoreRuntime/shared/Microsoft.NETCore.App/6.0.21
refs=$(ls $R/*.dll | grep -v -e Native -e mscorlib.dll -e netstandard | sed "s/^/-r:/" | tr "\n" " ")
$D/NetCoreRuntime/dotnet $D/DotNetSdkRoslyn/csc.dll -nologo -langversion:9 -optimize+ -nostdlib $refs -r:$R/netstandard.dll -out:/w/eco.dll /src/RicoEconomy.cs /w/Program.cs >/w/csc.log 2>&1 || { grep error /w/csc.log | head -20; exit 1; }
echo "{\"runtimeOptions\":{\"tfm\":\"net6.0\",\"framework\":{\"name\":\"Microsoft.NETCore.App\",\"version\":\"6.0.21\"}}}" > /w/eco.runtimeconfig.json
$D/NetCoreRuntime/dotnet /w/eco.dll '"$N $SEED"' /w/unity.txt'
if cmp -s "$OUT/web.txt" "$OUT/unity.txt";then echo "RicoEconomy = park.cjs: $(wc -l < "$OUT/web.txt") rounds, seed $SEED";else diff "$OUT/web.txt" "$OUT/unity.txt" | head -6;exit 1;fi
