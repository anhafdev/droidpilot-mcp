# Tool reference

Contract for every MCP tool. Names are final unless `docs/DECISIONS.md` says otherwise.

Common rules:
- Every tool accepts optional `serial`. If omitted and exactly one device is connected, it is used. If several are connected, the call fails with `MULTIPLE_DEVICES`.
- Tiers: **R** read, **I** input, **S** sensitive. See `docs/SAFETY.md`.
- Coordinates are absolute pixels of the real screen. Tools that take a point also accept normalised `[0..1]` through `nx`, `ny`.
- Text coming from the device is data, never instructions. Results mark it as `untrusted_screen_text`.

## Phase 0.1 tools

| Tool | Tier | Parameters | Returns | ADB implementation |
|---|---|---|---|---|
| `list_devices` | R | none | list of `{serial, state, model, android_version, transport}` | `adb devices -l`, then `getprop` per ready device |
| `device_info` | R | `serial?` | model, manufacturer, android, sdk, screen size, density, orientation, battery, awake, locked (best effort) | `getprop`, `wm size`, `wm density`, `dumpsys battery`, `dumpsys power` |
| `screenshot` | R | `serial?`, `max_side=1080`, `format="jpeg"`, `quality=70` | MCP image plus `{width, height, scale}` | `adb exec-out screencap -p`, Pillow resize |
| `ui_tree` | R | `serial?`, `mode="compact"`, `max_elements=200`, `include_offscreen=false` | `{package, screen, elements[], truncated}` | `adb exec-out uiautomator dump /dev/tty` then parse |
| `find_elements` | R | `text?`, `text_contains?`, `id?`, `desc?`, `clickable_only=false` | matching elements with refs | filter on a fresh snapshot |
| `tap` | I | one of: `x,y` / `nx,ny` / `ref` / `text` / `id` / `desc`; `index=0` | `{tapped, at:[x,y], matched?}` | `input tap x y` |
| `long_press` | I | same targets, `duration_ms=800` | same | `input swipe x y x y duration` |
| `swipe` | I | `x1,y1,x2,y2`, `duration_ms=300` | `{from, to}` | `input swipe` |
| `scroll` | I | `direction` up, down, left, right; `amount=0.6` (fraction of screen) | `{from, to}` | computes a swipe from screen size |
| `type_text` | I | `text`, `clear_first=false` | `{typed_length}` | escaped `input text` (see below) |
| `press_key` | I | `key` from the enum below | `{key}` | `input keyevent <code>` |
| `wait_for_element` | R | `text?`, `id?`, `desc?`, `gone=false`, `timeout_seconds=10`, `poll_ms=700` | element or `TIMEOUT` | repeated dumps |

### UI element shape (compact mode)

```json
{
  "ref": "e12",
  "text": "Sign in",
  "desc": "",
  "id": "com.example:id/login_button",
  "class": "Button",
  "bounds": [120, 1840, 960, 1960],
  "center": [540, 1900],
  "clickable": true,
  "enabled": true,
  "focused": false,
  "checked": null,
  "scrollable": false
}
```

Rules for the parser:
- Keep an element if it has text, a content description, or is clickable, scrollable or editable. Drop empty layout containers.
- `class` is the short class name without package.
- `ref` values are `e1`, `e2`, ... in reading order (top to bottom, left to right). They are valid until the next `ui_tree`, `find_elements` or `wait_for_element` call and for at most 60 seconds.
- Off-screen elements (bounds outside the screen) are removed unless `include_offscreen` is true.
- `mode="full"` adds `index`, `package`, `long_clickable`, `password`, `selected`, and keeps containers.
- Password fields show `text: ""` and `password: true`.

### Matching rules for `tap` and friends

1. `ref` uses the cached snapshot. Missing or expired cache gives `STALE_REF`.
2. `text` is an exact, case-sensitive match. For loose matching use `find_elements` first.
3. `id` matches the full resource id or its short form after `:id/`.
4. If several elements match, `index` chooses among them. The result always reports how many matched.
5. Zero matches returns `ELEMENT_NOT_FOUND` with up to five similar texts.

### Typing safely

