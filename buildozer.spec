[app]
title = Field Visit
package.name = fieldvisit
package.domain = org.fieldvisit
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,ttf
version = 1.0
requirements = python3,https://github.com/kivy/kivy/archive/89d5dcd9837f1ffb63d53a58255a11625058ba1a.zip,plyer,openpyxl,android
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
