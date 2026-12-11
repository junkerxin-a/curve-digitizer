/* Curve Digitizer V2 · Apple Graphite Precision Frontend Controller */

(() => {
  const UI_COPY = {
    zh: {
      langBtn: "EN",
      openBtn: "打开图纸",
      pasteBtn: "粘贴",
      matLbl: "底色",
      previewBtn: (n) => `数据预览 · ${n} 点`,
      previewBtnEmpty: "数据预览",
      noDoc: "未打开图纸",
      rail: ["标定", "提取", "校正", "导出"],
      fit: "适应",
      pan: "平移",
      loupeOn: "✓ 4x 放大镜",
      loupeOff: "4x 放大镜",
      loupeTitle: "4x 放大镜 · 十字落点",
      previewTitle: "数据预览",
      previewCount: (n) => `${n} 点`,
      previewWaiting: "待提取",
      previewEmptyTable: "尚未提取曲线\n完成 02 自动提取后显示",
      sample: "抽看",
      sigfigs: (d = 12) => `${d} 位有效数字`,
      exitMode: "退出模式 Esc",
      sumTitle: "工作流总览",
      sumNames: ["01 标定", "02 提取", "03 校正", "04 导出"],
      wTitle: "打开曲线图纸或 PDF 开始数字化",
      wSub: "零云端上传 · 离线高精度提取 · 支持 CSV 与 Ansys Maxwell TAB 导出",
      wOpen: "打开图片 / PDF...",
      wPaste: "从剪贴板粘贴 (Ctrl+V)",
      wSample: "载入内置示例图（B-H 磁化曲线）",
      wRecent: "最近打开",
      wSteps: ["01 框选坐标区", "02 引导点提取", "03 校正裁剪 (可选)", "04 导出数据"],
      themeToLight: "切换亮色界面（Apple 银灰浅色）",
      themeToDark: "切换暗色界面（Apple 石墨深色）",
      matTips: { graphite: "画布底色：石墨灰", mid: "画布底色：中性灰", light: "画布底色：浅灰纸面" },
      railTips: ["01 坐标标定", "02 曲线提取", "03 校正与裁剪（可选）", "04 数据导出"],
      closeDocTip: "关闭当前图纸并返回欢迎页",
      confirmCloseDoc: "关闭当前图纸将清空未导出的标定与曲线，是否继续？",
      prereqNoDoc: "未打开图纸 · 可先预设参数",
      prereqNoDocBtn: "打开图纸",
      prereqNoRoi: "需先完成 01 坐标标定",
      prereqNoRoiBtn: "前往标定",
      prevCopy: "复制",
      prevCopyTip: "复制数据表到剪贴板（可直接粘贴到 Excel / Origin）",
      needDocTip: "请先打开图片或 PDF",
      needRoiTip: "请先在 01 步标定绘图区",
      needTraceTip: "请先在 02 步完成曲线提取",
      // Step 01
      s1Title: "坐标标定",
      s1Done: "✓ 已标定",
      s1Todo: "未标定",
      s1Sub: "依次点选绘图区左下角与右上角，填写对应物理量刻度",
      s1Btn: "选择绘图区",
      s1BtnRedo: "重新框选绘图区",
      s1X1: "X · 左下角 (Min)",
      s1Y1: "Y · 左下角 (Min)",
      s1X2: "X · 右上角 (Max)",
      s1Y2: "Y · 右上角 (Max)",
      s1LogX: "X 轴对数坐标 (Log10)",
      s1LogY: "Y 轴对数坐标 (Log10)",
      s1Next: "进入 02 曲线提取 →",
      // Step 02
      s2Title: "曲线提取",
      s2Pill: (n, dirty) => `引导点 ${n}${dirty ? " *" : ""}`,
      s2Sub: "点击曲线放置绿色引导点，单点压网格交点也可智能延续",
      s2Add: "添加引导点",
      s2Run: "自动提取",
      s2Opt1: "黑 / 灰曲线模式",
      s2Opt2: "自动平滑（保形限幅）",
      s2Opt3: "仅在首末引导点间提取",
      s2Param: "追踪参数",
      s2Tol: "颜色容差",
      s2Win: "搜索窗口",
      s2Undo: "撤销引导点",
      s2Clr: "清空引导点",
      s2RefineOpt: "03 校正(可选)",
      s2Next: "直接导出 →",
      // Step 03
      s3Title: "校正裁剪",
      s3Pill: (n) => (n > 0 ? `校正点 ${n}` : "可选步骤"),
      s3Sub: "可选：红线已贴合可直接去 04 导出；有局部偏差或虚线放黄色锚点，首尾越界再裁剪",
      s3TrimLbl: "首尾 X 裁剪（可选，留空不裁）",
      s3TrimPhLo: "起点 X",
      s3TrimPhHi: "终点 X",
      s3TrimTagLo: "◀ 起点",
      s3TrimTagHi: "终点 ▶",
      s3TrimBtn: "画布拖拽裁剪",
      s3TrimReset: "重置裁剪",
      s3AncHead: "局部锚点校正（常用）",
      s3Enable: "启用",
      s3Add: "添加校正点",
      s3Undo: "撤销",
      s3Clr: "清空校正",
      s3Del: "删除选中点",
      s3MethLbl: "插值方式",
      s3Smooth: "平滑 (保形)",
      s3Linear: "线性",
      s3RadLbl: "过渡范围",
      s3Next: "进入 04 数据导出 →",
      // Step 04
      s4Title: "数据导出",
      s4Pill: (n) => `${n} 点`,
      s4Sub: "按物理轴等距重采样，导出高精度数据表或校验叠加图",
      s4Npts: "输出采样点数 (2 – 10000)",
      s4Csv: "导出 CSV 数据表（UTF-8）",
      s4Tab: "导出 Ansys Maxwell TAB",
      s4Copy: "复制 Excel 数据",
      s4Png: "叠加图 PNG",
      s4CheckOk: "导出前校验通过",
      s4CheckNeed: "请先完成 01 标定与 02 提取",
      s4CheckLines: (pc) =>
        `✓ 区间：X [${pc.x_min}, ${pc.x_max}] · Y [${pc.y_min}, ${pc.y_max}]\n✓ 点数：${pc.count} 点 · 有限值单调校验通过\n✓ 精度：${pc.sig_figs || 12} 位有效数字（与右侧预览一致）`,
      // Modals
      pdfTitle: "选择 PDF 页码",
      pdfBody: (name, n) => `文件「${name}」共有 ${n} 页，请输入需要导入的页码（1 – ${n}）：`,
      confirmTitle: "确认操作",
      confirmCancel: "取消",
      confirmOk: "确认",
      close: "关闭",
      confirmClearSeeds: "清空所有绿色引导点？",
      confirmClearManual: "清空所有黄色校正锚点？",
      confirmRedoRoi: "重新框选绘图区将清空当前已提取的曲线与校正点，是否继续？",
      helpTitle: "使用指南 · Curve Digitizer",
      helpBody:
        "1. 坐标标定：点选绘图区左下角与右上角，填写 X/Y 刻度并选择线性或对数。\n" +
        "2. 曲线提取：在目标曲线上点击 1 个或多个绿色引导点，点击「自动提取」。彩色曲线请关闭「黑/灰曲线模式」；单点压在网格交点也可智能延续切线。\n" +
        "3. 校正裁剪：如需截断首尾越界段，可输入首尾 X 或点「画布拖拽裁剪」拖动青色竖线；局部偏差可放黄色菱形锚点拖拽微调。\n" +
        "4. 数据导出：支持 UTF-8 CSV、Ansys Maxwell TAB 与校验叠加图 PNG。\n\n" +
        "快捷键：Ctrl+O 打开 · Ctrl+V 粘贴 · 滚轮缩放 · 右键/中键/空格拖拽平移 · Ctrl+Z 撤销 · Delete 删除选中点 · Esc 退出当前工具。",
      sumUncal: "未标定",
      sumOptional: "可选",
      sumUntrim: "未裁剪",
      sumTrimmed: (a, b) => `X ${a || "—"}–${b || "—"}`,
      sumGuides: (g, pts) => (pts ? `${g} 点 · ${pts} 列` : `引导点 ${g}`),
      sumAnchors: (a) => `${a} 锚点`,
      dropBadType: "不支持的文件格式，请拖入 PNG、JPG、BMP、TIFF 或 PDF 文件",
      dropTooLarge: "拖入文件超过 80 MB，请使用「打开图纸 (Ctrl+O)」从本地磁盘直接打开",
    },
    en: {
      langBtn: "中文",
      openBtn: "Open File",
      pasteBtn: "Paste",
      matLbl: "Mat",
      previewBtn: (n) => `Preview · ${n} pts`,
      previewBtnEmpty: "Data Preview",
      noDoc: "No file loaded",
      rail: ["Calib", "Trace", "Refine", "Export"],
      fit: "Fit",
      pan: "Pan",
      loupeOn: "✓ 4x Loupe",
      loupeOff: "4x Loupe",
      loupeTitle: "4x Loupe · Crosshair",
      previewTitle: "Data Preview",
      previewCount: (n) => `${n} pts`,
      previewWaiting: "Pending",
      previewEmptyTable: "No curve traced yet\nRun 02 Auto Trace to populate",
      sample: "Show",
      sigfigs: (d = 12) => `${d} sig. figs`,
      exitMode: "Done (Esc)",
      sumTitle: "Workflow Overview",
      sumNames: ["01 Calib", "02 Trace", "03 Refine", "04 Export"],
      wTitle: "Open a Plot Image or PDF to Digitize",
      wSub: "100% Offline · Sub-pixel Precision · Export to CSV & Ansys Maxwell TAB",
      wOpen: "Open Image / PDF...",
      wPaste: "Paste from Clipboard (Ctrl+V)",
      wSample: "Try Built-in Sample Plot (B-H Curve)",
      wRecent: "Recent Files",
      wSteps: ["01 Calibrate Axes", "02 Trace Curve", "03 Refine (Optional)", "04 Export Data"],
      themeToLight: "Switch to Light Mode (Apple Silver)",
      themeToDark: "Switch to Dark Mode (Apple Graphite)",
      matTips: { graphite: "Canvas Mat: Graphite", mid: "Canvas Mat: Neutral Gray", light: "Canvas Mat: Light Paper" },
      railTips: ["01 Calibrate Axes", "02 Trace Curve", "03 Refine & Trim (Optional)", "04 Export Data"],
      closeDocTip: "Close current plot and return to Welcome",
      confirmCloseDoc: "Closing the current plot clears unsaved calibration and curve. Continue?",
      prereqNoDoc: "No file open · browse or preset options",
      prereqNoDocBtn: "Open File",
      prereqNoRoi: "Complete 01 Calibrate Axes first",
      prereqNoRoiBtn: "Go to 01",
      prevCopy: "Copy",
      prevCopyTip: "Copy table to clipboard (paste directly into Excel / Origin)",
      needDocTip: "Open an image or PDF first",
      needRoiTip: "Calibrate the plot area in Step 01 first",
      needTraceTip: "Run Auto Trace in Step 02 first",
      s1Title: "Calibrate Axes",
      s1Done: "✓ Ready",
      s1Todo: "Pending",
      s1Sub: "Click bottom-left and top-right plot corners, then enter axis limits",
      s1Btn: "Select Plot Area",
      s1BtnRedo: "Reselect Plot Area",
      s1X1: "X · Bottom-Left",
      s1Y1: "Y · Bottom-Left",
      s1X2: "X · Top-Right",
      s1Y2: "Y · Top-Right",
      s1LogX: "Logarithmic X Axis (Log10)",
      s1LogY: "Logarithmic Y Axis (Log10)",
      s1Next: "Next: 02 Trace Curve →",
      s2Title: "Trace Curve",
      s2Pill: (n, dirty) => `${n} Guide${n === 1 ? "" : "s"}${dirty ? " *" : ""}`,
      s2Sub: "Click along the target curve to place guides; C1 tangent handles grid crossings",
      s2Add: "Add Guides",
      s2Run: "Auto Trace",
      s2Opt1: "Dark / Gray Curve Mode",
      s2Opt2: "Auto Smooth (Bounded)",
      s2Opt3: "Bound Between Outer Guides",
      s2Param: "TRACING PARAMETERS",
      s2Tol: "Color Tolerance",
      s2Win: "Search Window",
      s2Undo: "Undo Guide",
      s2Clr: "Clear Guides",
      s2RefineOpt: "03 Refine",
      s2Next: "04 Export →",
      s3Title: "Refine & Trim",
      s3Pill: (n) => (n > 0 ? `${n} Anchor${n === 1 ? "" : "s"}` : "Optional"),
      s3Sub: "Optional: go straight to 04 Export if accurate; place yellow anchors or trim X ends",
      s3TrimLbl: "Trim X Range (Optional)",
      s3TrimPhLo: "Start X",
      s3TrimPhHi: "End X",
      s3TrimTagLo: "◀ Start",
      s3TrimTagHi: "End ▶",
      s3TrimBtn: "Trim on Canvas",
      s3TrimReset: "Reset Trim",
      s3AncHead: "LOCAL ANCHORS",
      s3Enable: "Enable",
      s3Add: "Add Anchors",
      s3Undo: "Undo",
      s3Clr: "Clear Anchors",
      s3Del: "Delete Selected",
      s3MethLbl: "Interpolation",
      s3Smooth: "Smooth",
      s3Linear: "Linear",
      s3RadLbl: "Blend Radius",
      s3Next: "Next: 04 Export Data →",
      s4Title: "Export Data",
      s4Pill: (n) => `${n} pts`,
      s4Sub: "Resample along physical axis to CSV, Maxwell TAB, or overlay PNG",
      s4Npts: "Output Sample Points (2 – 10000)",
      s4Csv: "Export CSV Table (UTF-8)",
      s4Tab: "Export Ansys Maxwell TAB",
      s4Copy: "Copy for Excel",
      s4Png: "Overlay PNG",
      s4CheckOk: "Pre-Export Checks Passed",
      s4CheckNeed: "Finish 01 Calibrate and 02 Trace first",
      s4CheckLines: (pc) =>
        `✓ Range: X [${pc.x_min}, ${pc.x_max}] · Y [${pc.y_min}, ${pc.y_max}]\n✓ Count: ${pc.count} pts · Strictly finite & sorted\n✓ Precision: ${pc.sig_figs || 12} sig. figs (matches preview)`,
      pdfTitle: "Select PDF Page",
      pdfBody: (name, n) => `"${name}" has ${n} pages. Enter a page number (1 – ${n}):`,
      confirmTitle: "Confirm Action",
      confirmCancel: "Cancel",
      confirmOk: "Confirm",
      close: "Close",
      confirmClearSeeds: "Clear all green guide points?",
      confirmClearManual: "Clear all yellow correction anchors?",
      confirmRedoRoi: "Reselecting the plot area will clear the current trace and anchors. Continue?",
      helpTitle: "Quick Guide · Curve Digitizer",
      helpBody:
        "1. Calibrate: Click bottom-left and top-right plot corners and enter X/Y axis limits (linear or Log10).\n" +
        "2. Trace: Click 1 or more green guides on the target curve and run Auto Trace. Turn off Dark/Gray Mode for colored curves; C1 tangent continuity handles grid crossings.\n" +
        "3. Refine & Trim: Enter Trim X bounds or drag teal lines on the canvas to cut overshoot; drag yellow diamond anchors for smooth local edits.\n" +
        "4. Export: Save UTF-8 CSV, Ansys Maxwell TAB, or Overlay PNG.\n\n" +
        "Shortcuts: Ctrl+O Open · Ctrl+V Paste · Wheel Zoom · Right/Middle/Space Drag Pan · Ctrl+Z Undo · Delete Remove Selected · Esc Exit Tool.",
      sumUncal: "Pending",
      sumOptional: "Optional",
      sumUntrim: "Full span",
      sumTrimmed: (a, b) => `X ${a || "—"}–${b || "—"}`,
      sumGuides: (g, pts) => (pts ? `${g}g · ${pts} pts` : `${g} ${g === 1 ? "guide" : "guides"}`),
      sumAnchors: (a) => `${a} ${a === 1 ? "anchor" : "anchors"}`,
      dropBadType: "Unsupported file type. Drop a PNG, JPG, BMP, TIFF, or PDF file.",
      dropTooLarge: "File exceeds 80 MB for drag-and-drop. Use Open File (Ctrl+O) instead.",
    },
  };

  const SUN_SVG = `<svg width="17" height="17" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="10" cy="10" r="3.6" fill="currentColor" fill-opacity="0.18"/><path d="M10 2.2v2.1M10 15.7v2.1M2.2 10h2.1M15.7 10h2.1M4.5 4.5l1.5 1.5M14 14l1.5 1.5M15.5 4.5L14 6M6 14l-1.5 1.5"/></svg>`;
  const MOON_SVG = `<svg width="17" height="17" viewBox="0 0 20 20" fill="currentColor" fill-opacity="0.16" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M16.4 12.6A6.8 6.8 0 0 1 7.4 3.6a6.8 6.8 0 1 0 9 9Z"/></svg>`;

  let S = null;
  let loadedImg = null;
  let loadedImgVersion = -1;
  let decodingImgVersion = -1;
  let imageDecodeSeq = 0;
  let imageReady = false;
  let renderedStepKey = "";
  let prevCalibrated = false;
  let emptyPreviewOpen = false;
  let activeModalCancel = null;
  let modalFocusTimer = null;
  let modalSeq = 0;
  let dropImportSeq = 0;
  let pendingControlVersion = 0;
  const dirtyControlFields = new Map(); // elementId -> { version, kind: 'value'|'checked', val }

  // Viewport transform (CSS pixels)
  const view = {
    fit: true,
    scale: 1,
    ox: 0,
    oy: 0,
    loupeEnabled: true,
    hoverImg: null,
    hoverCanvas: null,
    selected: null, // { kind: 'seed' | 'manual', index: number }
    drag: null, // { type: 'pan'|'seed'|'manual'|'trim', ... }
    spaceDown: false,
    dragThrottleTimer: null,
  };

  const $ = (id) => document.getElementById(id);
  const canvas = $("main-canvas");
  const ctx = canvas.getContext("2d");
  const loupeCard = $("loupe-card");
  const loupeCanvas = $("loupe-canvas");
  const lctx = loupeCanvas.getContext("2d");
  const stageEl = $("canvas-stage");

  function copy() {
    return UI_COPY[S?.language === "en" ? "en" : "zh"];
  }

  let toastTimer = null;
  function showToast(msg, isError = false) {
    const el = $("toast");
    el.textContent = msg;
    el.className = "toast visible" + (isError ? " error" : "");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("visible"), isError ? 3600 : 2400);
  }

  function openModal({ title, body, extraHtml = "", buttons = [], onCancel = null }) {
    clearTimeout(modalFocusTimer);
    modalFocusTimer = null;
    modalSeq += 1;
    activeModalCancel = onCancel;
    $("modal-title").textContent = title;
    $("modal-body").textContent = body;
    $("modal-extra").innerHTML = extraHtml;
    const actions = $("modal-actions");
    actions.innerHTML = "";
    buttons.forEach((b) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `btn ${b.cls || "btn-sec"}`;
      btn.textContent = b.label;
      btn.onclick = () => {
        activeModalCancel = null;
        closeModal(false);
        if (b.onClick) b.onClick();
      };
      actions.appendChild(btn);
    });
    $("modal-backdrop").classList.add("open");
  }

  function closeModal(triggerCancel = true) {
    clearTimeout(modalFocusTimer);
    modalFocusTimer = null;
    modalSeq += 1;
    $("modal-backdrop").classList.remove("open");
    if (triggerCancel && activeModalCancel) {
      const fn = activeModalCancel;
      activeModalCancel = null;
      fn();
    } else {
      activeModalCancel = null;
    }
  }

  function confirmAction(message, onConfirm) {
    const c = copy();
    openModal({
      title: c.confirmTitle,
      body: message,
      buttons: [
        { label: c.confirmCancel, cls: "btn-sec" },
        { label: c.confirmOk, cls: "btn-pri", onClick: onConfirm },
      ],
    });
  }

  let rpcChain = Promise.resolve();
  const pendingDebounces = new Map();

  function markFieldDirty(ids) {
    pendingControlVersion += 1;
    const ver = pendingControlVersion;
    ids.forEach((id) => {
      const el = $(id);
      if (!el) return;
      const isChk = el.type === "checkbox";
      dirtyControlFields.set(id, {
        version: ver,
        kind: isChk ? "checked" : "value",
        val: isChk ? el.checked : el.value,
      });
    });
    return ver;
  }

  function clearDirtyFieldsIfCurrent(ids, ver) {
    ids.forEach((id) => {
      const rec = dirtyControlFields.get(id);
      if (rec && rec.version <= ver) dirtyControlFields.delete(id);
    });
  }

  function cancelInput(key) {
    const prev = pendingDebounces.get(key);
    if (prev) {
      clearTimeout(prev.timer);
      pendingDebounces.delete(key);
    }
  }

  function cancelAllPendingInputs() {
    pendingDebounces.forEach((entry) => clearTimeout(entry.timer));
    pendingDebounces.clear();
  }

  function scheduleInput(key, fn, delayMs = 140) {
    cancelInput(key);
    const entry = {
      fn,
      timer: setTimeout(() => {
        pendingDebounces.delete(key);
        fn();
      }, delayMs),
    };
    pendingDebounces.set(key, entry);
  }

  function flushPendingInputs() {
    if (!pendingDebounces.size) return;
    const tasks = Array.from(pendingDebounces.values());
    pendingDebounces.clear();
    tasks.forEach((entry) => {
      clearTimeout(entry.timer);
      entry.fn();
    });
  }

  const DIALOG_METHODS = new Set([
    "choose_open_file",
    "choose_export_csv",
    "choose_export_tab",
    "choose_export_png",
    "copy_export_tsv",
  ]);

  const DOC_LIFECYCLE_METHODS = new Set([
    "choose_open_file",
    "open_recent",
    "paste_clipboard",
    "load_sample_curve",
    "close_image",
    "confirm_pdf_page",
  ]);

  function api(method, ...args) {
    if (!window.pywebview?.api?.[method]) return Promise.resolve(null);
    if (DOC_LIFECYCLE_METHODS.has(method)) {
      // Invalidate any in-flight FileReader from an earlier drop so it cannot overwrite/reopen.
      dropImportSeq += 1;
    }
    if (
      DIALOG_METHODS.has(method) ||
      method === "auto_trace" ||
      method === "set_step" ||
      method === "set_mode" ||
      method === "set_language"
    ) {
      flushPendingInputs();
    }
    const run = async () => {
      try {
        const res = await window.pywebview.api[method](...args);
        if (!res) return null;
        if (res.needs_page) {
          promptPdfPage(res.filename, res.page_count, res.token);
          return res;
        }
        applyState(res);
        return res;
      } catch (err) {
        showToast(String(err), true);
        return null;
      }
    };
    const next = rpcChain.then(run, run);
    rpcChain = next.then(
      () => undefined,
      () => undefined
    );
    return next;
  }

  function promptPdfPage(filename, pageCount, token = null) {
    const c = copy();
    const submitPage = (inpEl) => {
      const num = Math.max(1, Math.min(pageCount, parseInt(inpEl?.value || "1", 10) || 1));
      closeModal(false);
      api("confirm_pdf_page", num, token);
    };
    openModal({
      title: c.pdfTitle,
      body: c.pdfBody(filename, pageCount),
      extraHtml: `<div class="input-wrap"><input id="pdf-page-input" class="input-field mono" type="number" min="1" max="${pageCount}" value="1" /></div>`,
      onCancel: () => api("cancel_pdf_page", token),
      buttons: [
        { label: c.confirmCancel, cls: "btn-sec", onClick: () => api("cancel_pdf_page", token) },
        {
          label: c.confirmOk,
          cls: "btn-pri",
          onClick: () => {
            const inp = $("pdf-page-input");
            const num = Math.max(1, Math.min(pageCount, parseInt(inp?.value || "1", 10) || 1));
            api("confirm_pdf_page", num, token);
          },
        },
      ],
    });
    const myModalSeq = modalSeq;
    const inpNow = $("pdf-page-input");
    if (inpNow) {
      inpNow.onkeydown = (e) => {
        if (e.key === "Enter") {
          e.preventDefault();
          submitPage(inpNow);
        }
      };
    }
    modalFocusTimer = setTimeout(() => {
      modalFocusTimer = null;
      if (myModalSeq !== modalSeq) return;
      const inp = $("pdf-page-input");
      if (inp) {
        inp.focus();
        inp.select();
      }
    }, 40);
  }

  // --- Coordinate Helpers ---

  function fitCanvasView() {
    if (!loadedImg) return;
    const rect = canvas.getBoundingClientRect();
    const pad = 64;
    const availW = Math.max(80, rect.width - pad * 2);
    const availH = Math.max(80, rect.height - pad * 2 - 28);
    view.scale = Math.min(availW / loadedImg.width, availH / loadedImg.height, 1.5);
    view.ox = (rect.width - loadedImg.width * view.scale) / 2;
    view.oy = (rect.height - loadedImg.height * view.scale) / 2 + 16;
    view.fit = true;
    updateZoomReadout();
    drawCanvas();
  }

  function zoomAt(factor, cx, cy) {
    if (!loadedImg) return;
    const rect = canvas.getBoundingClientRect();
    const px = cx ?? rect.width / 2;
    const py = cy ?? rect.height / 2;
    const imgX = (px - view.ox) / view.scale;
    const imgY = (py - view.oy) / view.scale;
    const next = Math.max(0.15, Math.min(20, view.scale * factor));
    view.scale = next;
    view.ox = px - imgX * next;
    view.oy = py - imgY * next;
    view.fit = false;
    updateZoomReadout();
    drawCanvas();
  }

  function actualSize() {
    if (!loadedImg) return;
    const rect = canvas.getBoundingClientRect();
    view.scale = 1;
    view.ox = (rect.width - loadedImg.width) / 2;
    view.oy = (rect.height - loadedImg.height) / 2 + 12;
    view.fit = false;
    updateZoomReadout();
    drawCanvas();
  }

  function updateZoomReadout() {
    $("hud-zoom-val").textContent = `${Math.round(view.scale * 100)}%`;
  }

  function canvasToImage(cx, cy) {
    if (!loadedImg || view.scale <= 0) return null;
    const x = (cx - view.ox) / view.scale;
    const y = (cy - view.oy) / view.scale;
    if (x < -0.5 || y < -0.5 || x > loadedImg.width || y > loadedImg.height) return null;
    return [
      Math.max(0, Math.min(loadedImg.width - 1, x)),
      Math.max(0, Math.min(loadedImg.height - 1, y)),
    ];
  }

  function imageToCanvas(ix, iy) {
    return [view.ox + ix * view.scale, view.oy + iy * view.scale];
  }

  function pxToPhysical(ix, iy) {
    if (!S || !S.calibration.calibrated || S.calibration.axis_error) return null;
    const cal = S.calibration;
    const xmin = parseFloat(cal.xmin);
    const xmax = parseFloat(cal.xmax);
    const ymin = parseFloat(cal.ymin);
    const ymax = parseFloat(cal.ymax);
    if (![xmin, xmax, ymin, ymax].every(Number.isFinite) || xmin === xmax || ymin === ymax) return null;
    const [[l, b], [r, t]] = cal.roi_pts;
    const fx = Math.min(1, Math.max(0, (ix - l) / (r - l)));
    const fy = Math.min(1, Math.max(0, (b - iy) / (b - t)));
    let xv, yv;
    if (cal.log_x) {
      if (xmin <= 0 || xmax <= 0) return null;
      xv = Math.pow(10, Math.log10(xmin) + fx * (Math.log10(xmax) - Math.log10(xmin)));
    } else {
      xv = xmin + fx * (xmax - xmin);
    }
    if (cal.log_y) {
      if (ymin <= 0 || ymax <= 0) return null;
      yv = Math.pow(10, Math.log10(ymin) + fy * (Math.log10(ymax) - Math.log10(ymin)));
    } else {
      yv = ymin + fy * (ymax - ymin);
    }
    return [xv, yv];
  }

  function fmtNum(v) {
    if (!Number.isFinite(v)) return "—";
    if (Math.abs(v) >= 1e5 || (Math.abs(v) > 0 && Math.abs(v) < 1e-3)) return v.toExponential(3);
    return Number(v.toPrecision(6)).toString();
  }

  function updateCoordReadout() {
    if (!imageReady || !loadedImg || !S?.image?.loaded || !view.hoverImg) {
      if (!view.drag) $("coord-readout").textContent = "";
      return;
    }
    const [ix, iy] = view.hoverImg;
    const phys = pxToPhysical(ix, iy);
    $("coord-readout").textContent = phys
      ? `X ${fmtNum(phys[0])}  Y ${fmtNum(phys[1])}  |  px ${Math.round(ix)}, ${Math.round(iy)}`
      : `px ${Math.round(ix)}, ${Math.round(iy)}`;
  }

  // --- State Application & DOM Rendering ---

  function applyState(next) {
    const justCalibrated = !prevCalibrated && Boolean(next?.calibration?.calibrated) && next?.image?.loaded;
    S = next;
    prevCalibrated = Boolean(S?.calibration?.calibrated && S?.image?.loaded);
    if (S.error) showToast(S.error, true);
    else if (S.toast) showToast(S.toast, false);
    if (S.copied_tsv) {
      if (navigator.clipboard?.writeText) {
        navigator.clipboard
          .writeText(S.copied_tsv)
          .then(() => showToast(S.copy_success_msg || "Copied", false))
          .catch(() => showToast(S.copy_error_msg || "Copy failed", true));
      } else {
        showToast(S.copy_error_msg || "Copy failed", true);
      }
    }

    // Clear stale selection whenever step hides points or point indices shift out of bounds.
    if (S.active_step === 4) {
      view.selected = null;
    } else if (view.selected) {
      const arr = view.selected.kind === "seed" ? S.trace.seed_points : S.refine.manual_px;
      if (view.selected.index >= arr.length) view.selected = null;
    }

    document.documentElement.dataset.theme = S.theme || "dark";
    document.body.dataset.theme = S.theme || "dark";
    document.body.dataset.mat = S.canvas_mat || "graphite";
    document.querySelectorAll(".mat-dot").forEach((el) => {
      el.classList.toggle("active", el.dataset.mat === S.canvas_mat);
    });

    if (S.image.loaded && S.image.version !== loadedImgVersion) {
      const expectedVer = S.image.version;
      if (expectedVer !== decodingImgVersion) {
        // Switched to a genuinely new image version: clear previous bitmap & invalidate old decodes.
        imageDecodeSeq += 1;
        loadedImg = null;
        imageReady = false;
        decodingImgVersion = -1;
        view.selected = null;
        view.drag = null;
      }
      if (S.image.data_url && expectedVer !== decodingImgVersion) {
        decodingImgVersion = expectedVer;
        const mySeq = imageDecodeSeq;
        const img = new Image();
        img.onload = () => {
          if (mySeq !== imageDecodeSeq || !S?.image?.loaded || S.image.version !== expectedVer) {
            return;
          }
          loadedImg = img;
          loadedImgVersion = expectedVer;
          decodingImgVersion = -1;
          imageReady = true;
          view.selected = null;
          fitCanvasView();
        };
        img.onerror = () => {
          if (mySeq !== imageDecodeSeq) return;
          loadedImg = null;
          decodingImgVersion = -1;
          imageReady = false;
        };
        img.src = S.image.data_url;
      }
    } else if (!S.image.loaded) {
      imageDecodeSeq += 1;
      loadedImg = null;
      loadedImgVersion = -1;
      decodingImgVersion = -1;
      imageReady = false;
      view.selected = null;
      view.drag = null;
    }

    renderChrome();
    renderInspector();
    renderPreviewDrawer();
    drawCanvas();
    updateCoordReadout();

    if (justCalibrated && S.active_step === 1) {
      setTimeout(() => {
        const inp = $("in-xmin");
        if (inp) {
          inp.focus();
          inp.select();
        }
      }, 30);
    }
  }

  function renderChrome() {
    const c = copy();
    const hasDoc = S.image.loaded;
    const hasData = S.export.preview_total > 0;
    const isLight = S.theme === "light";

    document.documentElement.lang = S.language === "en" ? "en" : "zh-CN";
    const railNav = document.querySelector(".rail");
    if (railNav) railNav.setAttribute("aria-label", S.language === "en" ? "Workflow steps" : "工作流步骤");

    $("ver-pill").textContent = `v${S.version}`;
    const docPill = $("doc-pill");
    const docText = $("doc-pill-text");
    const closeBtn = $("btn-close-doc");
    if (hasDoc) {
      docText.textContent = `${S.image.name} · ${S.image.width} × ${S.image.height}`;
      docPill.classList.remove("empty");
      docPill.title = S.image.path || S.image.name;
      closeBtn.classList.remove("hidden");
      closeBtn.title = c.closeDocTip;
      closeBtn.setAttribute("aria-label", c.closeDocTip);
    } else {
      docText.textContent = c.noDoc;
      docPill.classList.add("empty");
      docPill.title = "";
      closeBtn.classList.add("hidden");
    }

    const topOpen = $("btn-top-open");
    topOpen.textContent = c.openBtn;
    topOpen.className = `btn btn-sm ${hasDoc ? "btn-sec" : "btn-pri"}`;
    $("btn-top-paste").textContent = c.pasteBtn;
    $("lbl-mat").textContent = c.matLbl;
    document.querySelectorAll(".mat-dot").forEach((el) => {
      const tip = c.matTips[el.dataset.mat] || "";
      el.title = tip;
      el.setAttribute("aria-label", tip);
    });
    const themeBtn = $("btn-theme");
    themeBtn.innerHTML = isLight ? MOON_SVG : SUN_SVG;
    const themeTip = isLight ? c.themeToDark : c.themeToLight;
    themeBtn.title = themeTip;
    themeBtn.setAttribute("aria-label", themeTip);
    $("btn-lang").textContent = c.langBtn;

    const previewVisible = hasDoc ? S.preview_open : emptyPreviewOpen;
    const prevBtn = $("btn-toggle-preview");
    prevBtn.textContent = hasData ? c.previewBtn(S.export.preview_total) : c.previewBtnEmpty;
    prevBtn.className = `btn btn-sm ${previewVisible ? "btn-tint" : "btn-sec"}`;
    prevBtn.disabled = false;

    // Rail: ALWAYS clickable for inspection & pre-configuration (never locked!)
    c.rail.forEach((lbl, i) => {
      const stepNo = i + 1;
      $(`rail-lbl-${stepNo}`).textContent = lbl;
      const btn = document.querySelector(`.rail-item[data-step="${stepNo}"]`);
      const prereqPending = !hasDoc || (stepNo >= 2 && !S.calibration.calibrated);
      btn.disabled = false;
      btn.title = c.railTips[i];
      btn.classList.toggle("active", S.active_step === stepNo);
      btn.classList.toggle("prereq-pending", prereqPending && S.active_step !== stepNo);
      const done =
        (stepNo === 1 && S.calibration.calibrated) ||
        (stepNo === 2 && S.trace.raw_count > 1 && !S.trace.trace_dirty) ||
        (stepNo === 3 && (S.refine.manual_px.length > 0 || S.refine.trim_xmin || S.refine.trim_xmax)) ||
        false;
      btn.classList.toggle("done", done);
    });

    // Welcome vs Workspace visibility (inspector can also be opened on empty state when user clicks 01..04)
    const showInspector = hasDoc || S.active_step > 0;
    $("welcome-overlay").classList.toggle("hidden", hasDoc);
    $("inspector").classList.toggle("hidden", !showInspector);
    $("canvas-hud").classList.toggle("hidden", !hasDoc);

    // Welcome text
    $("w-title").textContent = c.wTitle;
    $("w-sub").textContent = c.wSub;
    $("btn-w-open").textContent = c.wOpen;
    $("btn-w-paste").textContent = c.wPaste;
    $("btn-w-sample").textContent = c.wSample;
    $("lbl-w-recent").textContent = c.wRecent;
    c.wSteps.forEach((txt, i) => ($(`ws-${i + 1}`).textContent = txt));
    const recCard = $("recent-card");
    const recList = $("recent-list");
    if (S.recent_files.length) {
      recCard.style.display = "";
      recList.innerHTML = "";
      S.recent_files.forEach((rf) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "recent-item";
        b.textContent = rf.name;
        b.title = rf.path;
        b.onclick = () => api("open_recent", rf.path);
        recList.appendChild(b);
      });
    } else {
      recCard.style.display = "none";
    }

    // Floating HUD labels
    $("hud-fit").textContent = c.fit;
    $("hud-pan").textContent = c.pan;
    $("hud-pan").classList.toggle("active", S.mode === "pan");
    const lpBtn = $("hud-loupe");
    lpBtn.textContent = view.loupeEnabled ? c.loupeOn : c.loupeOff;
    lpBtn.classList.toggle("active", view.loupeEnabled);
    $("loupe-head").textContent = c.loupeTitle;

    // Status bar
    $("status-text").textContent = S.status_text;
    const legendParts = [];
    if (S.trace.seed_points.length) legendParts.push(S.strings.legend_seed);
    if (S.refine.manual_px.length) legendParts.push(S.strings.legend_manual);
    if (S.refine.corrected_px.length > 1) legendParts.push(S.strings.legend_final);
    $("legend-text").textContent = legendParts.join("   ");

    const exitBtn = $("btn-exit-mode");
    exitBtn.textContent = c.exitMode;
    exitBtn.classList.toggle("visible", Boolean(S.mode));

    // Cursor
    if (!hasDoc) canvas.style.cursor = "default";
    else if (S.mode === "pan" || view.spaceDown || view.drag?.type === "pan") canvas.style.cursor = "grab";
    else if (S.mode === "trim") canvas.style.cursor = "ew-resize";
    else if (S.mode) canvas.style.cursor = "crosshair";
    else canvas.style.cursor = "default";

    // Workflow Summary Card (also unlocked for free navigation)
    $("lbl-sum-title").textContent = c.sumTitle;
    const calSummary = S.calibration.calibrated
      ? `X ${S.calibration.xmin}–${S.calibration.xmax} · Y ${S.calibration.ymin}–${S.calibration.ymax}`
      : c.sumUncal;
    const traceSummary = c.sumGuides(S.trace.seed_points.length, S.trace.raw_count);
    const hasTrim = Boolean(S.refine.trim_xmin || S.refine.trim_xmax);
    const refineParts = [];
    if (S.refine.manual_px.length) refineParts.push(c.sumAnchors(S.refine.manual_px.length));
    if (hasTrim) refineParts.push(c.sumTrimmed(S.refine.trim_xmin, S.refine.trim_xmax));
    const refineSummary = refineParts.length ? refineParts.join(" · ") : c.sumOptional;
    const exportSummary = `${S.export.npts} ${S.language === "en" ? "pts" : "点"} · CSV/TAB`;
    const vals = [calSummary, traceSummary, refineSummary, exportSummary];
    for (let i = 1; i <= 4; i++) {
      const row = document.querySelector(`.summary-row[data-jump="${i}"]`);
      const isAct = S.active_step === i;
      row.disabled = false;
      const isDone =
        (i === 1 && S.calibration.calibrated) ||
        (i === 2 && S.trace.raw_count > 1 && !S.trace.trace_dirty) ||
        (i === 3 && (hasTrim || S.refine.manual_px.length > 0));
      row.classList.toggle("active", isAct);
      $(`sum-ic-${i}`).textContent = isDone && !isAct ? "✓" : isAct ? "●" : "○";
      $(`sum-ic-${i}`).style.color = isDone && !isAct ? "var(--accent)" : isAct ? "var(--accent-text)" : "var(--text-mut)";
      $(`sum-t-${i}`).textContent = c.sumNames[i - 1];
      $(`sum-v-${i}`).textContent = vals[i - 1];
    }
  }

  function renderInspector() {
    const showInspector = S.image.loaded || S.active_step > 0;
    if (!showInspector) return;
    const c = copy();
    const step = S.active_step || 1;
    const key = `${S.language}:${step}`;
    const host = $("step-content");

    if (renderedStepKey !== key) {
      cancelAllPendingInputs();
      dirtyControlFields.clear();
      renderedStepKey = key;
      if (step === 1) host.innerHTML = buildStep1Html(c);
      else if (step === 2) host.innerHTML = buildStep2Html(c);
      else if (step === 3) host.innerHTML = buildStep3Html(c);
      else host.innerHTML = buildStep4Html(c);
      bindInspectorEvents(step);
    }
    syncInspectorValues(step, c);
  }

  function buildPrereqBannerSlot() {
    return `<div id="prereq-slot" class="prereq-banner" style="display:none"><span id="prereq-msg"></span><button id="prereq-btn" type="button"></button></div>`;
  }

  function buildStep1Html(c) {
    return `
      <div class="step-body">
        <div class="step-header">
          <div class="step-title-wrap"><span class="step-badge">01</span><h2 class="step-title">${c.s1Title}</h2></div>
          <span id="s1-pill" class="step-pill"></span>
        </div>
        ${buildPrereqBannerSlot()}
        <p class="step-sub">${c.s1Sub}</p>
        <button id="btn-roi" class="btn btn-lg btn-pri" type="button">${c.s1Btn}</button>
        <div class="grid-2">
          <div class="field-group"><label class="field-label">${c.s1X1}</label><input id="in-xmin" class="input-field mono" /></div>
          <div class="field-group"><label class="field-label">${c.s1Y1}</label><input id="in-ymin" class="input-field mono" /></div>
        </div>
        <div class="grid-2">
          <div class="field-group"><label class="field-label">${c.s1X2}</label><input id="in-xmax" class="input-field mono" /></div>
          <div class="field-group"><label class="field-label">${c.s1Y2}</label><input id="in-ymax" class="input-field mono" /></div>
        </div>
        <div id="axis-err" class="field-error"></div>
        <div class="group-card">
          <label class="toggle-row"><span>${c.s1LogX}</span><span class="switch"><input id="chk-logx" type="checkbox" /><span class="switch-track"></span></span></label>
          <label class="toggle-row"><span>${c.s1LogY}</span><span class="switch"><input id="chk-logy" type="checkbox" /><span class="switch-track"></span></span></label>
        </div>
        <div class="divider"></div>
        <button id="btn-s1-next" class="btn btn-lg btn-tint" type="button">${c.s1Next}</button>
      </div>`;
  }

  function buildStep2Html(c) {
    return `
      <div class="step-body">
        <div class="step-header">
          <div class="step-title-wrap"><span class="step-badge">02</span><h2 class="step-title">${c.s2Title}</h2></div>
          <span id="s2-pill" class="step-pill"></span>
        </div>
        ${buildPrereqBannerSlot()}
        <p class="step-sub">${c.s2Sub}</p>
        <div class="grid-2">
          <button id="btn-add-seed" class="btn btn-lg btn-sec" type="button">${c.s2Add}</button>
          <button id="btn-auto-trace" class="btn btn-lg btn-pri" type="button">${c.s2Run}</button>
        </div>
        <div class="group-card">
          <label class="toggle-row"><span>${c.s2Opt1}</span><span class="switch"><input id="chk-dark" type="checkbox" /><span class="switch-track"></span></span></label>
          <label class="toggle-row"><span>${c.s2Opt2}</span><span class="switch"><input id="chk-smooth" type="checkbox" /><span class="switch-track"></span></span></label>
          <label class="toggle-row"><span>${c.s2Opt3}</span><span class="switch"><input id="chk-bound" type="checkbox" /><span class="switch-track"></span></span></label>
        </div>
        <div class="section-kicker">${c.s2Param}</div>
        <div class="grid-2">
          <div class="field-group"><label class="field-label">${c.s2Tol}</label><input id="in-tol" class="input-field mono" type="number" min="5" max="200" /></div>
          <div class="field-group"><label class="field-label">${c.s2Win}</label><div class="input-wrap"><input id="in-win" class="input-field mono has-suffix" type="number" min="3" max="300" /><span class="input-suffix">px</span></div></div>
        </div>
        <div class="grid-2">
          <button id="btn-undo-seed" class="btn btn-sec" type="button">${c.s2Undo}</button>
          <button id="btn-clr-seed" class="btn btn-muted" type="button">${c.s2Clr}</button>
        </div>
        <div class="divider"></div>
        <div class="grid-2">
          <button id="btn-s2-refine" class="btn btn-lg btn-sec" type="button">${c.s2RefineOpt}</button>
          <button id="btn-s2-next" class="btn btn-lg btn-tint" type="button">${c.s2Next}</button>
        </div>
      </div>`;
  }

  function buildStep3Html(c) {
    return `
      <div class="step-body">
        <div class="step-header">
          <div class="step-title-wrap"><span class="step-badge">03</span><h2 class="step-title">${c.s3Title}</h2></div>
          <span id="s3-pill" class="step-pill"></span>
        </div>
        ${buildPrereqBannerSlot()}
        <p class="step-sub">${c.s3Sub}</p>
        <div class="inline-row">
          <span class="section-kicker">${c.s3AncHead}</span>
          <label class="inline-row" style="cursor:pointer;color:var(--text-sec);font-size:11px">
            <span>${c.s3Enable}</span>
            <span class="switch"><input id="chk-prefer-manual" type="checkbox" /><span class="switch-track"></span></span>
          </label>
        </div>
        <div class="grid-2">
          <button id="btn-add-manual" class="btn btn-lg btn-pri" type="button">${c.s3Add}</button>
          <button id="btn-undo-manual" class="btn btn-lg btn-sec" type="button">${c.s3Undo}</button>
        </div>
        <div class="grid-2">
          <div class="field-group">
            <label class="field-label">${c.s3MethLbl}</label>
            <div class="input-wrap">
              <select id="sel-method" class="select-field">
                <option value="smooth">${c.s3Smooth}</option>
                <option value="linear">${c.s3Linear}</option>
              </select>
              <span class="select-caret">▾</span>
            </div>
          </div>
          <div class="field-group">
            <label class="field-label">${c.s3RadLbl}</label>
            <div class="input-wrap"><input id="in-radius" class="input-field mono has-suffix" type="number" min="5" max="300" /><span class="input-suffix">px</span></div>
          </div>
        </div>
        <div class="grid-2">
          <button id="btn-del-sel" class="btn btn-muted" type="button">${c.s3Del}</button>
          <button id="btn-clr-manual" class="btn btn-muted" type="button">${c.s3Clr}</button>
        </div>
        <div class="divider"></div>
        <div class="field-group">
          <label class="field-label">${c.s3TrimLbl}</label>
          <div class="grid-2">
            <input id="in-trim-min" class="input-field mono" placeholder="${c.s3TrimPhLo}" />
            <input id="in-trim-max" class="input-field mono" placeholder="${c.s3TrimPhHi}" />
          </div>
          <div id="trim-err" class="field-error"></div>
        </div>
        <div class="grid-trim">
          <button id="btn-trim-mode" class="btn btn-sec" type="button">${c.s3TrimBtn}</button>
          <button id="btn-trim-reset" class="btn btn-muted" type="button">${c.s3TrimReset}</button>
        </div>
        <div class="divider"></div>
        <button id="btn-s3-next" class="btn btn-lg btn-tint" type="button">${c.s3Next}</button>
      </div>`;
  }

  function buildStep4Html(c) {
    return `
      <div class="step-body">
        <div class="step-header">
          <div class="step-title-wrap"><span class="step-badge">04</span><h2 class="step-title">${c.s4Title}</h2></div>
          <span id="s4-pill" class="step-pill accent"></span>
        </div>
        ${buildPrereqBannerSlot()}
        <p class="step-sub">${c.s4Sub}</p>
        <div class="field-group">
          <label class="field-label">${c.s4Npts}</label>
          <div class="input-wrap"><input id="in-npts" class="input-field mono has-suffix" type="number" min="2" max="10000" /><span class="input-suffix">pts</span></div>
        </div>
        <button id="btn-exp-csv" class="btn btn-lg btn-pri" type="button">${c.s4Csv}</button>
        <button id="btn-exp-tab" class="btn btn-lg btn-sec" type="button">${c.s4Tab}</button>
        <div class="grid-2">
          <button id="btn-exp-copy" class="btn btn-lg btn-sec" type="button">${c.s4Copy}</button>
          <button id="btn-exp-png" class="btn btn-lg btn-sec" type="button">${c.s4Png}</button>
        </div>
        <div id="precheck-card" class="check-card">
          <div id="precheck-title" class="check-card-title"></div>
          <div id="precheck-lines" class="check-card-lines"></div>
        </div>
      </div>`;
  }

  function bindInspectorEvents(step) {
    if (step === 1) {
      $("btn-roi").onclick = () => {
        const hasWork = S.trace.seed_points.length || S.trace.raw_count || S.refine.manual_px.length;
        if (hasWork) confirmAction(copy().confirmRedoRoi, () => api("set_mode", "roi"));
        else api("set_mode", "roi");
      };
      const axisFields = ["in-xmin", "in-xmax", "in-ymin", "in-ymax", "chk-logx", "chk-logy"];
      const pushAxes = () => {
        if (!$("in-xmin")) return;
        const ver = markFieldDirty(axisFields);
        const args = [
          $("in-xmin").value,
          $("in-xmax").value,
          $("in-ymin").value,
          $("in-ymax").value,
          $("chk-logx").checked,
          $("chk-logy").checked,
        ];
        api("update_axes", ...args).finally(() => clearDirtyFieldsIfCurrent(axisFields, ver));
      };
      ["in-xmin", "in-xmax", "in-ymin", "in-ymax"].forEach((id) => {
        $(id).oninput = () => {
          markFieldDirty([id]);
          scheduleInput("axes", pushAxes, 150);
        };
        $(id).onchange = () => {
          cancelInput("axes");
          pushAxes();
        };
      });
      $("in-ymax").onkeydown = (e) => {
        if (e.key === "Enter" && S?.calibration?.calibrated && !S.calibration.axis_error) {
          cancelInput("axes");
          pushAxes();
          api("set_step", 2);
        }
      };
      ["chk-logx", "chk-logy"].forEach((id) => {
        $(id).onchange = () => {
          cancelInput("axes");
          pushAxes();
        };
      });
      $("btn-s1-next").onclick = () => api("set_step", 2);
    } else if (step === 2) {
      $("btn-add-seed").onclick = () => api("set_mode", S.mode === "seed" ? null : "seed");
      $("btn-auto-trace").onclick = () => api("auto_trace");
      const traceFields = ["chk-dark", "chk-smooth", "chk-bound", "in-tol", "in-win"];
      const pushTrace = () => {
        if (!$("in-tol")) return;
        const ver = markFieldDirty(traceFields);
        const args = [
          $("chk-dark").checked,
          $("chk-smooth").checked,
          $("chk-bound").checked,
          $("in-tol").value,
          $("in-win").value,
        ];
        api("update_trace_params", ...args).finally(() => clearDirtyFieldsIfCurrent(traceFields, ver));
      };
      ["chk-dark", "chk-smooth", "chk-bound"].forEach((id) => {
        $(id).onchange = () => {
          cancelInput("trace");
          pushTrace();
        };
      });
      ["in-tol", "in-win"].forEach((id) => {
        $(id).oninput = () => {
          markFieldDirty([id]);
          scheduleInput("trace", pushTrace, 150);
        };
        $(id).onchange = () => {
          cancelInput("trace");
          pushTrace();
        };
      });
      $("btn-undo-seed").onclick = () => api("undo_seed");
      $("btn-clr-seed").onclick = () => confirmAction(copy().confirmClearSeeds, () => api("clear_seeds"));
      $("btn-s2-refine").onclick = () => api("set_step", 3);
      $("btn-s2-next").onclick = () => api("set_step", 4);
    } else if (step === 3) {
      const refineFields = ["chk-prefer-manual", "sel-method", "in-radius", "in-trim-min", "in-trim-max"];
      const pushRefine = () => {
        if (!$("in-radius")) return;
        const ver = markFieldDirty(refineFields);
        const args = [
          $("chk-prefer-manual").checked,
          $("sel-method").value,
          $("in-radius").value,
          $("in-trim-min").value,
          $("in-trim-max").value,
        ];
        api("update_refine_params", ...args).finally(() => clearDirtyFieldsIfCurrent(refineFields, ver));
      };
      ["in-trim-min", "in-trim-max", "in-radius"].forEach((id) => {
        $(id).oninput = () => {
          markFieldDirty([id]);
          scheduleInput("refine", pushRefine, 150);
        };
        $(id).onchange = () => {
          cancelInput("refine");
          pushRefine();
        };
      });
      ["chk-prefer-manual", "sel-method"].forEach((id) => {
        $(id).onchange = () => {
          cancelInput("refine");
          pushRefine();
        };
      });
      $("btn-trim-mode").onclick = () => api("set_mode", S.mode === "trim" ? null : "trim");
      $("btn-trim-reset").onclick = () => api("clear_trim");
      $("btn-add-manual").onclick = () => api("set_mode", S.mode === "manual" ? null : "manual");
      $("btn-undo-manual").onclick = () => api("undo_manual");
      $("btn-del-sel").onclick = () => deleteSelectedPoint();
      $("btn-clr-manual").onclick = () => confirmAction(copy().confirmClearManual, () => api("clear_manual"));
      $("btn-s3-next").onclick = () => api("set_step", 4);
    } else if (step === 4) {
      const pushNpts = () => {
        if (!$("in-npts")) return;
        const ver = markFieldDirty(["in-npts"]);
        const val = $("in-npts").value;
        api("update_export_params", val, null).finally(() => clearDirtyFieldsIfCurrent(["in-npts"], ver));
      };
      $("in-npts").oninput = () => {
        markFieldDirty(["in-npts"]);
        scheduleInput("npts", pushNpts, 180);
      };
      $("in-npts").onchange = () => {
        cancelInput("npts");
        pushNpts();
      };
      $("btn-exp-csv").onclick = () => api("choose_export_csv");
      $("btn-exp-tab").onclick = () => api("choose_export_tab");
      $("btn-exp-copy").onclick = () => api("copy_export_tsv");
      $("btn-exp-png").onclick = () => api("choose_export_png");
    }
  }

  function setInputSafe(id, value) {
    const el = $(id);
    if (!el || document.activeElement === el || dirtyControlFields.has(id)) return;
    el.value = value;
  }

  function setCheckSafe(id, checked) {
    const el = $(id);
    if (!el || dirtyControlFields.has(id)) return;
    el.checked = Boolean(checked);
  }

  function syncPrereqBanner(step, c) {
    const slot = $("prereq-slot");
    if (!slot) return;
    const msg = $("prereq-msg");
    const btn = $("prereq-btn");
    if (!S.image.loaded) {
      slot.style.display = "flex";
      msg.textContent = c.prereqNoDoc;
      btn.textContent = c.prereqNoDocBtn;
      btn.onclick = () => api("choose_open_file");
    } else if (step >= 2 && !S.calibration.calibrated) {
      slot.style.display = "flex";
      msg.textContent = c.prereqNoRoi;
      btn.textContent = c.prereqNoRoiBtn;
      btn.onclick = () => api("set_step", 1);
    } else {
      slot.style.display = "none";
    }
  }

  function syncInspectorValues(step, c) {
    const hasDoc = S.image.loaded;
    const calOk = S.calibration.calibrated;
    const axisErr = S.calibration.axis_error;
    syncPrereqBanner(step, c);

    if (step === 1) {
      const pill = $("s1-pill");
      pill.textContent = calOk ? c.s1Done : c.s1Todo;
      pill.classList.toggle("accent", calOk);
      const roiBtn = $("btn-roi");
      roiBtn.textContent = calOk ? c.s1BtnRedo : c.s1Btn;
      roiBtn.className = `btn btn-lg ${S.mode === "roi" ? "btn-active" : "btn-pri"}`;
      roiBtn.disabled = !hasDoc;
      roiBtn.title = hasDoc ? "" : c.needDocTip;
      setInputSafe("in-xmin", S.calibration.xmin);
      setInputSafe("in-xmax", S.calibration.xmax);
      setInputSafe("in-ymin", S.calibration.ymin);
      setInputSafe("in-ymax", S.calibration.ymax);
      ["in-xmin", "in-xmax", "in-ymin", "in-ymax"].forEach((id) => {
        $(id).classList.toggle("invalid", Boolean(axisErr));
      });
      const errEl = $("axis-err");
      errEl.textContent = axisErr || "";
      errEl.classList.toggle("visible", Boolean(axisErr));
      setCheckSafe("chk-logx", S.calibration.log_x);
      setCheckSafe("chk-logy", S.calibration.log_y);
      $("btn-s1-next").disabled = false;
    } else if (step === 2) {
      $("s2-pill").textContent = c.s2Pill(S.trace.seed_points.length, S.trace.trace_dirty);
      const addBtn = $("btn-add-seed");
      addBtn.className = `btn btn-lg ${S.mode === "seed" ? "btn-active" : "btn-sec"}`;
      addBtn.disabled = !hasDoc || !calOk;
      addBtn.title = !hasDoc ? c.needDocTip : !calOk ? c.needRoiTip : "";
      const traceBtn = $("btn-auto-trace");
      traceBtn.disabled = !hasDoc || !calOk || !S.trace.seed_points.length || Boolean(axisErr);
      traceBtn.title = !hasDoc ? c.needDocTip : !calOk ? c.needRoiTip : axisErr || "";
      setCheckSafe("chk-dark", S.trace.dark);
      setCheckSafe("chk-smooth", S.trace.auto_smooth);
      setCheckSafe("chk-bound", S.trace.bound_to_guides);
      setInputSafe("in-tol", S.trace.tolerance);
      setInputSafe("in-win", S.trace.window);
      $("btn-undo-seed").disabled = !S.trace.seed_points.length;
      $("btn-clr-seed").disabled = !S.trace.seed_points.length;
      $("btn-s2-next").disabled = false;
    } else if (step === 3) {
      $("s3-pill").textContent = c.s3Pill(S.refine.manual_px.length);
      setInputSafe("in-trim-min", S.refine.trim_xmin);
      setInputSafe("in-trim-max", S.refine.trim_xmax);
      const trimErr = S.refine.trim_error;
      $("in-trim-min").classList.toggle("accent-val", Boolean(S.refine.trim_xmin) && !trimErr);
      $("in-trim-max").classList.toggle("accent-val", Boolean(S.refine.trim_xmax) && !trimErr);
      $("in-trim-min").classList.toggle("invalid", Boolean(trimErr));
      $("in-trim-max").classList.toggle("invalid", Boolean(trimErr));
      const trimErrEl = $("trim-err");
      if (trimErrEl) {
        trimErrEl.textContent = trimErr || "";
        trimErrEl.classList.toggle("visible", Boolean(trimErr));
      }
      const hasAny = S.refine.untrimmed_px.length >= 2;
      const hasTrim = Boolean(S.refine.trim_xmin || S.refine.trim_xmax);
      const trimBtn = $("btn-trim-mode");
      trimBtn.disabled = !hasDoc || !calOk || !hasAny;
      trimBtn.title = !hasDoc ? c.needDocTip : !calOk ? c.needRoiTip : !hasAny ? c.needTraceTip : "";
      trimBtn.className = `btn ${S.mode === "trim" ? "btn-active" : "btn-sec"}`;
      $("btn-trim-reset").disabled = !hasTrim;
      setCheckSafe("chk-prefer-manual", S.refine.prefer_manual);
      const manBtn = $("btn-add-manual");
      manBtn.className = `btn btn-lg ${S.mode === "manual" ? "btn-active" : "btn-pri"}`;
      manBtn.disabled = !hasDoc || !calOk;
      manBtn.title = !hasDoc ? c.needDocTip : !calOk ? c.needRoiTip : "";
      $("btn-undo-manual").disabled = !S.refine.can_undo;
      $("btn-clr-manual").disabled = !S.refine.manual_px.length;
      $("btn-del-sel").disabled = !view.selected;
      setInputSafe("sel-method", S.refine.method);
      setInputSafe("in-radius", S.refine.radius);
      $("btn-s3-next").disabled = false;
    } else if (step === 4) {
      $("s4-pill").textContent = c.s4Pill(S.export.npts);
      setInputSafe("in-npts", S.export.npts);
      const expReady = S.export.export_ready;
      const expTip = !hasDoc ? c.needDocTip : !calOk ? c.needRoiTip : axisErr || c.needTraceTip;
      ["btn-exp-csv", "btn-exp-tab", "btn-exp-copy"].forEach((id) => {
        $(id).disabled = !expReady;
        $(id).title = expReady ? "" : expTip;
      });
      const pngReady = Boolean(S.export.png_ready);
      $("btn-exp-png").disabled = !pngReady;
      $("btn-exp-png").title = pngReady ? "" : (!hasDoc ? c.needDocTip : axisErr || S.refine.trim_error || "");
      const pc = S.export.precheck;
      if (pc && expReady) {
        $("precheck-title").textContent = c.s4CheckOk;
        $("precheck-lines").textContent = c.s4CheckLines(pc);
      } else {
        $("precheck-title").textContent = c.s4CheckNeed;
        $("precheck-lines").textContent = "";
      }
    }
  }

  function renderPreviewDrawer() {
    const c = copy();
    const drawer = $("preview-drawer");
    const visible = S.image.loaded ? S.preview_open : emptyPreviewOpen;
    drawer.classList.toggle("collapsed", !visible);
    $("lbl-prev-title").textContent = c.previewTitle;
    const copyBtn = $("btn-prev-copy");
    copyBtn.textContent = c.prevCopy;
    copyBtn.title = c.prevCopyTip;
    copyBtn.disabled = !S.export.export_ready;
    $("th-idx").textContent = S.language === "en" ? "#" : "序号";
    $("lbl-sample").textContent = c.sample;
    $("lbl-precision").textContent = c.sigfigs(S.export.sig_figs || 12);
    setInputSafe("inp-sample", S.export.preview_count);

    const hasRows = S.export.preview_rows.length > 0;
    const badge = $("prev-badge");
    badge.textContent = hasRows ? c.previewCount(S.export.preview_total) : c.previewWaiting;
    badge.classList.toggle("accent", hasRows);
    $("prev-sub").textContent = S.export.preview_hint;

    const tbody = $("preview-tbody");
    const emptyEl = $("preview-empty");
    if (hasRows) {
      emptyEl.style.display = "none";
      tbody.innerHTML = S.export.preview_rows
        .map((r) => `<tr><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td></tr>`)
        .join("");
    } else {
      tbody.innerHTML = "";
      emptyEl.style.display = "grid";
      const hasCurve = S.trace.raw_count > 1 || (S.refine.prefer_manual && S.refine.manual_px.length > 1);
      emptyEl.textContent = hasCurve && S.export.preview_hint ? S.export.preview_hint : c.previewEmptyTable;
    }
  }

  // --- High-DPI 60 FPS Canvas & 4x Precision Loupe Rendering ---

  function resizeCanvasIfNeeded() {
    const rect = canvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    const tw = Math.max(1, Math.round(rect.width * dpr));
    const th = Math.max(1, Math.round(rect.height * dpr));
    if (canvas.width !== tw || canvas.height !== th) {
      canvas.width = tw;
      canvas.height = th;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (view.fit && loadedImg) fitCanvasView();
    }
    return { w: rect.width, h: rect.height };
  }

  function drawCanvas() {
    const { w, h } = resizeCanvasIfNeeded();
    ctx.clearRect(0, 0, w, h);
    if (!loadedImg || !S) return;

    const imgW = loadedImg.width * view.scale;
    const imgH = loadedImg.height * view.scale;

    // Soft Apple Preview elevation shadow behind paper
    ctx.save();
    ctx.shadowColor = "rgba(0, 0, 0, 0.28)";
    ctx.shadowBlur = 36;
    ctx.shadowOffsetY = 14;
    ctx.fillStyle = "#f8f9fb";
    ctx.fillRect(view.ox, view.oy, imgW, imgH);
    ctx.restore();

    // Draw image crisply
    ctx.imageSmoothingEnabled = view.scale < 2.5;
    ctx.drawImage(loadedImg, view.ox, view.oy, imgW, imgH);

    // Subtle rim around paper
    ctx.strokeStyle = "rgba(80, 87, 102, 0.45)";
    ctx.lineWidth = 1;
    ctx.strokeRect(view.ox - 0.5, view.oy - 0.5, imgW + 1, imgH + 1);

    const cal = S.calibration;
    // ROI Box
    if (cal.roi_pts.length === 1) {
      const [x1, y1] = imageToCanvas(cal.roi_pts[0][0], cal.roi_pts[0][1]);
      if (S.mode === "roi" && view.hoverImg) {
        const [x2, y2] = imageToCanvas(view.hoverImg[0], view.hoverImg[1]);
        ctx.save();
        ctx.strokeStyle = "#0ea5e9";
        ctx.lineWidth = 1.8;
        ctx.setLineDash([6, 4]);
        ctx.strokeRect(Math.min(x1, x2), Math.min(y1, y2), Math.abs(x2 - x1), Math.abs(y2 - y1));
        ctx.restore();
      }
      drawDot(ctx, x1, y1, 6, "#0ea5e9", "#ffffff", 2);
    } else if (cal.roi_pts.length === 2) {
      const [[l, b], [r, t]] = cal.roi_pts;
      const [x1, y1] = imageToCanvas(l, t);
      const [x2, y2] = imageToCanvas(r, b);
      ctx.save();
      ctx.strokeStyle = "#0ea5e9";
      ctx.lineWidth = 1.8;
      if (S.active_step === 1) ctx.setLineDash([6, 4]);
      ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
      ctx.restore();
      if (S.active_step === 1) {
        drawDot(ctx, x1, y2, 5.5, "#0ea5e9", "#ffffff", 2);
        drawDot(ctx, x2, y1, 5.5, "#0ea5e9", "#ffffff", 2);
      }

      // Shaded cropped-out left & right zones + dual trim cursors
      const [loPx, hiPx] = S.refine.trim_px_bounds;
      const hasUntrimmed = S.refine.untrimmed_px.length >= 2;
      const effShadeLo = loPx != null ? Math.max(l, Math.min(r, loPx)) : null;
      const effShadeHi = hiPx != null ? Math.max(l, Math.min(r, hiPx)) : null;
      if (effShadeLo != null && effShadeLo > l + 0.5) {
        const [sx] = imageToCanvas(effShadeLo, t);
        ctx.save();
        ctx.fillStyle = "rgba(15, 23, 42, 0.14)";
        ctx.fillRect(x1, y1, sx - x1, y2 - y1);
        ctx.restore();
      }
      if (effShadeHi != null && effShadeHi < r - 0.5) {
        const [sx] = imageToCanvas(effShadeHi, t);
        ctx.save();
        ctx.fillStyle = "rgba(15, 23, 42, 0.14)";
        ctx.fillRect(sx, y1, x2 - sx, y2 - y1);
        ctx.restore();
      }

      if (S.mode === "trim" && hasUntrimmed) {
        drawPolyline(ctx, S.refine.untrimmed_px, "#94a3b8", 1.3, [4, 4]);
        const { effLo, effHi } = getEffectiveTrimPx();
        const activeSide =
          view.drag?.type === "trim"
            ? view.drag.side
            : view.hoverImg
            ? nearestTrimSide(view.hoverImg[0])
            : null;
        const c = copy();
        drawTrimLine(ctx, effLo, t, b, true, "left", c.s3TrimTagLo, activeSide === "left");
        drawTrimLine(ctx, effHi, t, b, true, "right", c.s3TrimTagHi, activeSide === "right");
      } else {
        if (loPx != null) drawTrimLine(ctx, loPx, t, b, false, "left", "", false);
        if (hiPx != null) drawTrimLine(ctx, hiPx, t, b, false, "right", "", false);
      }
    }

    // Raw orange trace when manual refinement active
    if (S.trace.raw_trace_px.length >= 2 && S.refine.manual_px.length && S.refine.prefer_manual) {
      drawPolyline(ctx, S.trace.raw_trace_px, "#f59e0b", 1.8, [5, 4]);
    }

    // Final red traced curve
    if (S.refine.corrected_px.length >= 2) {
      drawPolyline(ctx, S.refine.corrected_px, "#ff2e2e", 2.4, null);
    }

    // Guides & anchors: visibility and hit-test share canInteractPoints()!
    if (canInteractPoints()) {
      S.trace.seed_points.forEach(([px, py], i) => {
        const [cx, cy] = imageToCanvas(px, py);
        const sel = view.selected?.kind === "seed" && view.selected.index === i;
        drawDot(ctx, cx, cy, sel ? 7 : 5.5, "#22c55e", sel ? "#0ea5e9" : "#0f172a", sel ? 2.5 : 1.5);
        ctx.font = "700 11px Consolas, monospace";
        ctx.fillStyle = "#15803d";
        ctx.fillText(String(i + 1), cx + 8, cy - 5);
      });

      S.refine.manual_px.forEach(([px, py], i) => {
        const [cx, cy] = imageToCanvas(px, py);
        const sel = view.selected?.kind === "manual" && view.selected.index === i;
        drawDiamond(ctx, cx, cy, sel ? 8 : 6.5, "#facc15", sel ? "#0ea5e9" : "#0f172a", sel ? 2.5 : 1.5);
      });
    }

    drawLoupe();
  }

  function drawPolyline(context, pts, color, width, dash) {
    context.save();
    context.beginPath();
    pts.forEach(([px, py], i) => {
      const [cx, cy] = imageToCanvas(px, py);
      if (i === 0) context.moveTo(cx, cy);
      else context.lineTo(cx, cy);
    });
    context.strokeStyle = color;
    context.lineWidth = width;
    context.lineJoin = "round";
    context.lineCap = "round";
    if (dash) context.setLineDash(dash);
    context.stroke();
    context.restore();
  }

  function drawTrimLine(context, pxX, t, b, showHandle, side, tag, highlighted) {
    const [cx, cyTop] = imageToCanvas(pxX, t);
    const [, cyBot] = imageToCanvas(pxX, b);
    const color = highlighted ? "#0ea5e9" : "#0f9d90";
    context.save();
    context.strokeStyle = color;
    context.lineWidth = showHandle ? (highlighted ? 2.6 : 2.0) : 1.5;
    context.setLineDash(highlighted ? [] : [6, 4]);
    context.beginPath();
    context.moveTo(cx, cyTop);
    context.lineTo(cx, cyBot);
    context.stroke();
    context.setLineDash([]);
    if (showHandle) {
      // Crisp labeled pill handle above the top ROI border (never obscured by blue ROI frame)
      context.font =
        '600 11px "Segoe UI Variable Text", "Segoe UI", "PingFang SC", "Microsoft YaHei UI", sans-serif';
      const label = tag || (side === "left" ? "◀" : "▶");
      const tw = context.measureText(label).width;
      const pw = tw + 12;
      const ph = 20;
      const py = cyTop - ph - 6;
      const px = side === "left" ? cx - pw + 10 : cx - 10;
      context.fillStyle = color;
      context.beginPath();
      context.roundRect(px, py, pw, ph, 6);
      context.fill();
      // Pointer triangle into line
      context.beginPath();
      context.moveTo(cx, cyTop - 1);
      context.lineTo(cx - 5, cyTop - 7);
      context.lineTo(cx + 5, cyTop - 7);
      context.closePath();
      context.fill();
      context.fillStyle = "#ffffff";
      context.textAlign = "center";
      context.textBaseline = "middle";
      context.fillText(label, px + pw / 2, py + ph / 2 + 0.5);
    }
    context.restore();
  }

  function drawDot(context, x, y, r, fill, stroke, sw) {
    context.save();
    context.beginPath();
    context.arc(x, y, r, 0, Math.PI * 2);
    context.fillStyle = fill;
    context.fill();
    context.strokeStyle = stroke;
    context.lineWidth = sw;
    context.stroke();
    context.restore();
  }

  function drawDiamond(context, x, y, r, fill, stroke, sw) {
    context.save();
    context.beginPath();
    context.moveTo(x, y - r);
    context.lineTo(x + r, y);
    context.lineTo(x, y + r);
    context.lineTo(x - r, y);
    context.closePath();
    context.fillStyle = fill;
    context.fill();
    context.strokeStyle = stroke;
    context.lineWidth = sw;
    context.stroke();
    context.restore();
  }

  function drawLoupe() {
    const shouldShow =
      loadedImg &&
      view.loupeEnabled &&
      view.hoverImg &&
      (S.mode === "roi" || S.mode === "seed" || S.mode === "manual" || S.mode === "trim");
    loupeCard.classList.toggle("visible", Boolean(shouldShow));
    if (!shouldShow) return;

    const stageRect = stageEl.getBoundingClientRect();
    const loupeZoneX = stageRect.width - 210;
    const loupeZoneY = stageRect.height - 210;
    let obstructsBottomRight =
      view.hoverCanvas && view.hoverCanvas[0] > loupeZoneX && view.hoverCanvas[1] > loupeZoneY;
    if (!obstructsBottomRight && S.mode === "trim" && S.calibration.calibrated) {
      const [effLo, effHi] = getEffectiveTrimPx();
      const [[, b], [, t]] = S.calibration.roi_pts;
      for (const pxX of [effLo, effHi]) {
        if (pxX == null) continue;
        const [hx, hyTop] = imageToCanvas(pxX, t);
        const [, hyBot] = imageToCanvas(pxX, b);
        if (hx > loupeZoneX && hyBot > loupeZoneY && hyTop < stageRect.height) {
          obstructsBottomRight = true;
          break;
        }
      }
    }
    loupeCard.classList.toggle("left-side", Boolean(obstructsBottomRight));

    const lw = 152;
    const lh = 142;
    const dpr = window.devicePixelRatio || 1;
    const tw = Math.max(1, Math.round(lw * dpr));
    const th = Math.max(1, Math.round(lh * dpr));
    if (loupeCanvas.width !== tw || loupeCanvas.height !== th) {
      loupeCanvas.width = tw;
      loupeCanvas.height = th;
    }
    lctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const zoom = 4;
    const [ix, iy] = view.hoverImg;
    const srcW = lw / zoom;
    const srcH = lh / zoom;
    const sx = ix - srcW / 2;
    const sy = iy - srcH / 2;

    lctx.clearRect(0, 0, lw, lh);
    lctx.fillStyle = "#f8f9fb";
    lctx.fillRect(0, 0, lw, lh);
    lctx.imageSmoothingEnabled = false;
    lctx.drawImage(loadedImg, sx, sy, srcW, srcH, 0, 0, lw, lh);

    // Draw final curve inside loupe
    if (S.refine.corrected_px.length >= 2) {
      lctx.save();
      lctx.beginPath();
      let started = false;
      for (const [px, py] of S.refine.corrected_px) {
        const dx = (px - sx) * zoom;
        const dy = (py - sy) * zoom;
        if (dx < -20 || dx > lw + 20) continue;
        if (!started) {
          lctx.moveTo(dx, dy);
          started = true;
        } else lctx.lineTo(dx, dy);
      }
      lctx.strokeStyle = "#ff2e2e";
      lctx.lineWidth = 2.2;
      lctx.stroke();
      lctx.restore();
    }

    // Draw nearby guides & anchors inside loupe
    S.trace.seed_points.forEach(([px, py]) => {
      const dx = (px - sx) * zoom;
      const dy = (py - sy) * zoom;
      if (dx >= -8 && dx <= lw + 8 && dy >= -8 && dy <= lh + 8) {
        drawDot(lctx, dx, dy, 6, "#22c55e", "#0f172a", 1.8);
      }
    });
    S.refine.manual_px.forEach(([px, py]) => {
      const dx = (px - sx) * zoom;
      const dy = (py - sy) * zoom;
      if (dx >= -8 && dx <= lw + 8 && dy >= -8 && dy <= lh + 8) {
        drawDiamond(lctx, dx, dy, 7, "#facc15", "#0f172a", 1.8);
      }
    });

    // Precision crosshair
    lctx.strokeStyle = "#0ea5e9";
    lctx.lineWidth = 1.2;
    lctx.beginPath();
    lctx.moveTo(lw / 2, 0);
    lctx.lineTo(lw / 2, lh);
    lctx.moveTo(0, lh / 2);
    lctx.lineTo(lw, lh / 2);
    lctx.stroke();
  }

  // --- Canvas Mouse & Touch Interaction ---

  function canInteractPoints() {
    return Boolean(S && S.active_step !== 4);
  }

  function getEffectiveTrimPx() {
    const untrimmed = S?.refine?.untrimmed_px || [];
    if (!untrimmed.length) return { fullLo: 0, fullHi: 0, effLo: 0, effHi: 0 };
    const fullLo = untrimmed[0][0];
    const fullHi = untrimmed[untrimmed.length - 1][0];
    const [loPx, hiPx] = S.refine.trim_px_bounds;
    const effLo = loPx == null ? fullLo : Math.max(fullLo, Math.min(fullHi, loPx));
    const effHi = hiPx == null ? fullHi : Math.max(fullLo, Math.min(fullHi, hiPx));
    return { fullLo, fullHi, effLo, effHi };
  }

  function hitTestPoints(cx, cy) {
    if (!canInteractPoints()) return null;
    const thr = 11;
    let best = null;
    let bestD = thr * thr;
    const lists =
      S.mode === "seed"
        ? [["seed", S.trace.seed_points]]
        : S.mode === "manual"
        ? [["manual", S.refine.manual_px]]
        : [
            ["manual", S.refine.manual_px],
            ["seed", S.trace.seed_points],
          ];
    for (const [kind, pts] of lists) {
      pts.forEach(([px, py], i) => {
        const [x, y] = imageToCanvas(px, py);
        const d2 = (x - cx) ** 2 + (y - cy) ** 2;
        if (d2 < bestD) {
          bestD = d2;
          best = { kind, index: i, origX: Math.round(px), origY: Math.round(py) };
        }
      });
    }
    return best;
  }

  function nearestTrimSide(ix) {
    const untrimmed = S.refine.untrimmed_px;
    if (!untrimmed.length) return "left";
    const { effLo, effHi } = getEffectiveTrimPx();
    return Math.abs(ix - effLo) <= Math.abs(ix - effHi) ? "left" : "right";
  }

  canvas.addEventListener("contextmenu", (e) => e.preventDefault());

  canvas.addEventListener("mousedown", (e) => {
    if (!imageReady || !loadedImg || !S) return;
    const rect = canvas.getBoundingClientRect();
    const cx = e.clientX - rect.left;
    const cy = e.clientY - rect.top;

    // Pan via right/middle mouse, pan mode, or Space+drag
    if (e.button === 1 || e.button === 2 || S.mode === "pan" || view.spaceDown) {
      view.drag = { type: "pan", startX: cx, startY: cy, origOx: view.ox, origOy: view.oy };
      canvas.style.cursor = "grabbing";
      return;
    }
    if (e.button !== 0) return;

    const pt = canvasToImage(cx, cy);
    if (!pt) return;
    const [ix, iy] = pt;

    if (S.mode === "roi") {
      const existing = S.calibration.roi_pts;
      if (existing.length === 1) api("set_roi", [existing[0], [ix, iy]]);
      else api("set_roi", [[ix, iy]]);
      return;
    }

    if (S.mode === "trim") {
      const side = nearestTrimSide(ix);
      view.drag = { type: "trim", side };
      api("set_trim_handle_px", side, ix);
      return;
    }

    const hit = hitTestPoints(cx, cy);
    if (hit) {
      view.selected = { kind: hit.kind, index: hit.index };
      view.drag = {
        type: hit.kind,
        index: hit.index,
        origX: hit.origX,
        origY: hit.origY,
        moved: false,
        recorded: false,
      };
      renderInspector();
      drawCanvas();
      return;
    }

    if (S.mode === "seed") {
      view.selected = null;
      api("add_seed", ix, iy);
    } else if (S.mode === "manual") {
      view.selected = null;
      api("add_manual", ix, iy);
    } else {
      view.selected = null;
      renderInspector();
      drawCanvas();
    }
  });

  window.addEventListener("mousemove", (e) => {
    if (!imageReady || !loadedImg || !S) return;
    const rect = canvas.getBoundingClientRect();
    const cx = e.clientX - rect.left;
    const cy = e.clientY - rect.top;
    const inside = cx >= 0 && cy >= 0 && cx <= rect.width && cy <= rect.height;
    view.hoverCanvas = inside ? [cx, cy] : null;
    view.hoverImg = inside ? canvasToImage(cx, cy) : null;
    updateCoordReadout();

    if (view.drag) {
      if (view.drag.type === "pan") {
        view.ox = view.drag.origOx + (cx - view.drag.startX);
        view.oy = view.drag.origOy + (cy - view.drag.startY);
        view.fit = false;
        drawCanvas();
        return;
      }
      let clampedX = Math.max(0, Math.min(loadedImg.width - 1, (cx - view.ox) / view.scale));
      let clampedY = Math.max(0, Math.min(loadedImg.height - 1, (cy - view.oy) / view.scale));
      if (S.calibration.calibrated) {
        const [[l, b], [r, t]] = S.calibration.roi_pts;
        clampedX = Math.max(l, Math.min(r, clampedX));
        clampedY = Math.max(t, Math.min(b, clampedY));
      }
      view.hoverImg = [clampedX, clampedY];

      const rx = Math.round(clampedX);
      const ry = Math.round(clampedY);
      if (view.drag.type === "seed") {
        if (rx !== view.drag.origX || ry !== view.drag.origY) view.drag.moved = true;
        if (!view.drag.moved) return;
        const dragRef = view.drag;
        S.trace.seed_points[dragRef.index] = [rx, ry];
        drawCanvas();
        scheduleDragRpc(() => api("move_seed", dragRef.index, clampedX, clampedY));
      } else if (view.drag.type === "manual") {
        if (Math.abs(clampedX - view.drag.origX) > 1e-6 || Math.abs(clampedY - view.drag.origY) > 1e-6) {
          view.drag.moved = true;
        }
        if (!view.drag.moved) return;
        const dragRef = view.drag;
        S.refine.manual_px[dragRef.index] = [clampedX, clampedY];
        drawCanvas();
        scheduleDragRpc(() => {
          const rec = !dragRef.recorded;
          dragRef.recorded = true;
          return api("move_manual", dragRef.index, clampedX, clampedY, rec);
        });
      } else if (view.drag.type === "trim") {
        const dragRef = view.drag;
        if (dragRef.side === "left") S.refine.trim_px_bounds[0] = clampedX;
        else S.refine.trim_px_bounds[1] = clampedX;
        drawCanvas();
        scheduleDragRpc(() => api("set_trim_handle_px", dragRef.side, clampedX));
      }
      return;
    }

    if (inside && (S.mode === "roi" || S.mode === "trim" || view.loupeEnabled)) drawCanvas();
  });

  let latestDragFn = null;
  function scheduleDragRpc(fn) {
    latestDragFn = fn;
    if (view.dragThrottleTimer) return;
    view.dragThrottleTimer = setTimeout(() => {
      view.dragThrottleTimer = null;
      const run = latestDragFn;
      latestDragFn = null;
      if (run) run();
    }, 45);
  }

  window.addEventListener("mouseup", (e) => {
    if (!view.drag) return;
    const d = view.drag;
    view.drag = null;
    clearTimeout(view.dragThrottleTimer);
    view.dragThrottleTimer = null;
    latestDragFn = null;
    if (d.type === "pan") {
      renderChrome();
      return;
    }
    if (!imageReady || !loadedImg) return;
    const rect = canvas.getBoundingClientRect();
    let clampedX = Math.max(0, Math.min(loadedImg.width - 1, (e.clientX - rect.left - view.ox) / view.scale));
    let clampedY = Math.max(0, Math.min(loadedImg.height - 1, (e.clientY - rect.top - view.oy) / view.scale));
    if (S?.calibration?.calibrated) {
      const [[l, b], [r, t]] = S.calibration.roi_pts;
      clampedX = Math.max(l, Math.min(r, clampedX));
      clampedY = Math.max(t, Math.min(b, clampedY));
    }
    const rx = Math.round(clampedX);
    const ry = Math.round(clampedY);
    if (d.type === "seed") {
      if (d.moved || rx !== d.origX || ry !== d.origY) {
        api("move_seed", d.index, clampedX, clampedY);
      }
    } else if (d.type === "manual") {
      if (d.moved || Math.abs(clampedX - d.origX) > 1e-6 || Math.abs(clampedY - d.origY) > 1e-6) {
        const rec = !d.recorded;
        d.recorded = true;
        api("move_manual", d.index, clampedX, clampedY, rec);
      }
    } else if (d.type === "trim") {
      api("set_trim_handle_px", d.side, clampedX);
    }
  });

  canvas.addEventListener("mouseleave", () => {
    if (!view.drag) {
      view.hoverImg = null;
      view.hoverCanvas = null;
      loupeCard.classList.remove("visible");
    }
  });

  canvas.addEventListener(
    "wheel",
    (e) => {
      if (!loadedImg) return;
      e.preventDefault();
      const rect = canvas.getBoundingClientRect();
      zoomAt(e.deltaY < 0 ? 1.18 : 1 / 1.18, e.clientX - rect.left, e.clientY - rect.top);
    },
    { passive: false }
  );

  // Global Drag & Drop Image or PDF (prevents WebView2 navigation if dropped outside canvas)
  let dragDepth = 0;
  window.addEventListener("dragenter", (e) => {
    e.preventDefault();
    dragDepth += 1;
    stageEl.classList.add("drag-over");
  });
  window.addEventListener("dragover", (e) => {
    e.preventDefault();
    if (e.dataTransfer) e.dataTransfer.dropEffect = "copy";
  });
  window.addEventListener("dragleave", (e) => {
    e.preventDefault();
    dragDepth = Math.max(0, dragDepth - 1);
    if (dragDepth === 0) stageEl.classList.remove("drag-over");
  });
  const ALLOWED_DROP_EXTS = new Set([".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".pdf"]);
  const MAX_DROP_BYTES = 80 * 1024 * 1024;
  window.addEventListener("drop", (e) => {
    e.preventDefault();
    dragDepth = 0;
    stageEl.classList.remove("drag-over");
    const file = e.dataTransfer?.files?.[0];
    if (!file) return;
    const dotIdx = file.name.lastIndexOf(".");
    const ext = dotIdx >= 0 ? file.name.slice(dotIdx).toLowerCase() : "";
    if (!ALLOWED_DROP_EXTS.has(ext)) {
      showToast(copy().dropBadType, true);
      return;
    }
    if (typeof file.size === "number" && file.size > MAX_DROP_BYTES) {
      showToast(copy().dropTooLarge, true);
      return;
    }
    dropImportSeq += 1;
    const myDrop = dropImportSeq;
    const reader = new FileReader();
    reader.onload = () => {
      if (myDrop !== dropImportSeq) return;
      const result = String(reader.result || "");
      const idx = result.indexOf(",");
      if (idx > 0) api("open_dropped_file", file.name, result.slice(idx + 1));
    };
    reader.readAsDataURL(file);
  });

  function deleteSelectedPoint() {
    if (!view.selected) return;
    const sel = view.selected;
    view.selected = null;
    if (sel.kind === "seed") api("delete_seed", sel.index);
    else api("delete_manual", sel.index);
  }

  // --- Global Toolbar & Keyboard Bindings ---

  $("btn-top-open").onclick = () => api("choose_open_file");
  $("btn-w-open").onclick = () => api("choose_open_file");
  $("btn-top-paste").onclick = () => api("paste_clipboard");
  $("btn-w-paste").onclick = () => api("paste_clipboard");
  $("btn-w-sample").onclick = () => api("load_sample_curve");
  $("btn-close-doc").onclick = () => {
    const hasWork =
      S?.calibration?.calibrated ||
      S?.trace?.seed_points?.length ||
      S?.trace?.raw_count ||
      S?.refine?.manual_px?.length;
    if (hasWork) confirmAction(copy().confirmCloseDoc, () => api("close_image"));
    else api("close_image");
  };
  $("btn-theme").onclick = () => api("set_theme", S?.theme === "light" ? "dark" : "light");
  $("btn-lang").onclick = () => api("set_language", S?.language === "zh" ? "en" : "zh");
  $("btn-toggle-preview").onclick = () => {
    if (!S?.image?.loaded) {
      emptyPreviewOpen = !emptyPreviewOpen;
      renderChrome();
      renderPreviewDrawer();
    } else {
      api("set_preview_open", !S.preview_open);
    }
  };
  $("btn-prev-copy").onclick = () => api("copy_export_tsv");
  $("btn-exit-mode").onclick = () => api("set_mode", null);
  $("btn-help").onclick = () => {
    const c = copy();
    openModal({
      title: c.helpTitle,
      body: c.helpBody,
      buttons: [{ label: c.close, cls: "btn-pri" }],
    });
  };
  $("modal-backdrop").onclick = (e) => {
    if (e.target === $("modal-backdrop")) closeModal();
  };

  document.querySelectorAll(".mat-dot").forEach((el) => {
    el.onclick = () => api("set_canvas_mat", el.dataset.mat);
  });
  document.querySelectorAll(".rail-item").forEach((el) => {
    el.onclick = () => api("set_step", parseInt(el.dataset.step, 10));
  });
  document.querySelectorAll(".summary-row").forEach((el) => {
    el.onclick = () => api("set_step", parseInt(el.dataset.jump, 10));
  });

  $("hud-fit").onclick = () => fitCanvasView();
  $("hud-zoom-in").onclick = () => zoomAt(1.25);
  $("hud-zoom-out").onclick = () => zoomAt(0.8);
  $("hud-actual").onclick = () => actualSize();
  $("hud-pan").onclick = () => api("set_mode", S?.mode === "pan" ? null : "pan");
  $("hud-loupe").onclick = () => {
    view.loupeEnabled = !view.loupeEnabled;
    renderChrome();
    drawLoupe();
  };
  const pushSample = () => {
    if (!$("inp-sample")) return;
    const ver = markFieldDirty(["inp-sample"]);
    const val = $("inp-sample").value;
    api("update_export_params", null, val).finally(() => clearDirtyFieldsIfCurrent(["inp-sample"], ver));
  };
  $("inp-sample").oninput = () => {
    const val = $("inp-sample").value.trim();
    if (!val) return;
    markFieldDirty(["inp-sample"]);
    scheduleInput("sample", pushSample, 220);
  };
  $("inp-sample").onchange = () => {
    cancelInput("sample");
    pushSample();
  };
  $("inp-sample").onkeydown = (e) => {
    if (e.key === "Enter") {
      cancelInput("sample");
      pushSample();
    }
  };

  function isTextFocused() {
    const el = document.activeElement;
    return el && (el.tagName === "INPUT" || el.tagName === "TEXTAREA" || el.tagName === "SELECT");
  }

  window.addEventListener("keydown", (e) => {
    if (e.key === " " && !isTextFocused() && !view.spaceDown) {
      view.spaceDown = true;
      renderChrome();
      return;
    }
    const mod = e.ctrlKey || e.metaKey;
    if (e.key === "Escape") {
      if ($("modal-backdrop").classList.contains("open")) closeModal();
      else if (S?.mode) api("set_mode", null);
    } else if (mod && e.key.toLowerCase() === "o") {
      e.preventDefault();
      api("choose_open_file");
    } else if (mod && e.key.toLowerCase() === "v" && !isTextFocused()) {
      e.preventDefault();
      api("paste_clipboard");
    } else if (mod && e.key.toLowerCase() === "z" && !isTextFocused()) {
      e.preventDefault();
      api("undo_shortcut");
    } else if (mod && e.key.toLowerCase() === "e" && !isTextFocused()) {
      e.preventDefault();
      if (S?.export?.export_ready) api("choose_export_csv");
    } else if (mod && e.key === "0") {
      e.preventDefault();
      fitCanvasView();
    } else if ((e.key === "Delete" || e.key === "Backspace") && !isTextFocused() && view.selected) {
      e.preventDefault();
      deleteSelectedPoint();
    } else if (e.key === "Enter" && !isTextFocused() && S?.mode === "seed" && S.trace.seed_points.length) {
      e.preventDefault();
      api("auto_trace");
    }
  });

  window.addEventListener("keyup", (e) => {
    if (e.key === " ") {
      view.spaceDown = false;
      renderChrome();
    }
  });

  window.addEventListener("resize", () => {
    if (loadedImg && view.fit) fitCanvasView();
    else drawCanvas();
  });

  if (typeof ResizeObserver !== "undefined") {
    new ResizeObserver(() => {
      if (loadedImg && view.fit) fitCanvasView();
      else drawCanvas();
    }).observe(stageEl);
  }

  // Boot once pywebview bridge is ready
  async function boot() {
    const res = await api("get_initial_state");
    if (!res) showToast("Backend bridge not ready", true);
  }

  if (window.pywebview?.api) boot();
  else window.addEventListener("pywebviewready", boot);
})();
