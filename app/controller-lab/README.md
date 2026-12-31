# BLUE ATLAS Controller Lab

An original, dependency-free browser test for Linux, desktop users, and later Quest integration. Serve from a local-only HTTP server (`python3 -m http.server 8777 --bind 127.0.0.1 --directory app/controller-lab`) and open `http://127.0.0.1:8777/`. Focus the page and press a controller button. When the browser uses a nonstandard mapping verify actual button positions rather than relying on labels.

- Browser-reported sticks, buttons, analog triggers, mapping, dead zone and recenter preview.
- A clearly labeled simulation of two virtual hands and grip, not real IMU pose data. The demo cannot be mistaken for connected hardware.
- The Linux Sony device and motion-sensor interfaces can be detected separately. The standard Gamepad API does not provide DualShock IMU data. Do not broaden /dev/input permissions; any future native sensor helper must use only the approved Sony motion device and never a keyboard, microphone, or global input capture.
- Next PR ideas: controller calibration and signed-axis mapping; comfort turn and smooth/snap presets; motion sensor calibration and a read-only orientation experiment; WebXR Quest Touch six-DoF poses and hand joints, grab/release gesture tests; map controller grip and tracked hand poses to the 22-joint character rig with separate optional blend joints. PS4 grip is simulated, not anatomical tracking. Validate physical Quest and native Godot separately.
- No camera, microphone, external requests, telemetry, or persistent input log. Existing Palace rooms, character assets, voice and private build are unchanged. No public publishing implied.

## Hardware acceptance

Test Cross, Circle, sticks (release to zero), L2/R2 analog changes, buttons and reconnect. Visual demo and input math self-test are not evidence of physical controller input. Browser consent/connection is required for actual readings. For VR use headset boundaries and begin stationary; keep head orientation independent of character motion.
