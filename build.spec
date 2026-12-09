[app]
title = Rabbit JSON Calc
package.name = rabbitjsoncalc
package.domain = org.rabbit
source.dir = .
source.include_exts = py,png,jpg,kv,json,atlas
version = 0.1
requirements = python3,kivy
orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 33
android.minapi = 21
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1

