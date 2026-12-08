#!/usr/bin/env bash
# P00 synthetic Android emulator smoke test; never a physical-device acceptance.
set -euo pipefail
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
cleanup() {
  local rc=$?
  trap - EXIT
  set +e
  if [[ -n "$emulator_pid" ]]; then
    timeout 20 "$adb" logcat -d -b crash > "$out/crash-buffer.txt" 2>&1
    timeout 20 "$adb" emu kill >/dev/null 2>&1
    kill "$emulator_pid" 2>/dev/null
  fi
  rm -rf "$work"
  printf 'exit_code=%s\n' "$rc" > "$out/runtime-exit.txt"
  exit "$rc"
}
trap cleanup EXIT
printf 'environment=ANDROID_EMULATOR\napi=35\nabi=x86_64\nsource_sha=%s\n' "$(git rev-parse HEAD)" > "$out/runtime-environment.txt"
sha256sum "$apk" > "$out/runtime-apk-sha256.txt"
# Use only the official SDK and the existing hosted runner; do not fetch third-party actions.
test -c /dev/kvm
sudo chgrp "$(id -gn)" /dev/kvm
sudo chmod g+rw /dev/kvm
test -r /dev/kvm && test -w /dev/kvm
"$manager" --sdk_root="$sdk" --channel=0 "$image" 'platforms;android-35' 'emulator' 'platform-tools'
cp "$sdk/system-images/android-35/default/x86_64/source.properties" "$out/emulator-image.properties"
"$sdk/emulator/emulator" -version > "$out/emulator-version.txt" 2>&1
"$sdk/emulator/emulator" -accel-check | tee "$out/emulator-acceleration.txt"
"$avdmanager" create avd -n "$avd" -k "$image" --force <<<no
"$sdk/emulator/emulator" -avd "$avd" -port 5554 -no-window -no-audio -no-boot-anim -no-snapshot -wipe-data -gpu swiftshader_indirect -accel on > "$out/emulator-console.txt" 2>&1 &
emulator_pid=$!
timeout 300 "$adb" wait-for-device
for ((i=0; i<180; i++)); do
  if [[ $(timeout 10 "$adb" shell getprop sys.boot_completed | tr -d '\r') == 1 ]]; then break; fi
  sleep 2
