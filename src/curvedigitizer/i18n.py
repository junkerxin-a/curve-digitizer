"""Complete bilingual (English / Simplified Chinese) localization for Curve Digitizer."""

import locale
import os

SUPPORTED_LANGUAGES = ("en", "zh")

TRANSLATIONS = {
    "en": {
        "app_title": "Curve Digitizer v{version} - Datasheet / B-H / PDF to CSV & Maxwell TAB",
        "brand_subtitle": "Engineering Workbench · Curve Extraction",
        "lang_toggle": "中文",
        # Menus
        "menu_file": "File",
        "menu_open": "Open File…",
        "menu_paste": "Paste Image",
        "menu_recent": "Recent Files",
        "menu_recent_empty": "No recent files",
        "menu_reset": "Restart Current Image",
        "menu_exit": "Exit",
        "menu_view": "View",
        "menu_fit": "Fit to Window",
        "menu_actual": "Actual Size 1:1",
        "menu_language": "Language",
        "menu_lang_en": "English",
        "menu_lang_zh": "简体中文",
        "menu_actions": "Actions",
        "menu_next": "Next Step",
        "menu_next_accel": "Enter (Canvas)",
        "menu_finish": "Exit Picking",
        "menu_help": "Help",
        "menu_help_guide": "Quick Guide",
        "menu_help_dashed": "Dashed / Broken Curves",
        # Sidebar sections & controls
        "sec_open": "Open Image / PDF",
        "btn_open": "Open File…",
        "btn_paste": "Paste",
        "file_none": "No file opened",
        "clipboard_image": "Clipboard image",
        "sec_cal": "01 Calibration",
        "btn_roi": "Select Plot Area",
        "cal_done": "✔ Calibrated",
        "cal_none": "Not calibrated",
        "corner_bl": "Min (BL)",
        "corner_tr": "Max (TR)",
        "chk_logx": "Log10 X",
        "chk_logy": "Log10 Y",
        "sec_trace": "02 Trace Curve",
        "seed_count": "Guides {count}{dirty}",
        "btn_add_seed": "Add Guides",
        "btn_auto_trace": "Auto Trace",
        "chk_dark": "Dark / Gray",
        "chk_smooth": "Auto Smooth",
        "chk_bound_guides": "Bound between outer guides",
        "lbl_tolerance": "Color Tolerance",
        "lbl_window": "Search Window",
        "btn_undo_seed": "Undo Guide",
        "btn_clear_seed": "Clear Guides",
        "sec_manual": "03 Refine",
        "manual_count": "Anchors {count}",
        "btn_add_manual": "Add Anchors",
        "btn_undo_manual": "Undo",
        "chk_prefer_manual": "Enable",
        "lbl_method": "Interpolation",
        "method_smooth": "Smooth",
        "method_linear": "Linear",
        "lbl_radius": "Blend Radius",
        "btn_delete_point": "Delete Point",
        "btn_clear_manual": "Clear Anchors",
        "lbl_trim_x": "Trim X",
        "btn_trim_ends": "Trim Ends",
        "btn_reset_trim": "Reset Trim",
        "sec_export": "04 Export Data",
        "lbl_output_points": "Output Points",
        "btn_export_csv": "Export CSV",
        "btn_export_png": "Export PNG",
        # Center toolbar & welcome
        "tool_fit": "Fit",
        "tool_pan": "Pan",
        "chk_loupe": "Loupe",
        "welcome_title": "Start with a Plot Image",
        "welcome_subtitle": "Open an image or PDF to digitize plotted curves",
        "welcome_open": "Open Image / PDF…",
        "welcome_paste": "Paste Image  {accel}+V",
        "welcome_footer": "Calibrate Axes  →  Trace Curve  →  Export Data",
        # Preview pane
        "preview_title": "Data Preview",
        "preview_total": "{count} pts",
        "preview_empty": "Sampled points appear here after tracing",
        "preview_sample": "Sample",
        "preview_precision": "12 sig. figs",
        "col_index": "#",
        "preview_dirty": "Guides changed — run Auto Trace before exporting",
        "preview_waiting": "Shows first, middle, and last points · matches CSV",
        "preview_invalid": "Enter valid axis bounds & point count; Log10 requires > 0",
        "preview_too_few": "Need at least 2 valid curve points",
        "preview_range_err": "Coordinates out of finite range",
        "preview_scale_log": "Log10",
        "preview_scale_lin": "Linear",
        "preview_summary": (
            "X: {xs} {xmin}..{xmax}   Y: {ys} {ymin}..{ymax}   "
            "Showing {shown} / {total} pts · matches CSV"
        ),
        "preview_error": "Enter an integer between 2 and 1000",
        # Status & footer
        "btn_finish": "Done (Esc)",
        "status_bar": "Mode: {mode}  |  {hint}",
        "mode_browse": "Browse",
        "mode_roi": "Calibrate",
        "mode_seed": "Add Guides",
        "mode_manual": "Edit Anchors",
        "mode_trim": "Trim Ends",
        "mode_pan": "Pan",
        "coord_px": "px  {x}, {y}",
        "coord_phys": "X {xv:.6g}, Y {yv:.6g}  |  px {x}, {y}",
        "loupe_banner": "4× Loupe · Crosshair",
        "legend_seed": "● Guides (Green)",
        "legend_manual": "◆ Anchors (Yellow)",
        "legend_final": "━ Final (Red)",
        "legend_raw": "┄ Auto (Orange)",
        # Workflow prompts
        "wf_open_title": "Open Plot Image",
        "wf_open_hint": "Click Open File or paste a screenshot from clipboard.",
        "wf_open_action": "Open Image / PDF…",
        "wf_open_canvas": "Open a file or paste a screenshot from clipboard",
        "wf_roi_title": "01 Calibrate Plot Area",
        "wf_roi_hint": "Click bottom-left then top-right corner, and enter axis values.",
        "wf_roi_action": "01 Select Plot Area",
        "wf_roi_canvas_1": "01 Calibrate (1/2): Click bottom-left corner of plot",
        "wf_roi_canvas_2": "01 Calibrate (2/2): Click top-right corner of plot",
        "wf_roi_canvas_idle": "Click 'Select Plot Area' on the left to continue",
        "wf_roi_action_1": "Click bottom-left corner",
        "wf_roi_action_2": "Click top-right corner",
        "wf_review_title": "01 Review Calibration",
        "wf_review_hint": "Edit axis values or Log10 toggles without losing the curve.",
        "wf_review_action": "02 Next: Add Guides",
        "wf_review_canvas": "01 Review axis bounds · changes update preview & export",
        "wf_manual_empty_title": "03 Manual Refinement",
        "wf_manual_empty_hint": "Place at least two yellow anchors, or switch to Auto Trace.",
        "wf_manual_empty_action": "Click plot to add yellow anchors",
        "wf_manual_empty_canvas": "At least 2 yellow anchors define a curve",
        "wf_seed_empty_title": "02 Add Guide Points",
        "wf_seed_empty_hint": "Verify axis bounds, then place green guides along the curve.",
        "wf_seed_empty_action": "02 Next: Add Guides",
        "wf_seed_empty_canvas": "Set axis bounds, then place green guide points",
        "wf_seed_picking_action": "Click curve to add green guides",
        "wf_seed_picking_canvas": "Click along the target curve to place green guides",
        "wf_trace_title": "02 Auto Trace",
        "wf_trace_hint": "Add extra guides around crossings, then click Auto Trace.",
        "wf_trace_action": "02 Auto Trace Curve",
        "wf_trace_canvas": "Place guides on the same curve · {count} guide(s)",
        "wf_manual_title": "03 Refine & Export",
        "wf_manual_hint": "Drag yellow anchors for live red-curve updates, then export.",
        "wf_manual_action": "04 Export CSV…",
        "wf_manual_canvas": "Click or drag yellow anchors · red curve updates live",
        "wf_check_title": "03 Review Trace",
        "wf_check_hint": "Export directly if accurate, or refine deviations with yellow anchors.",
        "wf_check_action": "03 Refine with Anchors",
        "wf_check_canvas": "Trace complete · inspect red curve, refine, or export",
        "wf_pan_canvas": "Hold left button and drag to pan · Esc to finish",
        "wf_trim_canvas": "Click or drag left/right trim lines on plot · Esc to finish",
        # Runtime status & dialogs
        "status_init": "Open an image or PDF, then calibrate the plot area.",
        "status_loading": "Loading file…",
        "status_pdf_cancelled": "PDF open cancelled.",
        "status_open_failed": "Could not open file. Please choose another.",
        "status_opened": "Opened {filename} ({w}×{h}). Click the bottom-left plot corner.",
        "status_clipboard_empty": "No image in clipboard. Copy a screenshot or image first.",
        "status_reset": "Curve reset. Please re-select the plot area.",
        "status_roi_start": "Click bottom-left then top-right corner; wheel to zoom, right-drag to pan.",
        "status_roi_small": "Plot area is too small; please click a different top-right corner.",
        "status_roi_first": "Bottom-left corner recorded. Now click the top-right corner.",
        "status_roi_done": "Plot area calibrated. Enter axis values, then add green guides in 02.",
        "status_roi_1": "First corner placed. Click the opposite plot corner to complete calibration.",
        "status_seed_start": (
            "Click green guides along the target curve; add points around crossings, then Auto Trace."
        ),
        "status_seed_added": "{count} guide(s) placed. Click Auto Trace to extract curve.",
        "status_seed_undo": "Undid last guide point ({count} remaining).",
        "status_seed_clear": "Cleared all green guide points.",
        "status_manual_start": (
            "Click to add yellow anchors, drag to adjust, Delete to remove. Curve updates live."
        ),
        "status_manual_added": "{count} yellow anchor(s) active; drag to adjust smoothly.",
        "status_manual_updated": "Yellow anchor updated; drag to adjust for live red-curve updates.",
        "status_manual_undo": "Undid last anchor edit; red curve refreshed.",
        "status_manual_clear": "Cleared yellow anchors; restored automatic trace.",
        "status_manual_deleted": "Deleted selected yellow anchor; red curve refreshed.",
        "status_trim_start": "Click or drag on the plot to set curve start/end X bounds; Esc to finish.",
        "status_trim_updated": "Trimmed curve X range; preview and export updated live.",
        "status_trim_reset": "Cleared X trim bounds; restored full curve range.",
        "status_seeds_synced": "{count} guide(s) placed. Click Auto Trace to apply.",
        "status_trace_done": (
            "Auto trace complete: {pts} pts through {guides} guide(s). "
            "Go to 04 Export, or refine in 03 if needed."
        ),
        "status_csv_done": "CSV exported: {path} ({count} pts)",
        "status_png_done": "Overlay PNG exported: {path}",
        "status_copied": "Copied {count} pts to clipboard (paste directly into Excel / Origin).",
        "status_sample_loaded": (
            "Loaded sample B-H plot (X: 0–1000, Y: 0–1.6). Click bottom-left plot corner."
        ),
        "dlg_copy_err": "Clipboard Copy Failed",
        "dlg_trim_invalid": "Trim X bounds must be finite numbers (and > 0 for Log10 X).",
        "dlg_precision_err": "X range and point count produce duplicate X values; reduce points or widen X.",
        "dlg_webview2_missing": (
            "Microsoft Edge WebView2 Runtime is required to run Curve Digitizer.\n\n"
            "Please install the official Microsoft Edge WebView2 Runtime and relaunch."
        ),
        "status_review": (
            "Visual review fixture · calibrated / traced / {anchors} anchors / "
            "preview {shown} of {total} pts"
        ),
        # Dialog titles & messages
        "dlg_open_title": "Open Curve Image or PDF",
        "dlg_open_filter": "Images / PDF",
        "dlg_all_files": "All Files",
        "dlg_pdf_title": "PDF Page Number",
        "dlg_pdf_prompt": "This PDF has {pages} pages. Enter page number:",
        "dlg_open_err": "Open Failed",
        "dlg_paste_err": "Paste Failed",
        "dlg_clipboard_empty": "No image or image file found on the clipboard.",
        "dlg_notice": "Notice",
        "dlg_need_image": "Please open an image or PDF first.",
        "dlg_need_roi": "Please calibrate the plot area first.",
        "dlg_need_trace_inputs": "Please open a file, calibrate the plot area, and add green guides first.",
        "dlg_axis_err": "Axis Error",
        "dlg_axis_invalid": "Please enter valid finite X/Y ranges (min != max).",
        "dlg_logx_err": "Log10 X requires Xmin > 0 and Xmax > 0.",
        "dlg_logy_err": "Log10 Y requires Ymin > 0 and Ymax > 0.",
        "dlg_param_range": "Tolerance must be 5–200 and search window must be 3–300 px.",
        "dlg_trace_err": "Tracing Failed",
        "err_invalid_roi": "Plot area must have positive width and height inside the image.",
        "err_guides_outside_roi": "Guide points must lie inside the calibrated plot area.",
        "err_no_continuous_path": (
            "No continuous curve found between guides. Add points near bends or crossings, "
            "or adjust tolerance and search window."
        ),
        "dlg_npts_range": "Output points must be between 2 and 10000.",
        "dlg_output_err": "Output Parameter Error",
        "dlg_dirty_export": "Guides changed. Run Auto Trace again before exporting.",
        "dlg_no_points": "No curve points available to export.",
        "dlg_confirm_title": "Confirm Clear",
        "dlg_confirm_roi": (
            "Re-selecting the plot area will clear existing guides, trace, and anchors. Continue?"
        ),
        "dlg_confirm_reset": (
            "Restarting the current image will clear calibration, guides, trace, and anchors. Continue?"
        ),
        "dlg_confirm_clear_seeds": "Clear all placed guide points?",
        "dlg_csv_err": "CSV Export Failed",
        "dlg_png_err": "Overlay Export Failed",
        "dlg_help_title": "Quick Guide",
        "dlg_help_body": (
            "Open File: Top-left button or center welcome card (Ctrl+O / Cmd+O).\n"
            "01 Calibration: Click bottom-left and top-right corners, enter X/Y bounds and Log10 toggles.\n"
            "02 Trace Curve: Place green guides along one curve, then click Auto Trace.\n"
            "03 Refine Curve: Add or drag yellow anchors for instant PCHIP updates (optional).\n"
            "04 Export Data: Export CSV, ANSYS Maxwell TAB, or source-resolution overlay PNG.\n"
            "Click section headers to jump between steps; returning to 01 preserves your curve.\n\n"
            "Mouse wheel zooms at cursor; right/middle-drag pans; Ctrl+0 fits to window.\n"
            "Loupe magnifier tracks cursor while picking; Esc exits picking mode.\n"
            "Ctrl+V pastes clipboard images; Ctrl+E exports CSV."
        ),
        "dlg_dashed_title": "Dashed / Broken Curves",
        "dlg_dashed_body": (
            "Calibrate axes first, then zoom in closely.\n\n"
            "Short gaps: Place green guides on visible dashes of the same curve and run Auto Trace. "
            "Avoid clicking blank space or gridlines.\n\n"
            "Long gaps or jumping onto adjacent lines: Go directly to 03 Refine Curve and place yellow "
            "anchors at the center of each visible dash (at least 2 points). PCHIP connects them smoothly "
            "without overshoot. Add more points along sharp bends.\n\n"
            "Note: Segments across blank gaps are interpolated estimates, not measured vendor points. "
            "Verify the red overlay and preview table before exporting."
        ),
        # Maxwell TAB export strings
        "tab_button": "Maxwell TAB",
        "tab_menu": "Export Maxwell TAB…",
        "tab_help_menu": "Maxwell TAB Help",
        "tab_title": "Export Maxwell B-H TAB — X=H, Y=B",
        "tab_filetype": "Maxwell B-H TAB",
        "tab_error": "TAB Export Failed",
        "tab_invalid": "At least two points with finite coordinates are required.",
        "tab_success": "TAB exported: {path} ({count} pts; X=H, Y=B; units unchanged)",
        "tab_help": (
            "Two numeric columns: H first (X), B second (Y), separated by tabs. "
            "No header, no unit text, and no UTF-8 BOM. Values match corrected CSV data.\n\n"
            "Maxwell: Material > Relative Permeability: Nonlinear > B-H Curve > Import Dataset. "
            "Match H/B units to the plot (for example A/m and T). "
            "No automatic unit conversion, axis swap, or (0,0) origin insertion is performed. "
            "For normal first-quadrant magnetization curves, review the required (0,0) origin separately."
        ),
    },
    "zh": {
        "app_title": "Curve Digitizer v{version} - 工程曲线数字化工作台 (CSV / Maxwell TAB)",
        "brand_subtitle": "工程工作台 · 曲线提取",
        "lang_toggle": "EN",
        # Menus
        "menu_file": "文件",
        "menu_open": "打开文件…",
        "menu_paste": "粘贴图片",
        "menu_recent": "最近打开",
        "menu_recent_empty": "暂无最近文件",
        "menu_reset": "重新开始当前图片",
        "menu_exit": "退出",
        "menu_view": "视图",
        "menu_fit": "适应窗口",
        "menu_actual": "原始大小 1:1",
        "menu_language": "语言 / Language",
        "menu_lang_en": "English",
        "menu_lang_zh": "简体中文",
        "menu_actions": "操作",
        "menu_next": "下一步",
        "menu_next_accel": "Enter（画布）",
        "menu_finish": "结束点选",
        "menu_help": "帮助",
        "menu_help_guide": "操作说明",
        "menu_help_dashed": "虚线 / 断点曲线",
        # Sidebar sections & controls
        "sec_open": "打开图片 / PDF",
        "btn_open": "打开文件…",
        "btn_paste": "粘贴",
        "file_none": "未打开文件",
        "clipboard_image": "剪贴板图片",
        "sec_cal": "01 坐标标定",
        "btn_roi": "选择绘图区",
        "cal_done": "✔ 已标定",
        "cal_none": "未标定",
        "corner_bl": "左下角",
        "corner_tr": "右上角",
        "chk_logx": "X 对数",
        "chk_logy": "Y 对数",
        "sec_trace": "02 曲线提取",
        "seed_count": "引导点 {count}{dirty}",
        "btn_add_seed": "添加引导点",
        "btn_auto_trace": "自动提取",
        "chk_dark": "黑 / 灰曲线模式",
        "chk_smooth": "自动平滑",
        "chk_bound_guides": "仅在首末引导点间提取",
        "lbl_tolerance": "颜色容差",
        "lbl_window": "搜索窗口",
        "btn_undo_seed": "撤销引导点",
        "btn_clear_seed": "清空引导点",
        "sec_manual": "03 曲线校正",
        "manual_count": "校正点 {count}",
        "btn_add_manual": "添加校正点",
        "btn_undo_manual": "撤销",
        "chk_prefer_manual": "启用",
        "lbl_method": "校正方式",
        "method_smooth": "平滑（保形）",
        "method_linear": "线性",
        "lbl_radius": "局部过渡范围",
        "btn_delete_point": "删除选中点",
        "btn_clear_manual": "清空校正",
        "lbl_trim_x": "首尾范围",
        "btn_trim_ends": "裁剪首尾",
        "btn_reset_trim": "重置裁剪",
        "sec_export": "04 数据导出",
        "lbl_output_points": "输出点数",
        "btn_export_csv": "导出 CSV",
        "btn_export_png": "导出 PNG",
        # Center toolbar & welcome
        "tool_fit": "适应窗口",
        "tool_pan": "平移",
        "chk_loupe": "放大镜",
        "welcome_title": "从一张曲线图开始",
        "welcome_subtitle": "导入曲线图片或 PDF，开始提取数据",
        "welcome_open": "打开图片 / PDF…",
        "welcome_paste": "粘贴图片  {accel}+V",
        "welcome_footer": "标定坐标  →  提取曲线  →  导出数据",
        # Preview pane
        "preview_title": "数据预览",
        "preview_total": "{count} 点",
        "preview_empty": "提取后显示抽样数据",
        "preview_sample": "抽看",
        "preview_precision": "12 位有效数字",
        "col_index": "序号",
        "preview_dirty": "引导点已变化，请重新自动提取后核对数据",
        "preview_waiting": "提取后显示首点、中间点和末点 · 与 CSV 一致",
        "preview_invalid": "请填写有效的坐标和输出点数；对数轴范围需大于 0",
        "preview_too_few": "有效曲线点不足，请补充点或启用校正",
        "preview_range_err": "坐标超出有效范围",
        "preview_scale_log": "Log10",
        "preview_scale_lin": "线性",
        "preview_summary": (
            "X：{xs} {xmin}～{xmax}   Y：{ys} {ymin}～{ymax}   "
            "预览 {shown} / {total} 点 · 与 CSV 一致"
        ),
        "preview_error": "请输入 2～1000 的整数",
        # Status & footer
        "btn_finish": "退出模式 Esc",
        "status_bar": "当前模式：{mode}  |  {hint}",
        "mode_browse": "浏览",
        "mode_roi": "标定绘图区",
        "mode_seed": "添加引导点",
        "mode_manual": "编辑校正点",
        "mode_trim": "裁剪首尾",
        "mode_pan": "拖动平移",
        "coord_px": "像素  {x}, {y}",
        "coord_phys": "X {xv:.6g}, Y {yv:.6g}  |  像素 {x}, {y}",
        "loupe_banner": "4× 放大镜 · 十字落点",
        "legend_seed": "● 引导点（绿）",
        "legend_manual": "◆ 校正点（黄）",
        "legend_final": "━ 最终曲线（红）",
        "legend_raw": "┄ 自动结果（橙虚）",
        # Workflow prompts
        "wf_open_title": "文件 打开曲线图片",
        "wf_open_hint": "点击左上角或中央的打开按钮，也可粘贴截图。",
        "wf_open_action": "文件 打开图片 / PDF…",
        "wf_open_canvas": "先打开图片，或按 Ctrl+V 粘贴截图",
        "wf_roi_title": "01 标定绘图区",
        "wf_roi_hint": "依次点击绘图区左下角、右上角，再填写坐标值。",
        "wf_roi_action": "01 开始标定绘图区",
        "wf_roi_canvas_1": "01 标定（1/2）：请点击绘图区左下角",
        "wf_roi_canvas_2": "01 标定（2/2）：请点击绘图区右上角",
        "wf_roi_canvas_idle": "点击左侧“选择绘图区”继续",
        "wf_roi_action_1": "请在图上点左下角",
        "wf_roi_action_2": "请在图上点右上角",
        "wf_review_title": "01 检查坐标标定",
        "wf_review_hint": "可修改坐标和 Log10 设置；返回此步骤会保留曲线。重新选区将清空点和曲线。",
        "wf_review_action": "02 下一步：添加引导点",
        "wf_review_canvas": "01 检查左下 / 右上坐标 · 修改数值后可重新导出",
        "wf_manual_empty_title": "03 手工校正",
        "wf_manual_empty_hint": "先添加至少两个黄色点，或返回追踪页自动提取。",
        "wf_manual_empty_action": "请在图上添加黄色点",
        "wf_manual_empty_canvas": "至少两个黄色点可以构成曲线",
        "wf_seed_empty_title": "02 添加引导点",
        "wf_seed_empty_hint": "确认两角坐标与 Log10 设置，再沿目标曲线连续选点。",
        "wf_seed_empty_action": "02 下一步：添加引导点",
        "wf_seed_empty_canvas": "填写坐标后，添加绿色引导点",
        "wf_seed_picking_action": "请在图上添加绿色点",
        "wf_seed_picking_canvas": "沿目标曲线点击，添加绿色引导点",
        "wf_trace_title": "02 自动追踪",
        "wf_trace_hint": "继续添加引导点，交叉处前后各补一点。准备好后提取。",
        "wf_trace_action": "02 自动提取曲线",
        "wf_trace_canvas": "沿同一条曲线选点 · 已有 {count} 个引导点",
        "wf_manual_title": "03 校正与导出",
        "wf_manual_hint": "拖动黄色点后红线立即更新。检查满意即可导出。",
        "wf_manual_action": "04 导出 CSV…",
        "wf_manual_canvas": "点击或拖动黄色点校正 · 红线实时更新",
        "wf_check_title": "03 检查提取结果",
        "wf_check_hint": "红线贴合后可直接导出；有偏差可进入黄色点校正。",
        "wf_check_action": "03 进入黄色点校正",
        "wf_check_canvas": "提取完成 · 检查红线，校正或导出",
        "wf_pan_canvas": "按住左键拖动平移 · Esc 结束",
        "wf_trim_canvas": "点击或拖动图上左右裁剪线限定首尾 · Esc 结束",
        # Runtime status & dialogs
        "status_init": "打开图片或 PDF，然后标定绘图区。",
        "status_loading": "正在载入文件…",
        "status_pdf_cancelled": "已取消打开 PDF。",
        "status_open_failed": "未能打开文件，可重新选择。",
        "status_opened": "已打开 {filename}（{w}×{h}）。请点击绘图区左下角。",
        "status_clipboard_empty": "剪贴板中没有图片。请先复制截图或图片，再粘贴。",
        "status_reset": "已重置曲线，请重新标定绘图区。",
        "status_roi_start": "请依次点击绘图区左下角、右上角；滚轮放大，右键拖动平移。",
        "status_roi_small": "绘图区宽高过小，请重新选择右上角。",
        "status_roi_first": "已记录左下角，现在点击右上角。",
        "status_roi_done": "标定完成。填写两角坐标，再到“02 曲线提取”添加引导点。",
        "status_roi_1": "已放置第 1 个角点，请点击对角完成绘图区标定。",
        "status_seed_start": "连续点选同一条曲线的绿色引导点；交叉前后各补一点，完成后点击自动提取。",
        "status_seed_added": "已放置 {count} 个引导点，点击「自动提取」生成曲线。",
        "status_seed_undo": "已撤销上一个引导点（当前 {count} 个）。",
        "status_seed_clear": "已清空全部绿色引导点。",
        "status_manual_start": "点击添加黄色点，拖动可修改；Delete 删除选中点。红色曲线和导出数据同步更新。",
        "status_manual_added": "已有 {count} 个黄色校正锚点，可拖动平滑调整。",
        "status_manual_updated": "黄色点已更新；拖动可调整，红线实时刷新。",
        "status_manual_undo": "已撤销上一步校正，红线已刷新。",
        "status_manual_clear": "已清空黄色点，恢复自动追踪结果。",
        "status_manual_deleted": "已删除黄色点，红线已刷新。",
        "status_trim_start": "在图上点击或拖动左右边界线裁剪曲线首尾；也可直接输入起止 X。",
        "status_trim_updated": "已更新曲线首尾裁剪范围，红线与预览实时刷新。",
        "status_trim_reset": "已重置首尾裁剪，恢复完整曲线范围。",
        "status_seeds_synced": "已有 {count} 个引导点。点击自动提取以应用新约束。",
        "status_trace_done": (
            "自动提取完成：{pts} 个像素列点，经过 {guides} 个引导点。"
            "可直接去 04 导出，或在 03 按需校正裁剪。"
        ),
        "status_csv_done": "CSV 已导出：{path}（{count} 点）",
        "status_png_done": "叠加预览已导出：{path}",
        "status_copied": "已复制 {count} 个数据点到剪贴板（可直接粘贴到 Excel / Origin）。",
        "status_sample_loaded": "已载入内置示例 B-H 曲线（X: 0～1000，Y: 0～1.6）。请点击绘图区左下角。",
        "dlg_copy_err": "复制失败",
        "dlg_trim_invalid": "首尾裁剪范围须为有效数值（Log10 X 轴要求 > 0）。",
        "dlg_precision_err": "当前 X 范围与点数会产生重复 X 值，请减少输出点数或放宽 X 范围。",
        "dlg_webview2_missing": (
            "运行 Curve Digitizer 需要 Microsoft Edge WebView2 Runtime。\n\n"
            "请先安装微软官方 Edge WebView2 运行时后重新启动本程序。"
        ),
        "status_review": "视觉对照样例 · 已标定 / 已提取 / {anchors} 个校正点 / 预览 {shown} / {total} 点",
        # Dialog titles & messages
        "dlg_open_title": "打开曲线图片或 PDF",
        "dlg_open_filter": "图片 / PDF",
        "dlg_all_files": "所有文件",
        "dlg_pdf_title": "PDF 页码",
        "dlg_pdf_prompt": "PDF 共 {pages} 页，请输入页码：",
        "dlg_open_err": "打开失败",
        "dlg_paste_err": "粘贴失败",
        "dlg_clipboard_empty": "剪贴板中没有可用的图片或图片文件。",
        "dlg_notice": "提示",
        "dlg_need_image": "请先打开图片或 PDF",
        "dlg_need_roi": "请先标定绘图区",
        "dlg_need_trace_inputs": "请先打开图、标定绘图区，并添加绿色引导点",
        "dlg_axis_err": "坐标错误",
        "dlg_axis_invalid": "请输入有效的 X/Y 范围",
        "dlg_logx_err": "Log X 要求 Xmin/Xmax > 0",
        "dlg_logy_err": "Log Y 要求 Ymin/Ymax > 0",
        "dlg_param_range": "容差应为 5～200，搜索窗口应为 3～300 px。",
        "dlg_trace_err": "提取失败",
        "err_invalid_roi": "绘图区必须有宽度和高度，且位于图片内。",
        "err_guides_outside_roi": "请在绘图区内添加引导点。",
        "err_no_continuous_path": "两引导点之间未找到连续曲线，请在弯曲或交叉处补点，或调整容差/搜索窗口。",
        "dlg_npts_range": "输出点数应为 2～10000",
        "dlg_output_err": "输出参数错误",
        "dlg_dirty_export": "引导点已变化，请先重新自动提取，再导出。",
        "dlg_no_points": "没有可导出的曲线点",
        "dlg_confirm_title": "确认清空",
        "dlg_confirm_roi": "重新选择绘图区将清空当前引导点、提取曲线和校正点，是否继续？",
        "dlg_confirm_reset": "重新开始当前图片将清空标定、引导点、曲线与校正点，是否继续？",
        "dlg_confirm_clear_seeds": "确定要清空全部绿色引导点吗？",
        "dlg_csv_err": "CSV 导出失败",
        "dlg_png_err": "预览导出失败",
        "dlg_help_title": "操作说明",
        "dlg_help_body": (
            "打开图片：左上角或画布中央；Ctrl+O。\n"
            "01 标定：点击左下角、右上角，填写坐标和对数轴。\n"
            "02 追踪：沿同一曲线添加绿色点，再自动提取。\n"
            "03 校正：添加或拖动黄色点，红线立即刷新（可选）。\n"
            "04 导出：红线满意后导出 CSV、Maxwell TAB 或叠加预览。\n"
            "左侧编号可切换步骤；返回 01 不会清空曲线。\n\n"
            "滚轮放大，右/中键拖动平移。Ctrl+0 适应窗口。\n"
            "点选时显示局部放大镜，Esc 结束点选。\n"
            "Ctrl+V 粘贴截图；Ctrl+E 导出 CSV。"
        ),
        "dlg_dashed_title": "虚线 / 断点曲线",
        "dlg_dashed_body": (
            "先标定坐标，再放大查看。\n\n"
            "短缺口：在同一条虚线的可见线段上放绿色引导点，再自动提取。不要点在空白或网格上。\n\n"
            "长断点或容易跳线：可直接进入 03 曲线校正，在每段虚线中心放黄色点；"
            "至少两点即可按现有保形插值连接。弯曲处多放点。已有大段错误红线时，"
            "先用“文件 → 重新开始当前图片”清除并重新标定，避免保留错误尾段。\n\n"
            "黄色点连接的是人工估计的连续曲线，不是断点区实测值。"
            "核对红线和数据后再导出。单纯增大搜索窗口可能跳到相邻曲线。"
        ),
        # Maxwell TAB export strings
        "tab_button": "Maxwell TAB",
        "tab_menu": "导出 Maxwell TAB…",
        "tab_help_menu": "Maxwell TAB 说明",
        "tab_title": "导出 Maxwell B-H TAB — X=H，Y=B",
        "tab_filetype": "Maxwell B-H TAB",
        "tab_error": "TAB 导出失败",
        "tab_invalid": "需要至少两个坐标为有限数值的曲线点。",
        "tab_success": "TAB 已导出：{path}（{count} 点；X=H，Y=B；单位不变）",
        "tab_help": (
            "两列纯数值：第一列 H（X），第二列 B（Y），以制表符分隔。"
            "不写表头或单位文字，数值与校正后的 CSV 一致。\n\n"
            "Maxwell：材料 > 相对磁导率：Nonlinear > B-H Curve > Import Dataset。"
            "H/B 单位需与原图一致（例如 A/m 和 T）。"
            "不自动换算单位、交换坐标轴或补充原点。"
            "普通第一象限磁化曲线所需的 (0,0) 原点需另行核对。"
        ),
    },
}


