[app]
title = Field Visit
package.name = fieldvisit
package.domain = org.fieldvisit
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,ttf
version = 1.0
requirements = python3,https://github.com/kivy/kivy/archive/5a1b27d7d3bdee6cedb55440bfae9c4e66fb3c68.zip,plyer,openpyxl,android
orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1

[android]
android.api = 33
android.minapi = 26
android.ndk = 25b
android.ndk_api = 26
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.skip_update = True
android.permissions = ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES,CAMERA
p4a.branch = stable
