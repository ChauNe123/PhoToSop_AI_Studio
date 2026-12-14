# Adobe Photoshop 2024 (`v25.x` / COM `v180`) ExtendScript & Action Manager Cookbook

> **Mục đích:** Kho snippet ExtendScript (ES3) + Action Manager (`executeAction` / `executeActionGet`) đã kiểm chứng chạy thực tế trên **Adobe Photoshop 2024 Local** qua Windows COM (`win32com` → `DoJavaScript`).
> **Quy tắc vận hành:** Tài liệu này chạy 100% ngầm trong bộ não AI (`knowledge_router.py`) để chống lỗi cú pháp `.jsx` và đảm bảo mọi thao tác đều Non-Destructive (Smart Object, Adjustment Layer, Clipping Mask, 1-step `suspendHistory`).

---

## 0. LUẬT CỨNG KHI VIẾT EXTENDSCRIPT TRÊN PHOTOSHOP 2024 (CHỐNG CRASH JSX)

1. **ExtendScript là ECMAScript 3 (ES3):**
   - **CẤM** dùng `let`, `const`, arrow function `=>`, template string `` `...` ``, `Object.keys`, `Array.prototype.map/filter/forEach`, `JSON.stringify/parse`.
   - **BẮT BUỘC** dùng `var`, `function() {}`, vòng lặp `for (var i = 0; i < arr.length; i++)`, và bộ serialize ES3 `__toJson()` khi trả dữ liệu về Python.
2. **Chặn hộp thoại làm treo COM:**
   - Luôn bọc script bằng:
     ```javascript
     var prevDialogs = app.displayDialogs;
     var prevUnits = app.preferences.rulerUnits;
     app.displayDialogs = DialogModes.NO;
     app.preferences.rulerUnits = Units.PIXELS;
     try { /* ... */ } finally {
         app.displayDialogs = prevDialogs;
         app.preferences.rulerUnits = prevUnits;
     }
     ```
3. **Tiếng Việt Unicode không vỡ dấu (`mojibake`):**
   - Truyền toàn bộ chuỗi từ Python qua `json.dumps(s, ensure_ascii=True)` để sinh escape `\uXXXX` (ES3 parse chính xác UTF-16 bất kể Windows codepage).