done
[[ $("$adb" shell getprop sys.boot_completed | tr -d '\r') == 1 ]]
[[ $("$adb" shell getprop ro.build.version.sdk | tr -d '\r') == 35 ]]
"$adb" shell getprop ro.product.model | tee "$out/device-model.txt"
"$adb" shell getprop ro.build.fingerprint | tee "$out/device-fingerprint.txt"
"$adb" shell input keyevent 82
"$adb" shell settings put system accelerometer_rotation 0
"$adb" shell settings put system user_rotation 0
"$adb" shell settings put secure show_ime_with_hard_keyboard 1
# Verify the exact candidate bytes and install without granting optional permissions.
"$APK_TOOLS/apksigner" verify --verbose --print-certs "$apk" > "$out/runtime-signature.txt"
"$adb" install "$apk" | tee "$out/install.txt"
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
printf 'INSTALL=PASS\nIME_SELECTION=PASS\nCONTACT_PERMISSION_DENIED=PASS\n' > "$out/runtime-checks.txt"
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
        editor.setOnApplyWindowInsetsListener((v, insets) -> {
            ConnectivityManager cm = (ConnectivityManager)getSystemService(Context.CONNECTIVITY_SERVICE);
            Log.i("P00Probe", "ime_visible=" + insets.isVisible(WindowInsets.Type.ime())
                    + " orientation=" + getResources().getConfiguration().orientation
                    + " network_available=" + (cm.getActiveNetwork() != null));
            return v.onApplyWindowInsets(insets);
        });
        editor.requestFocus();
        editor.postDelayed(() -> ((InputMethodManager)getSystemService(Context.INPUT_METHOD_SERVICE)).showSoftInput(editor, InputMethodManager.SHOW_IMPLICIT), 800);
    }
}
JAVA
jar="$sdk/platforms/android-35/android.jar"
mkdir -p "$work/classes" "$work/dex"
javac -source 8 -target 8 -bootclasspath "$jar" -d "$work/classes" "$work/ProbeActivity.java"
"$APK_TOOLS/d8" --lib "$jar" --min-api 35 --output "$work/dex" "$work/classes/org/hamam/p00probe/ProbeActivity.class"
"$APK_TOOLS/aapt2" link -o "$work/host-unsigned.apk" -I "$jar" --manifest "$work/AndroidManifest.xml"
(cd "$work/dex" && zip -q "$work/host-unsigned.apk" classes.dex)
"$APK_TOOLS/zipalign" -f 4 "$work/host-unsigned.apk" "$work/host-aligned.apk"
# Ephemeral signing key solely for the separate synthetic test host.
keytool -genkeypair -keystore "$work/host.jks" -storepass p00probe-test -keypass p00probe-test -alias probe -keyalg RSA -keysize 2048 -validity 1 -dname 'CN=P00 synthetic test host' -noprompt
"$APK_TOOLS/apksigner" sign --ks "$work/host.jks" --ks-key-alias probe --ks-pass pass:p00probe-test --key-pass pass:p00probe-test --out "$work/host.apk" "$work/host-aligned.apk"
"$adb" install "$work/host.apk" | grep -qx Success
show_editor() {
  local label=$1 orientation=$2 network=$3 start
  local pattern="ime_visible=true orientation=$orientation"
  if [[ "$network" == false ]]; then pattern+=" network_available=false"; fi
  "$adb" logcat -b main -c
  start=$(date +%s%3N)
  "$adb" shell am start -W -n "$host/.ProbeActivity" | tee "$out/$label-launch.txt"
  for ((n=0; n<40; n++)); do
    "$adb" logcat -d -s P00Probe:I '*:S' > "$out/$label-editor.txt"
    if grep -Fq "$pattern" "$out/$label-editor.txt"; then break; fi
    sleep 1
  done
  grep -Fq "$pattern" "$out/$label-editor.txt"
  "$adb" shell dumpsys input_method > "$out/$label-ime.txt"
  [[ $("$adb" shell settings get secure default_input_method | tr -d '\r') == "$ime" ]]
  grep -Fq "$host" "$out/$label-ime.txt"
  grep -Fq "$ime" "$out/$label-ime.txt"
  # This is host launch-to-observed IME visibility, NOT a keystroke latency measurement.
  printf '%s_launch_to_visible_ms=%s\n' "$label" "$(( $(date +%s%3N) - start ))" >> "$out/runtime-timing.txt"
  printf '%s=PASS\n' "$label" >> "$out/runtime-checks.txt"
}
show_editor INITIAL_VISIBLE 1 any
"$adb" shell svc wifi disable
"$adb" shell svc data disable
"$adb" shell cmd connectivity airplane-mode enable
[[ $("$adb" shell settings get global airplane_mode_on | tr -d '\r') == 1 ]]
"$adb" shell dumpsys connectivity > "$out/offline-connectivity.txt"
"$adb" shell am force-stop "$host"
show_editor OFFLINE_REOPEN_VISIBLE 1 false
"$adb" shell settings put system user_rotation 1
# Wait for the Activity to recreate and assert visibility using the same actual host.
sleep 2
"$adb" shell am force-stop "$host"
show_editor LANDSCAPE_REOPEN_VISIBLE 2 false
"$adb" shell dumpsys window displays > "$out/landscape-displays.txt"
"$adb" shell settings put system user_rotation 0
"$adb" shell am force-stop "$host"
show_editor PORTRAIT_REOPEN_VISIBLE 1 false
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
printf 'SMOKE_ONLY=PASS\nHARDWARE_GATE=BLOCKED\nTYPING_GESTURES_CLIPBOARD_TALKBACK_PERFORMANCE=NOT_RUN\n' >> "$out/runtime-checks.txt"
