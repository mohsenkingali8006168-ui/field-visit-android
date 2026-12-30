[app]
title = سامانه ثبت بازدید میدانی
package.name = fieldvisit
package.domain = org.fieldvisit
source.dir = .
source.include_exts = py,png,jpg,jpeg,webp,kv,atlas,ttf,otf
version = 1.3
requirements = python3,kivy==2.3.0,plyer
orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1

[android]
android.api = 33
android.minapi = 26
android.archs = arm64-v8a
android.permissions = INTERNET,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION
android.accept_sdk_license = True
android.enable_androidx = True
android.private_storage = True
android.allow_backup = True