4. **Đường dẫn tệp trên Windows:**
   - Luôn chuyển `\` thành `/` khi tạo `new File("D:/PhoToSop_AI_Studio/...")`.
5. **Khởi chạy & gắn COM an toàn (tránh `/Automation -Embedding`):**
   - Không gọi `win32com.client.Dispatch("Photoshop.Application.180")` khi Photoshop chưa chạy vì COM sẽ bật tiến trình ẩn `/Automation -Embedding`. Luôn mở `Photoshop.exe` bình thường trước, chờ cửa sổ lớp `"Photoshop"` hiển thị, rồi mới gọi `Dispatch("Photoshop.Application.180")` (Photoshop 2024 là COM LocalServer32 đơn thể và không đăng ký ROT cho `GetActiveObject`).
6. **Helper TypeID chuẩn:**
   ```javascript
   function cTID(s) { return app.charIDToTypeID(s); }
   function sTID(s) { return app.stringIDToTypeID(s); }
   ```

---

## 1. BỌC TRỌN GÓI 1 PHÁT `Ctrl+Z` VỚI `suspendHistory()`

`doc.suspendHistory(historyName, codeString)` đánh giá `codeString` trong **global scope**, nên phải khai báo hàm runner ở global scope:

```javascript
__batchError = null;
__psStudioBatchRunner = function() {
    try {
        // Chuỗi nhiều lệnh Action Manager & DOM
    } catch (e) {
        __batchError = String(e.message);
    }
};
app.activeDocument.suspendHistory("AI: Ghép Poster & Chỉnh Màu", "__psStudioBatchRunner()");
if (__batchError !== null) { throw new Error(__batchError); }
```

---

## 2. CHỌN LAYER THEO ID & CHÈN SMART OBJECT

### 2.1. Chọn Layer chính xác bằng `layer.id` (miễn nhiễm trùng tên / nhóm lồng nhau)
```javascript
function selectLayerById(id) {
    var desc = new ActionDescriptor();
    var ref = new ActionReference();
    ref.putIdentifier(cTID("Lyr "), id);
    desc.putReference(cTID("null"), ref);
    desc.putBoolean(cTID("MkVs"), false);
    executeAction(cTID("slct"), desc, DialogModes.NO);
}
```

### 2.2. Place Embedded Smart Object (`Plc `)
```javascript
var desc = new ActionDescriptor();
desc.putPath(cTID("null"), new File("D:/path/to/cutout.png"));
desc.putEnumerated(cTID("FTcs"), cTID("QCSt"), cTID("Qcsa"));
var ofs = new ActionDescriptor();
ofs.putUnitDouble(cTID("Hrzn"), cTID("#Pxl"), 0.0);
ofs.putUnitDouble(cTID("Vrtc"), cTID("#Pxl"), 0.0);
desc.putObject(cTID("Ofst"), cTID("Ofst"), ofs);
executeAction(cTID("Plc "), desc, DialogModes.NO);
```

### 2.3. Place Linked Smart Object (`Plc ` + `Lnkd = true`)
```javascript
var desc = new ActionDescriptor();
desc.putPath(cTID("null"), new File("D:/path/to/asset.png"));
desc.putBoolean(cTID("Lnkd"), true);
desc.putEnumerated(cTID("FTcs"), cTID("QCSt"), cTID("Qcsa"));
executeAction(cTID("Plc "), desc, DialogModes.NO);
```

### 2.4. Convert Active Layer to Smart Object (`newPlacedLayer`)
```javascript
executeAction(sTID("newPlacedLayer"), undefined, DialogModes.NO);
```

---

## 3. ADJUSTMENT LAYERS & FILL LAYERS (100% NON-DESTRUCTIVE)

### 3.1. Solid Color Fill Layer (`contentLayer` / `solidColorLayer`)
```javascript
var desc = new ActionDescriptor();
var ref = new ActionReference();
ref.putClass(sTID("contentLayer"));
desc.putReference(cTID("null"), ref);
var lyrDesc = new ActionDescriptor();
var solid = new ActionDescriptor();
var rgb = new ActionDescriptor();
rgb.putDouble(cTID("Rd  "), 0);
rgb.putDouble(cTID("Grn "), 255);
rgb.putDouble(cTID("Bl  "), 118);
solid.putObject(cTID("Clr "), cTID("RGBC"), rgb);
lyrDesc.putObject(cTID("Type"), sTID("solidColorLayer"), solid);
desc.putObject(cTID("Usng"), sTID("contentLayer"), lyrDesc);
executeAction(cTID("Mk  "), desc, DialogModes.NO);
```

### 3.2. Curves Adjustment Layer (`Crvs`)
```javascript
var desc = new ActionDescriptor();
var ref = new ActionReference();
ref.putClass(cTID("AdjL"));
desc.putReference(cTID("null"), ref);

var adj = new ActionDescriptor();
var crvs = new ActionDescriptor();
crvs.putEnumerated(sTID("presetKind"), sTID("presetKindType"), sTID("presetKindCustom"));

var adjList = new ActionList();
var curve = new ActionDescriptor();
var chRef = new ActionReference();
chRef.putEnumerated(cTID("Chnl"), cTID("Chnl"), cTID("Cmps")); // Cmps | Rd   | Grn  | Bl  
curve.putReference(cTID("Chnl"), chRef);

var pts = new ActionList();
var p1 = new ActionDescriptor(); p1.putDouble(cTID("Hrzn"), 0);   p1.putDouble(cTID("Vrtc"), 0);   pts.putObject(cTID("Pnt "), p1);
var p2 = new ActionDescriptor(); p2.putDouble(cTID("Hrzn"), 128); p2.putDouble(cTID("Vrtc"), 145); pts.putObject(cTID("Pnt "), p2);
var p3 = new ActionDescriptor(); p3.putDouble(cTID("Hrzn"), 255); p3.putDouble(cTID("Vrtc"), 255); pts.putObject(cTID("Pnt "), p3);
curve.putList(cTID("Crv "), pts);

