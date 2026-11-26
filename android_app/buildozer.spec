[app]

title = STARCORE AI

package.name = starcoreai
package.domain = org.starcore

source.dir = .
source.include_exts = py,png,jpg,kv

version = 0.1

requirements = python3,kivy

orientation = portrait

fullscreen = 0

android.permissions = INTERNET
p4a.branch = develop
android.ndk_api = 24
android.api = 35
android.minapi = 24

android.archs = arm64-v8a

[buildozer]

log_level = 2
warn_on_root = 1
