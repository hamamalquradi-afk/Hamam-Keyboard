#!/usr/bin/env bash
# P00 synthetic Android emulator smoke test; never a physical-device acceptance.
set -Eeuo pipefail
export LC_ALL=C
apk=$(realpath "$1")
out=$(realpath -m "$2")
mkdir -p "$out"
exec > >(tee "$out/runtime-smoke.log") 2>&1
sdk=${ANDROID_HOME:?Android SDK required}
manager="$sdk/cmdline-tools/latest/bin/sdkmanager"
avdmanager="$sdk/cmdline-tools/latest/bin/avdmanager"
adb="$sdk/platform-tools/adb"
image='system-images;android-35;default;x86_64'
avd=p00_smoke_35
pkg=helium314.keyboard
host=org.hamam.p00probe
serial=emulator-5554
export ANDROID_SERIAL="$serial"
export ANDROID_AVD_HOME="$RUNNER_TEMP/p00-avds"
mkdir -p "$ANDROID_AVD_HOME"
work=$(mktemp -d "$RUNNER_TEMP/p00-probe.XXXXXX")
emulator_pid=''
stage=preflight
trap 'rc=$?; printf "ERROR stage=%s line=%s exit=%s command=%s\n" "$stage" "$LINENO" "$rc" "$BASH_COMMAND" >&2; exit "$rc"' ERR
trap 'exit 130' INT
trap 'exit 143' TERM
cleanup() {
  local rc=$?
  trap - EXIT ERR INT TERM
  set +e
  if [[ -n "$emulator_pid" ]]; then
    timeout 20 "$adb" logcat -d -b crash > "$out/crash-buffer.txt" 2>&1
    timeout 20 "$adb" emu kill >/dev/null 2>&1
    kill "$emulator_pid" 2>/dev/null
    for ((i=0; i<10; i++)); do
      kill -0 "$emulator_pid" 2>/dev/null || break
      sleep 1
    done
    kill -KILL "$emulator_pid" 2>/dev/null
    wait "$emulator_pid" 2>/dev/null
  fi
  rm -rf "$work"
  printf 'exit_code=%s\n' "$rc" > "$out/runtime-exit.txt"
  printf 'last_stage=%s\n' "$stage" > "$out/runtime-stage.txt"
  exit "$rc"
}
trap cleanup EXIT
printf 'environment=ANDROID_EMULATOR\napi=35\nabi=x86_64\nsource_sha=%s\n' "$(git rev-parse HEAD)" > "$out/runtime-environment.txt"
sha256sum "$apk" > "$out/runtime-apk-sha256.txt"
# Use official Ubuntu packages and Android SDK only. Record the host, never dump its environment.
stage=host_preflight
{
  cat /etc/os-release
  uname -m
  id
  df -h "$sdk" "$RUNNER_TEMP"
  printf 'sdk=%s\nbuild_tools=%s\n' "$sdk" "$APK_TOOLS"
} > "$out/host-preflight.txt"
for tool in timeout sudo apt-get dpkg-query ldd java javac jar keytool zip python3 diff; do
  command -v "$tool" || { echo "Required host tool missing: $tool" >&2; exit 1; }
done
[[ $(uname -m) == x86_64 ]]
for tool in "$manager" "$avdmanager" "$APK_TOOLS/apksigner" "$APK_TOOLS/aapt2" "$APK_TOOLS/d8" "$APK_TOOLS/zipalign"; do
  [[ -x "$tool" ]] || { echo "Required SDK executable missing: $tool" >&2; exit 1; }
done
test -s "$apk"
test -c /dev/kvm
sudo chgrp "$(id -gn)" /dev/kvm
sudo chmod g+rw /dev/kvm
test -r /dev/kvm && test -w /dev/kvm
ls -l /dev/kvm > "$out/kvm-permissions.txt"
stage=host_dependencies
# Run 48184841318 failed with libpulse.so.0 absent, even with -no-audio.
# libpulse0 is the official Ubuntu 24.04 package providing that SONAME.
timeout 180 sudo apt-get -o Acquire::Retries=2 update > "$out/apt-update.txt" 2>&1
timeout 180 sudo env DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=2 install -y --no-install-recommends libpulse0 > "$out/apt-install.txt" 2>&1
dpkg-query -W libpulse0 | tee "$out/host-packages.txt"
stage=sdk_install
timeout 420 "$manager" --sdk_root="$sdk" --channel=0 "$image" 'platforms;android-35' 'emulator' 'platform-tools' > "$out/sdk-install.txt" 2>&1
cp "$sdk/system-images/android-35/default/x86_64/source.properties" "$out/emulator-image.properties"
cp "$sdk/emulator/source.properties" "$out/emulator-package.properties"
qemu="$sdk/emulator/qemu/linux-x86_64/qemu-system-x86_64"
for tool in "$sdk/emulator/emulator" "$qemu" "$adb"; do
  [[ -x "$tool" ]] || { echo "SDK installation missing executable: $tool" >&2; exit 1; }
