Scriptname JsonUtil Hidden
; COMPILE-ONLY STUB. Never install or compile this file.
; It only tells the compiler which functions exist in the real mod.
Bool Function Load(String FileName) global native
Bool Function Save(String FileName, Bool minify = false) global native
Bool Function Unload(String FileName, Bool saveChanges = true, Bool minify = false) global native
Bool Function JsonExists(String FileName) global native
Function ClearAll(String FileName) global native
Int Function SetIntValue(String FileName, String KeyName, Int value) global native
Float Function SetFloatValue(String FileName, String KeyName, Float value) global native
String Function SetStringValue(String FileName, String KeyName, String value) global native
Int Function GetIntValue(String FileName, String KeyName, Int missing = 0) global native
Float Function GetFloatValue(String FileName, String KeyName, Float missing = 0.0) global native
String Function GetStringValue(String FileName, String KeyName, String missing = "") global native
