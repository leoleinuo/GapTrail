# GapTrail Studio

[简体中文指南](https://github.com/leoleinuo/GapTrail/blob/main/docs/studio.zh-CN.md) · [English manual](https://github.com/leoleinuo/GapTrail/blob/main/docs/studio.md) · [Source](https://github.com/leoleinuo/GapTrail)

## 开始使用

1. 把整个 ZIP 解压到可写目录。准备 Python 3.10 及以上、Node.js 20 及以上和 Edge 或 Chrome。发行包内含 Playwright 驱动。
2. Windows 双击 `start-studio.cmd`。其他系统在解压目录执行 `python3 studio.py`。保持终端打开，按 Ctrl+C 停止服务。
3. 选择**工期估算器**，确认需求，填写负责人并检查预算。逐项确认设计和代码，提交构建，运行测试。体验时，20 小时、每天 6 小时应得到 4 个工作日。
4. 验收后创建本地版本。下载产品包并解压，单独打开 `index.html` 就能使用。完整 ZIP 中还有内部记录，公开前请检查。

项目保存在本目录的 `.gaptrail/`。升级或删除文件夹之前，请停止服务并备份该目录。只运行可信代码，使用本机账号保护数据。默认无需 API 密钥、联网或模型。

## Get started

1. Extract the whole ZIP to a writable folder. Install Python 3.10+, Node.js 20+ and Edge or Chrome. The archive includes the Playwright driver.
2. On Windows double-click `start-studio.cmd`. On macOS or Linux run `python3 studio.py` in this folder. Keep the terminal open. Stop the server with Ctrl+C.
3. Choose **Delivery estimator**, approve the requirements, name an owner and review the budget. Confirm the design and tasks, submit the build and run the tests. In review, 20 hours at 6 hours per day should give 4 working days.
4. Accept and create a local release. Unzip the product download and open `index.html`. Review internal records before sharing the entire archive.

Stop Studio and back up `.gaptrail/` in this folder before upgrading or deleting it. Protect your workspace with your OS account. Run only trusted source. An API key, network access and an AI model are optional.

GapTrail is MIT licensed. The bundled playwright-core distribution includes its own LICENSE, NOTICE and ThirdPartyNotices.txt under `node_modules/playwright-core/`.