def normalize_language(lang):
    """Normalize a language tag to 'en' or 'zh'."""
    if not lang:
        return None
    low = str(lang).strip().lower()
    if low.startswith("zh"):
        return "zh"
    if low.startswith("en"):
        return "en"
    return None


def detect_default_language():
    """Choose default language from env override or system locale."""
    env_lang = normalize_language(os.environ.get("CURVE_DIGITIZER_LANG"))
    if env_lang:
        return env_lang
    for env_key in ("LC_ALL", "LC_MESSAGES", "LANG"):
        detected = normalize_language(os.environ.get(env_key))
        if detected:
            return detected
    try:
        sys_locale = locale.getlocale()[0]
    except (ValueError, OSError):
        sys_locale = None
    return "zh" if normalize_language(sys_locale) == "zh" else "en"


def tr(lang, key, **values):
    """Look up a localized string for ``lang`` ('en' or 'zh')."""
    table = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    text = table[key]
    return text.format(**values) if values else text


def method_code(display_value):
    """Map any localized interpolation display string to canonical 'smooth' or 'linear'."""
    val = str(display_value).strip().lower()
    if val in ("linear", "线性") or val.startswith("linear") or val.startswith("线性"):
        return "linear"
    return "smooth"


def method_choices(lang):
    """Return localized interpolation choices in canonical order (smooth, linear)."""
    return [tr(lang, "method_smooth"), tr(lang, "method_linear")]
