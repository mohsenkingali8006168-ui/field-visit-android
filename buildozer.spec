[app]
title = Field Visit
package.name = fieldvisit
package.domain = org.fieldvisit
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas
version = 1.2
requirements = python3,kivy
orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1

[android]
android.api = 30
android.minapi = 26
android.archs = arm64-v8a
android.accept_sdk_license = True
android.skip_update = True
