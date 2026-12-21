[app]

title = STARCORE AI

package.name = starcoreai
package.domain = org.starcore

source.dir = .
source.include_exts = py,png,jpg,kv

version = 0.1

requirements = python3,kivy,certifi

orientation = portrait

fullscreen = 0

android.permissions = INTERNET
android.ndk_api = 24
android.api = 35
android.minapi = 24
android.skip_update = True
android.accept_sdk_license = True

android.archs = arm64-v8a

p4a.branch = develop 

[buildozer]

log_level = 2
warn_on_root = 1