done
test -s "$sdk/platforms/android-35/android.jar"
stage=dynamic_loader
# Use the SDK's bundled runtime search paths when inspecting its trusted QEMU binary.
# Do not replace libraries or bypass the emulator launcher.
LD_LIBRARY_PATH="$sdk/emulator/lib64:$sdk/emulator/lib64/qt/lib:$sdk/emulator/lib64/gles_swiftshader" \
  timeout 30 ldd "$qemu" > "$out/qemu-ldd.txt" 2>&1
if grep -F 'not found' "$out/qemu-ldd.txt"; then
  echo 'Unresolved QEMU shared libraries; see qemu-ldd.txt' >&2
  exit 1
fi
stage=emulator_version
timeout 30 "$sdk/emulator/emulator" -version > "$out/emulator-version.txt" 2>&1
cat "$out/emulator-version.txt"
stage=acceleration
timeout 30 "$sdk/emulator/emulator" -accel-check | tee "$out/emulator-acceleration.txt"
stage=avd_create
timeout 60 "$avdmanager" create avd -n "$avd" -k "$image" --force <<<no
stage=emulator_boot
"$sdk/emulator/emulator" -avd "$avd" -port 5554 -no-window -no-audio -no-boot-anim -no-snapshot -wipe-data -gpu swiftshader_indirect -accel on > "$out/emulator-console.txt" 2>&1 &
emulator_pid=$!
boot_deadline=$((SECONDS + 300))
booted=false
while (( SECONDS < boot_deadline )); do
  kill -0 "$emulator_pid" 2>/dev/null || { echo "Emulator exited before boot; see emulator-console.txt" >&2; exit 1; }
  if [[ $(timeout 5 "$adb" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r') == 1 ]]; then
    booted=true; break
  fi
  sleep 2
done
"$adb" devices -l > "$out/adb-devices.txt"
[[ "$booted" == true ]] || { echo "Android boot timed out" >&2; exit 1; }
printf 'BOOT=PASS\n' > "$out/runtime-checks.txt"
[[ $("$adb" shell getprop ro.build.version.sdk | tr -d '\r') == 35 ]]
"$adb" shell getprop ro.product.model | tee "$out/device-model.txt"
"$adb" shell getprop ro.build.fingerprint | tee "$out/device-fingerprint.txt"
"$adb" shell input keyevent 82
"$adb" shell settings put system accelerometer_rotation 0
"$adb" shell settings put system user_rotation 0
"$adb" shell settings put secure show_ime_with_hard_keyboard 1
stage=product_install
# Verify the exact candidate bytes and install without granting optional permissions.
"$APK_TOOLS/apksigner" verify --verbose --print-certs "$apk" > "$out/runtime-signature.txt"
timeout 90 "$adb" install "$apk" | tee "$out/install.txt"
grep -qx Success "$out/install.txt"
"$adb" shell pm path "$pkg" | tee "$out/installed-path.txt"
grep -q '^package:' "$out/installed-path.txt"
"$adb" shell pm revoke "$pkg" android.permission.READ_CONTACTS
"$adb" shell dumpsys package "$pkg" > "$out/installed-package.txt"
grep -E 'android.permission.READ_CONTACTS: granted=false' "$out/installed-package.txt"
"$adb" shell ime list -a -s | tr -d '\r' > "$out/ime-list.txt"
mapfile -t ids < <(grep -E '^helium314\.keyboard/' "$out/ime-list.txt")
test "${#ids[@]}" -eq 1
ime=${ids[0]}
"$adb" shell ime enable "$ime"
"$adb" shell ime set "$ime"
[[ $("$adb" shell settings get secure default_input_method | tr -d '\r') == "$ime" ]]
printf 'INSTALL=PASS\nIME_SELECTION=PASS\nCONTACT_PERMISSION_DENIED=PASS\n' >> "$out/runtime-checks.txt"
stage=editor_build
# Compile a disposable editor using only Android platform APIs (not part of the product APK).
cat > "$work/AndroidManifest.xml" <<'XML'
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="org.hamam.p00probe">
  <uses-sdk android:minSdkVersion="35" android:targetSdkVersion="35"/>
  <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>
  <application android:label="P00 synthetic editor" android:theme="@android:style/Theme.Material.Light.NoActionBar">
    <activity android:name=".ProbeActivity" android:exported="true" android:windowSoftInputMode="stateAlwaysVisible|adjustResize"/>
  </application>
</manifest>
XML
cat > "$work/ProbeActivity.java" <<'JAVA'
package org.hamam.p00probe;
import android.app.Activity;
import android.os.Bundle;
import android.content.Context;
import android.net.ConnectivityManager;
import android.view.View;
import android.view.WindowInsets;
import android.view.inputmethod.InputMethodManager;
import android.widget.EditText;
import android.util.Log;
import android.text.InputType;
public final class ProbeActivity extends Activity {
    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        EditText editor = new EditText(this);
        editor.setId(12345);
        editor.setHint("P00 synthetic editor");
        editor.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        setContentView(editor);
        // Android's stub bootclasspath is not a full Java SE lambda bootstrap API.
        editor.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
            @Override public WindowInsets onApplyWindowInsets(View v, WindowInsets insets) {
                ConnectivityManager cm = (ConnectivityManager)getSystemService(Context.CONNECTIVITY_SERVICE);
                Log.i("P00Probe", "ime_visible=" + insets.isVisible(WindowInsets.Type.ime())
                        + " orientation=" + getResources().getConfiguration().orientation
                        + " network_available=" + (cm.getActiveNetwork() != null));
                return v.onApplyWindowInsets(insets);
            }
        });
        editor.requestFocus();
        editor.postDelayed(new Runnable() {
            @Override public void run() {
                ((InputMethodManager)getSystemService(Context.INPUT_METHOD_SERVICE))
                        .showSoftInput(editor, InputMethodManager.SHOW_IMPLICIT);
            }
        }, 800);
    }
}
JAVA
jar="$sdk/platforms/android-35/android.jar"
mkdir -p "$work/classes" "$work/dex"
{
  java -version
  javac -version
  printf 'android_bootclasspath=%s\n' "$jar"
  sha256sum "$jar"
} > "$out/editor-toolchain.txt" 2>&1
timeout 60 javac -source 8 -target 8 -bootclasspath "$jar" -d "$work/classes" "$work/ProbeActivity.java"
# Include the activity AND every generated listener/Runnable class in the D8 input.
# Verify the class inventory so a future change cannot silently omit nested classes.
test -s "$work/classes/org/hamam/p00probe/ProbeActivity.class"
test -s "$work/classes/org/hamam/p00probe/ProbeActivity\$1.class"
test -s "$work/classes/org/hamam/p00probe/ProbeActivity\$2.class"
jar --create --file "$work/probe-classes.jar" -C "$work/classes" .
(cd "$work/classes" && find . -type f -name '*.class' | sed 's|^./||' | sort) > "$out/editor-compiled-classes.txt"
jar tf "$work/probe-classes.jar" | grep '\.class$' | sort > "$out/editor-d8-input-classes.txt"
diff -u "$out/editor-compiled-classes.txt" "$out/editor-d8-input-classes.txt"
stage=editor_dex
timeout 60 "$APK_TOOLS/d8" --lib "$jar" --min-api 35 --output "$work/dex" "$work/probe-classes.jar"
test -s "$work/dex/classes.dex"
stage=editor_package
"$APK_TOOLS/aapt2" link -o "$work/host-unsigned.apk" -I "$jar" --manifest "$work/AndroidManifest.xml"
(cd "$work/dex" && zip -q "$work/host-unsigned.apk" classes.dex)
"$APK_TOOLS/zipalign" -f 4 "$work/host-unsigned.apk" "$work/host-aligned.apk"
# Ephemeral signing key solely for the separate synthetic test host.
keytool -genkeypair -keystore "$work/host.jks" -storepass p00probe-test -keypass p00probe-test -alias probe -keyalg RSA -keysize 2048 -validity 1 -dname 'CN=P00 synthetic test host' -noprompt
"$APK_TOOLS/apksigner" sign --ks "$work/host.jks" --ks-key-alias probe --ks-pass pass:p00probe-test --key-pass pass:p00probe-test --out "$work/host.apk" "$work/host-aligned.apk"
stage=editor_verify
"$APK_TOOLS/zipalign" -c 4 "$work/host.apk"
"$APK_TOOLS/apksigner" verify --verbose --print-certs "$work/host.apk" > "$out/editor-signature.txt"
sha256sum "$work/host.apk" > "$out/editor-apk-sha256.txt"
printf 'EDITOR_BUILD=PASS\n' >> "$out/runtime-checks.txt"
stage=editor_install
timeout 90 "$adb" install "$work/host.apk" | tee "$out/editor-install.txt"
grep -qx Success "$out/editor-install.txt"
printf 'EDITOR_INSTALL=PASS\n' >> "$out/runtime-checks.txt"
show_editor() {
  local label=$1 orientation=$2 network=$3 start
  local pattern="ime_visible=true orientation=$orientation"
  if [[ "$network" == false ]]; then pattern+=" network_available=false"; fi
  "$adb" logcat -b main -c
  start=$(date +%s%3N)
  timeout 30 "$adb" shell am start -W -n "$host/.ProbeActivity" | tee "$out/$label-launch.txt"
  for ((n=0; n<40; n++)); do
    timeout 15 "$adb" logcat -d -s P00Probe:I '*:S' > "$out/$label-editor.txt"
    if grep -Fq "$pattern" "$out/$label-editor.txt"; then break; fi
    sleep 1
  done
  grep -Fq "$pattern" "$out/$label-editor.txt"
  "$adb" shell dumpsys input_method > "$out/$label-ime.txt"
  [[ $("$adb" shell settings get secure default_input_method | tr -d '\r') == "$ime" ]]
  grep -Fq "$host" "$out/$label-ime.txt"
  grep -Fq "$ime" "$out/$label-ime.txt"
  timeout 15 "$adb" exec-out screencap -p > "$out/$label-screen.png"
  test -s "$out/$label-screen.png"
  # This is host launch-to-observed IME visibility, NOT a keystroke latency measurement.
  printf '%s_launch_to_visible_ms=%s\n' "$label" "$(( $(date +%s%3N) - start ))" >> "$out/runtime-timing.txt"
  printf '%s=PASS\n' "$label" >> "$out/runtime-checks.txt"
}
stage=editor_initial
show_editor INITIAL_VISIBLE 1 any
stage=offline
"$adb" shell svc wifi disable
"$adb" shell svc data disable
"$adb" shell cmd connectivity airplane-mode enable
[[ $("$adb" shell settings get global airplane_mode_on | tr -d '\r') == 1 ]]
"$adb" shell dumpsys connectivity > "$out/offline-connectivity.txt"
"$adb" shell am force-stop "$host"
show_editor OFFLINE_REOPEN_VISIBLE 1 false
stage=rotation
"$adb" shell settings put system user_rotation 1
# Wait for the Activity to recreate and assert visibility using the same actual host.
sleep 2
"$adb" shell am force-stop "$host"
show_editor LANDSCAPE_REOPEN_VISIBLE 2 false
"$adb" shell dumpsys window displays > "$out/landscape-displays.txt"
"$adb" shell settings put system user_rotation 0
"$adb" shell am force-stop "$host"
show_editor PORTRAIT_REOPEN_VISIBLE 1 false
stage=measurements
"$adb" shell dumpsys meminfo "$pkg" > "$out/memory-sample.txt"
pid=$("$adb" shell pidof "$pkg" | tr -d '\r' | awk '{print $1}')
test -n "$pid"
"$adb" shell top -b -n 1 -p "$pid" > "$out/cpu-sample.txt"
# Package path size is the installed base APK, not total installed application data.
installed=$(sed -n 's/^package://p' "$out/installed-path.txt" | head -1 | tr -d '\r')
"$adb" shell stat -c %s "$installed" > "$out/installed-base-apk-bytes.txt"
"$adb" shell dumpsys package "$pkg" > "$out/final-package.txt"
grep -E 'android.permission.READ_CONTACTS: granted=false' "$out/final-package.txt"
"$adb" logcat -d -b crash > "$out/crash-buffer.txt"
if grep -Eq 'Process: helium314\.keyboard([,:]|$)' "$out/crash-buffer.txt"; then
  echo 'Product crash found'; exit 1
fi
stage=complete
printf 'SMOKE_ONLY=PASS\nHARDWARE_GATE=BLOCKED\nTYPING_GESTURES_CLIPBOARD_TALKBACK_PERFORMANCE=NOT_RUN\n' >> "$out/runtime-checks.txt"
