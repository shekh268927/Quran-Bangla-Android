import os

files = {
    "settings.gradle.kts": """pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}
rootProject.name = "QuranBangla"
include(":app")
""",
    "build.gradle.kts": """plugins {
    id("com.android.application") version "8.5.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false
}
""",
    "gradle.properties": """org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
kotlin.code.style=official
""",
    ".github/workflows/build_apk.yml": """name: Build Quran Bangla APK
on:
  push:
    branches: [ main ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          java-version: '17'
          distribution: 'temurin'
      - uses: gradle/actions/setup-gradle@v3
        with:
          gradle-version: '8.7'
      - name: Build Debug APK
        run: gradle assembleDebug
      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: Quran-Bangla-Debug-APK
          path: app/build/outputs/apk/debug/app-debug.apk
""",
    "app/build.gradle.kts": """plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.quran.bangla"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.quran.bangla"
        minSdk = 24
        targetSdk = 34
        versionCode = 1
        versionName = "1.0.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("com.google.android.material:material:1.12.0")
    implementation("androidx.webkit:webkit:1.11.0")
    implementation("androidx.core:core-splashscreen:1.0.1")
}
""",
    "app/src/main/AndroidManifest.xml": """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
    <application
        android:allowBackup="true"
        android:icon="@mipmap/ic_launcher"
        android:roundIcon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:supportsRtl="true"
        android:theme="@style/Theme.QuranBangla.Splash">
        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
""",
    "app/src/main/res/values/strings.xml": """<resources>
    <string name="app_name">কুরআন • Quran</string>
</resources>
""",
    "app/src/main/res/values/themes.xml": """<resources>
    <style name="Theme.QuranBangla" parent="Theme.MaterialComponents.DayNight.NoActionBar">
        <item name="colorPrimary">#065F46</item>
        <item name="colorPrimaryVariant">#044E3A</item>
        <item name="colorSecondary">#D4AF37</item>
        <item name="android:statusBarColor">#065F46</item>
        <item name="android:navigationBarColor">#065F46</item>
    </style>
    <style name="Theme.QuranBangla.Splash" parent="Theme.SplashScreen">
        <item name="windowSplashScreenBackground">#065F46</item>
        <item name="windowSplashScreenAnimatedIcon">@drawable/ic_launcher_foreground</item>
        <item name="postSplashScreenTheme">@style/Theme.QuranBangla</item>
    </style>
</resources>
""",
    "app/src/main/res/drawable/ic_launcher_background.xml": """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#065F46" android:pathData="M0,0h108v108h-108z" />
    <path android:strokeColor="#D4AF37" android:strokeWidth="1.2" android:strokeAlpha="0.35"
        android:pathData="M54,10 L98,54 L54,98 L10,54 Z" />
</vector>
""",
    "app/src/main/res/drawable/ic_launcher_foreground.xml": """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:strokeColor="#D4AF37" android:strokeWidth="2.5" android:fillColor="#044E3A"
        android:pathData="M54,22 L65,33 L80,33 L80,48 L91,59 L80,70 L80,85 L65,85 L54,96 L43,85 L28,85 L28,70 L17,59 L28,48 L28,33 L43,33 Z" />
    <path android:fillColor="#FAF6EE" android:strokeColor="#D4AF37" android:strokeWidth="1.8"
        android:pathData="M54,44 C46,40 36,41 30,45 L30,72 C36,68 46,67 54,71 Z" />
    <path android:fillColor="#FAF6EE" android:strokeColor="#D4AF37" android:strokeWidth="1.8"
        android:pathData="M54,44 C62,40 72,41 78,45 L78,72 C72,68 62,67 54,71 Z" />
    <path android:strokeColor="#D4AF37" android:strokeWidth="2"
        android:pathData="M54,44 L54,72 M54,32 L56,36 L60,36 L57,38 L58,42 L54,40 L50,42 L51,38 L48,36 L52,36 Z" />
</vector>
""",
    "app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml": """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
"""
}

for path, content in files.items():
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
print("Base Gradle, Manifest, Icons & GitHub Workflow created successfully!")