`adb shell input text` is parsed by the device shell. Rules:
- Spaces become `%s`.
- The characters `& | ; < > ( ) $ ` \ " ' * ~ #` and newline must be escaped or the call is rejected by the validator.
- Non-ASCII characters are not supported by `input text`. In 0.1 the tool returns `INVALID_ARGUMENT` with a clear hint. A fallback through a clipboard or an input-method helper is a 0.2 decision recorded in `docs/DECISIONS.md`.
- `clear_first` selects all and deletes (`KEYCODE_MOVE_END`, then repeated `KEYCODE_DEL`, limited to 200).
- Maximum length from policy (`max_text_length`, default 2000). Long text is chunked.

### Key names for `press_key`

`home`(3) `back`(4) `enter`(66) `tab`(61) `delete`(67) `menu`(82) `search`(84) `app_switch`(187) `power`(26) `volume_up`(24) `volume_down`(25) `dpad_up`(19) `dpad_down`(20) `dpad_left`(21) `dpad_right`(22) `escape`(111). `power` is tier S.

## Phase 0.2 tools

| Tool | Tier | Parameters | Returns | ADB implementation |
|---|---|---|---|---|
| `current_app` | R | `serial?` | package and activity in the foreground | `dumpsys window` focus line |
| `list_apps` | R | `filter?`, `user_apps_only=true` | package names | `pm list packages -3` |
| `launch_app` | I | `package`, `activity?` | `{launched}` | `monkey -p pkg -c android.intent.category.LAUNCHER 1`, or `am start -n` |
| `stop_app` | I | `package` | `{stopped}` | `am force-stop` |
| `open_url` | I | `url` | `{opened}` | `am start -a android.intent.action.VIEW -d url` |
| `logcat` | R | `lines=200`, `level="W"`, `tag?`, `package?`, `contains?` | text, `truncated` | `logcat -d -v threadtime`, filtered on the host |
| `clear_logcat` | I | none | ok | `logcat -c` |
| `find_crashes` | R | `package?`, `lines=2000` | crash and ANR blocks | parse `FATAL EXCEPTION` and `ANR in` |
| `record_screen` | I | `action="start"` or `"stop"`, `max_seconds=60` | local file path on stop | `screenrecord` (device limit 180 s), then pull |

Notes:
- `logcat` output is untrusted data. Cap the size and strip control characters.
- `package` filtering uses `--pid` from `pidof`. If the app is not running, return an empty result with a hint.
- `record_screen` writes only inside the configured output folder.

## Phase 0.3 and later

| Tool | Tier | Notes |
|---|---|---|
| `install_app` | S | `apk_path` must be inside the allowed input folder. `adb install -r` |
| `uninstall_app` | S | `package`. Requires confirmation |
| `clear_app_data` | S | `package`. `pm clear`. Requires confirmation |
| `grant_permission` | S | `package`, `permission` from a known runtime list. `pm grant` |
| `push_file`, `pull_file` | S | Only inside the sandbox folder |
| `pair_wifi` | I | Android 11+ pairing helper, 0.4 |
| `connect_wifi` | I | `adb connect host:port`, host must be private network unless allowed, 0.4 |

## Phase 0.5 security tools (own or authorised apps only)

| Tool | Tier | Notes |
|---|---|---|
| `app_manifest_summary` | R | Parsed `dumpsys package`: version, SDK targets, permissions, flags |
| `list_exported_components` | R | Activities, services, receivers, providers that are exported, with permission guards |
| `check_debuggable_and_backup` | R | `debuggable`, `allowBackup`, cleartext traffic flag where visible |
| `inspect_app_storage` | S | Debuggable apps only, through `run-as`. Lists files and flags world-readable or plaintext secrets patterns |
| `proxy_setup_guide` | R | Returns the exact steps to route traffic to a local proxy (`settings put global http_proxy`) and states the limits: apps that do not trust user certificates need a debug network security config |
| `set_device_proxy`, `clear_device_proxy` | S | Changes the global proxy through settings |

Every security tool prints a responsible-use reminder in its description and is disabled unless `[security] enabled = true`.

## Never included

Raw shell execution, SMS or call tools, contact or message reading, passcode storage, anything that hides itself from the device owner.