adjList.putObject(cTID("CrvA"), curve);
crvs.putList(cTID("Adjs"), adjList);
adj.putObject(cTID("Type"), cTID("Crvs"), crvs);
desc.putObject(cTID("Usng"), cTID("AdjL"), adj);
executeAction(cTID("Mk  "), desc, DialogModes.NO);
```

### 3.3. Levels Adjustment Layer (`Lvls`)
```javascript
var desc = new ActionDescriptor();
var ref = new ActionReference();
ref.putClass(cTID("AdjL"));
desc.putReference(cTID("null"), ref);
var adj = new ActionDescriptor();
var lvls = new ActionDescriptor();
lvls.putEnumerated(sTID("presetKind"), sTID("presetKindType"), sTID("presetKindCustom"));
var list = new ActionList();
var entry = new ActionDescriptor();
var chRef = new ActionReference();
chRef.putEnumerated(cTID("Chnl"), cTID("Chnl"), cTID("Cmps"));
entry.putReference(cTID("Chnl"), chRef);
var inp = new ActionList(); inp.putInteger(10); inp.putInteger(245);
entry.putList(cTID("Inpt"), inp);
entry.putDouble(cTID("Gmm "), 1.15);
list.putObject(cTID("LvlA"), entry);
lvls.putList(cTID("Adjs"), list);
adj.putObject(cTID("Type"), cTID("Lvls"), lvls);
desc.putObject(cTID("Usng"), cTID("AdjL"), adj);
executeAction(cTID("Mk  "), desc, DialogModes.NO);
```

### 3.4. Hue / Saturation Adjustment Layer (`HStr`)
```javascript
var desc = new ActionDescriptor();
var ref = new ActionReference();
ref.putClass(cTID("AdjL"));
desc.putReference(cTID("null"), ref);
var adj = new ActionDescriptor();
var hs = new ActionDescriptor();
hs.putEnumerated(sTID("presetKind"), sTID("presetKindType"), sTID("presetKindCustom"));
hs.putBoolean(cTID("Clrz"), false);
var list = new ActionList();
var entry = new ActionDescriptor();
entry.putInteger(cTID("H   "), 0);
entry.putInteger(cTID("Strt"), 15);
entry.putInteger(cTID("Lght"), -5);
list.putObject(cTID("Hst2"), entry);
hs.putList(cTID("Adjs"), list);
adj.putObject(cTID("Type"), cTID("HStr"), hs);
desc.putObject(cTID("Usng"), cTID("AdjL"), adj);
executeAction(cTID("Mk  "), desc, DialogModes.NO);
```

### 3.5. Color Balance Adjustment Layer (`ClrB`)
```javascript
var desc = new ActionDescriptor();
var ref = new ActionReference();
ref.putClass(cTID("AdjL"));
desc.putReference(cTID("null"), ref);
var adj = new ActionDescriptor();
var cb = new ActionDescriptor();
var sh = new ActionList(); sh.putInteger(-8); sh.putInteger(0); sh.putInteger(12);
var md = new ActionList(); md.putInteger(0);  md.putInteger(5); md.putInteger(-4);
var hl = new ActionList(); hl.putInteger(6);  hl.putInteger(2); hl.putInteger(-6);
cb.putList(cTID("ShdL"), sh);
cb.putList(cTID("MdtL"), md);
cb.putList(cTID("HghL"), hl);
cb.putBoolean(cTID("PrsL"), true);
adj.putObject(cTID("Type"), cTID("ClrB"), cb);
desc.putObject(cTID("Usng"), cTID("AdjL"), adj);
executeAction(cTID("Mk  "), desc, DialogModes.NO);
```

### 3.6. Selective Color Adjustment Layer (`SlcC`)
```javascript
var desc = new ActionDescriptor();
var ref = new ActionReference();
ref.putClass(cTID("AdjL"));
desc.putReference(cTID("null"), ref);
var adj = new ActionDescriptor();
var sc = new ActionDescriptor();
sc.putEnumerated(sTID("presetKind"), sTID("presetKindType"), sTID("presetKindCustom"));
sc.putEnumerated(cTID("Mthd"), cTID("CrcM"), cTID("Rltv")); // Rltv | Absl
var list = new ActionList();
var entry = new ActionDescriptor();
entry.putEnumerated(cTID("Clrs"), cTID("Clrs"), cTID("Ntrl")); // Rds , Ylws, Grns, Cyns, Bls , Mgnt, Whts, Ntrl, Blks
entry.putUnitDouble(cTID("Cyn "), cTID("#Prc"), 5.0);
entry.putUnitDouble(cTID("Mgnt"), cTID("#Prc"), 0.0);
entry.putUnitDouble(cTID("Ylw "), cTID("#Prc"), -5.0);
entry.putUnitDouble(cTID("Blck"), cTID("#Prc"), 4.0);
list.putObject(cTID("ClrC"), entry);
sc.putList(cTID("ClrC"), list);
adj.putObject(cTID("Type"), cTID("SlcC"), sc);
desc.putObject(cTID("Usng"), cTID("AdjL"), adj);
executeAction(cTID("Mk  "), desc, DialogModes.NO);
```

### 3.7. Gradient Map Adjustment Layer (`GdMp`)
- Tạo `AdjL` với `Type = GdMp`, bên trong đặt `Grad` (`Grdn`, `GrdF = CstS`, `Intr = 4096.0`) kèm danh sách color stops `Clrs` (`Clrt`) và transparency stops `Trns` (`TrnS`). Đã đóng gói sẵn trong `PS2024Bridge.create_gradient_map_adjustment()`.

---

## 4. CLIPPING MASK & LAYER MASK

### 4.1. Bật / Tắt Clipping Mask (`GrpL` / `Ungr`)
```javascript
var desc = new ActionDescriptor();
var ref = new ActionReference();
ref.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
desc.putReference(cTID("null"), ref);
executeAction(cTID("GrpL"), desc, DialogModes.NO); // Ungr để tắt
```

### 4.2. Thêm Layer Mask sống (`RvlA` = Reveal All / `HdAl` = Hide All)
```javascript
var desc = new ActionDescriptor();
desc.putClass(cTID("Nw  "), cTID("Chnl"));
var ref = new ActionReference();
ref.putEnumerated(cTID("Chnl"), cTID("Chnl"), cTID("Msk "));
desc.putReference(cTID("At  "), ref);
desc.putEnumerated(cTID("Usng"), cTID("UsrM"), cTID("RvlA"));
executeAction(cTID("Mk  "), desc, DialogModes.NO);
```

---

## 5. LAYER STYLES (`Lefx`: Drop Shadow, Stroke, Outer Glow) & BLEND IF

### 5.1. Drop Shadow (`DrSh`), Stroke (`FrFX`), Outer Glow (`OrGl`)
```javascript
var desc = new ActionDescriptor();
var ref = new ActionReference();
ref.putProperty(cTID("Prpr"), cTID("Lefx"));
ref.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
desc.putReference(cTID("null"), ref);
var fx = new ActionDescriptor();
fx.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100.0);

