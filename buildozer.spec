[app]
title = STARCORE
package.name = starcore
package.domain = org.starcore

source.dir = android_app
source.include_exts = py,png,jpg,kv

version = 0.1

requirements = python3,kivy,charset-normalizer==2.1.1,certifi,plyer

orientation = portrait
fullscreen = 0
p4a.branch = develop


android.build_tools_version = 35.0.0
android.permissions = INTERNET,CAMERA
android.api = 35
android.minapi = 24
android.ndk_api = 24
android.archs = arm64-v8a
android.accept_sdk_license = True
[buildozer]
log_level = 2
warn_on_root = 1

