import java.util.Base64

plugins {
    id("com.android.application")
    // The Flutter Gradle Plugin must be applied after the Android and Kotlin Gradle plugins.
    id("dev.flutter.flutter-gradle-plugin")
}

// The public app ID comes from app/identity.json. The namespace is only the Kotlin code package.
val identity = groovy.json.JsonSlurper().parse(file("../../identity.json")) as Map<*, *>

// --dart-define=ALLOW_SERVER_SETUP=true makes a test build: its own application ID, and never a bundle for Play.
val serverSetup = (project.findProperty("dart-defines") as String?).orEmpty()
    .split(",")
    .filter { it.isNotEmpty() }
    .any { String(Base64.getDecoder().decode(it)) == "ALLOW_SERVER_SETUP=true" }

gradle.taskGraph.whenReady {
    if (serverSetup && allTasks.any { it.path == "${project.path}:bundleRelease" }) {
        throw GradleException("ALLOW_SERVER_SETUP=true is for test APKs only: it must not be in a release bundle")
    }
}

android {
    namespace = "com.kundliapp.kundli"
    compileSdk = flutter.compileSdkVersion
    ndkVersion = flutter.ndkVersion

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    defaultConfig {
        // Placeholder until the owner decides, before the first Play Store upload (docs/OPEN_QUESTIONS.md)
        applicationId = identity["application_id"] as String
        if (serverSetup) applicationIdSuffix = ".test"
        // You can update the following values to match your application needs.
        // For more information, see: https://flutter.dev/to/review-gradle-config.
        minSdk = flutter.minSdkVersion
        targetSdk = flutter.targetSdkVersion
        // Uses the version code from pubspec.yaml. When using split APKs, 1000 * ABI_VERSION
        // is added automatically by Flutter. (https://developer.android.com/studio/build/configure-apk-splits#configure-APK-versions)
        // You can force using the value of versionCode by specifying the `-P force-version-code-ignoring-abi=true`
        // flag during build.
        versionCode = flutter.versionCode
        versionName = flutter.versionName
    }

    // Release signing comes from the environment (.env); nothing about the key is committed.
    val keystore = System.getenv("ANDROID_KEYSTORE_PATH").orEmpty()
    signingConfigs {
        if (keystore.isNotEmpty()) {
            create("release") {
                storeFile = file(keystore)
                storePassword = System.getenv("ANDROID_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("ANDROID_KEY_ALIAS")
                keyPassword = System.getenv("ANDROID_KEY_PASSWORD")
            }
        }
    }

    buildTypes {
        release {
            // without a keystore the build is signed with the debug key and cannot be uploaded to Play
            signingConfig = signingConfigs.getByName(if (keystore.isNotEmpty()) "release" else "debug")
        }
    }
}

kotlin {
    compilerOptions {
        jvmTarget = org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17
    }
}

// razorpay_flutter asks for "1.6.+", which asks for "latest.integration": the reviewed SDK is pinned, so a build never
// picks up another one by itself
configurations.all {
    resolutionStrategy.force(
        "com.razorpay:checkout:1.6.41",
        "com.razorpay:standard-core:1.7.24",
        "com.razorpay:core:1.0.24",
    )
}

flutter {
    source = "../.."
}