var ds = new ActionDescriptor();
ds.putBoolean(cTID("enab"), true);
ds.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Mltp"));
var clr = new ActionDescriptor();
clr.putDouble(cTID("Rd  "), 0); clr.putDouble(cTID("Grn "), 0); clr.putDouble(cTID("Bl  "), 0);
ds.putObject(cTID("Clr "), cTID("RGBC"), clr);
ds.putUnitDouble(cTID("Opct"), cTID("#Prc"), 65.0);
ds.putBoolean(cTID("uglg"), false);
ds.putUnitDouble(cTID("lagl"), cTID("#Ang"), 120.0);
ds.putUnitDouble(cTID("Dstn"), cTID("#Pxl"), 12.0);
ds.putUnitDouble(cTID("Ckmt"), cTID("#Pxl"), 0.0);
ds.putUnitDouble(cTID("blur"), cTID("#Pxl"), 18.0);
fx.putObject(cTID("DrSh"), cTID("DrSh"), ds);

desc.putObject(cTID("T   "), cTID("Lefx"), fx);
executeAction(cTID("setd"), desc, DialogModes.NO);
```

### 5.2. Blend If (Gray Channel)
```javascript
var desc = new ActionDescriptor();
var ref = new ActionReference();
ref.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
desc.putReference(cTID("null"), ref);
var lyrDesc = new ActionDescriptor();
var list = new ActionList();
var rng = new ActionDescriptor();
var chRef = new ActionReference();
chRef.putEnumerated(cTID("Chnl"), cTID("Chnl"), cTID("Gry "));
rng.putReference(cTID("Chnl"), chRef);
rng.putInteger(cTID("SrcB"), 0);   rng.putInteger(cTID("Srcl"), 40);
rng.putInteger(cTID("SrcW"), 255); rng.putInteger(cTID("Srcm"), 255);
rng.putInteger(cTID("DstB"), 0);   rng.putInteger(cTID("Dstl"), 0);
rng.putInteger(cTID("DstW"), 215); rng.putInteger(cTID("Dstt"), 255);
list.putObject(cTID("Blnd"), rng);
lyrDesc.putList(cTID("Blnd"), list);
desc.putObject(cTID("T   "), cTID("Lyr "), lyrDesc);
executeAction(cTID("setd"), desc, DialogModes.NO);
```

---

## 6. SMART FILTERS & SELECT SUBJECT

### 6.1. Gaussian Blur (tự động là Smart Filter trên Smart Object)
```javascript
var desc = new ActionDescriptor();
desc.putUnitDouble(cTID("Rds "), cTID("#Pxl"), 8.0);
executeAction(cTID("GsnB"), desc, DialogModes.NO);
```

### 6.2. Camera Raw Filter (`Adobe Camera Raw Filter`)
```javascript
var desc = new ActionDescriptor();
desc.putInteger(cTID("Cr12"), 12); // Contrast
desc.putInteger(cTID("Cl12"), 15); // Clarity
desc.putInteger(cTID("Vibr"), 10); // Vibrance
executeAction(sTID("Adobe Camera Raw Filter"), desc, DialogModes.NO);
```

### 6.3. Select Subject (`autoCutout`)
```javascript
var desc = new ActionDescriptor();
desc.putBoolean(sTID("sampleAllLayers"), false);
executeAction(sTID("autoCutout"), desc, DialogModes.NO);
```

---

## 7. EDITABLE VIETNAMESE TYPE LAYER

```javascript
var lyr = targetGroup.artLayers.add();
lyr.kind = LayerKind.TEXT;
lyr.name = "Headline";
var ti = lyr.textItem;
ti.contents = "PH\u00d3 T\u1ed0 S\u1ed0P AI STUDIO"; // Luôn escape \uXXXX từ Python
ti.position = [UnitValue(540, "px"), UnitValue(220, "px")];
ti.size = UnitValue(64, "px");
ti.font = "Arial-BoldMT"; // Hoặc PostScript name của font brand (VD: FZPoppins-Bold)
ti.justification = Justification.CENTER;
var col = new SolidColor();
col.rgb.red = 255; col.rgb.green = 255; col.rgb.blue = 255;
ti.color = col;
```

---

## 8. SAVE PSD (`asCopy` CHO AUTO-SAVE) & EXPORT PNG

### 8.1. Lưu PSD chính vs Lưu bản sao Auto-Save (`asCopy = true` không cướp đường dẫn file đang mở!)
```javascript
var opts = new PhotoshopSaveOptions();
opts.layers = true;
opts.embedColorProfile = true;
opts.maximizeCompatibility = true;
// asCopy = false -> lưu đè file chính; asCopy = true -> lưu vào autosave/ hoặc snapshots/
app.activeDocument.saveAs(new File("D:/path/auto_20261209_1100.psd"), opts, true, Extension.LOWERCASE);
```

### 8.2. Xuất PNG nhanh
```javascript
var pngOpts = new PNGSaveOptions();
pngOpts.compression = 6;
pngOpts.interlaced = false;
app.activeDocument.saveAs(new File("D:/path/preview.png"), pngOpts, true, Extension.LOWERCASE);
```

---

## 9. ĐỌC CÔNG CỤ ĐANG CHỌN (`currentTool`) & TRẠNG THÁI LAYER (`executeActionGet`)

```javascript
// Đọc tool hiện tại (phục vụ Tutorial Auto-Check)
var ref = new ActionReference();
ref.putProperty(cTID("Prpr"), sTID("tool"));
ref.putEnumerated(cTID("capp"), cTID("Ordn"), cTID("Trgt"));
var toolId = typeIDToStringID(executeActionGet(ref).getEnumerationType(sTID("tool")));

// Đọc cờ Mask / Smart Object / Layer Effects của 1 Layer theo id
var lRef = new ActionReference();
lRef.putIdentifier(cTID("Lyr "), layerId);
var d = executeActionGet(lRef);
var hasMask = d.hasKey(sTID("hasUserMask")) ? d.getBoolean(sTID("hasUserMask")) : false;
var isSmart = d.hasKey(sTID("smartObject"));
var hasEffects = d.hasKey(cTID("Lefx"));
```
