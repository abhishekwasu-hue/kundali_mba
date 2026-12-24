# Razorpay Android SDK (razorpay_flutter): its JavaScript bridge and reflective callbacks must survive R8.
-keepattributes *Annotation*, JavascriptInterface
-keep class com.razorpay.** { *; }
-dontwarn com.razorpay.**
-keepclasseswithmembers class * {
    public void onPayment*(...);
}
