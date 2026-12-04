---
name: zheliban-original-document
description: 从浙里办手机当前打开的文档、分享链接、阅读页或 PDF 直链保存服务器提供的原始文档。适用于用户要求 ADB 抓取、捕获或下载浙里办文档原件。
---

# 保存浙里办文档原件

交付服务器返回的文件字节。按用户指定的位置保存，默认放在当前工作目录，以文档标题命名。截图、打印和 OCR 均不能替代原件。

## 取得阅读页

用户给了链接就从链接开始。手机已打开文档时，通过 Android SDK 的 ADB 执行以下操作。

1. 用 `adb devices -l` 选中当前手机，后续命令用 `-s SERIAL` 指定它。若状态为 unauthorized，请用户在手机上允许 USB 调试。Windows 上优先找 PATH、Android SDK 的 platform-tools 或已下载的 platform-tools。
2. 打开当前阅读页右上角「更多」，选择「复制链接」。用 `adb shell uiautomator dump /data/local/tmp/zlb_view.xml` 和 `adb shell cat /data/local/tmp/zlb_view.xml` 读取文本、content-desc 和 bounds，按实际控件中心点击。菜单里的「分享」会打开其他应用，选择「复制链接」即可。
3. 如果 ADB 不能直接读取剪贴板，在手机浏览器打开空白标签页，点入地址栏，全选原有文字，用 `adb shell input keyevent 279` 粘贴一次。重新读取 UI XML，从地址栏 EditText 的 text 属性取完整链接。无需提交搜索。取完返回浙里办。分享参数可能包含会话信息，勿在回复中展开。

## 下载与核对

从技能目录运行 `py scripts/save_pdf.py "<完整链接>" "<目标文件.pdf>"`。用工具传参或 PowerShell 变量传入整个链接，保留查询参数。脚本支持 portal 分享链接里的 goto → zwfw://webview → h5Url、阅读页的 DEFAULT_URL 和直接返回 PDF 的地址。依赖本机 Python 和 PyMuPDF。已存在的目标文件会保留，另选文件名即可。

如果阅读器使用其他方式加载附件，检查该阅读页提供的下载按钮、嵌入文档地址或浏览器正常加载时的文件请求。相对地址按实际页面 URL 解析。对需要登录的页面，使用当前会话提供的官方下载或导出入口。其他格式按实际文件类型保存和打开。仅有页面图片时，说明尚未取得原件，不把重建件作为交付。

用首页标题及可见页数与用户指定的文档核对。扫描版以原件首页画面核对。返回本地文件链接、页数或格式；公开且不含会话参数时可附官方来源。
