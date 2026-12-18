# IELTS 365
静态 PWA，使用 GitHub Pages 的 main 分支根目录发布。学习记录保存在当前来源的浏览器中。设备间迁移请使用档案页的 JSON 备份。个人档案文件可单独导入，成绩与诊断只保存在本机。

## 云端开发与审核
使用 Python 3.12，在仓库根目录运行以下命令。测试使用临时目录和独立的 Chromium 配置，禁止使用真实档案作为样例。

```sh
python3 -m venv /tmp/ielts365-env
source /tmp/ielts365-env/bin/activate
python -m pip install playwright==1.56.0
python -m playwright install --with-deps chromium
python tests/version.py
python tests/browser.py
```

已有 Chromium 时可以跳过浏览器安装，用 CHROMIUM=/usr/bin/chromium python tests/browser.py 测试。预览用 python3 -m http.server 8000 --bind 127.0.0.1，访问 http://localhost:8000/。

1. 从最新 main 创建功能分支。新增离线资源时更新 sw.js 的 files。修改后运行 python tests/version.py --write 生成缓存版本，提交 sw.js 和对应资源。安装失败时旧缓存仍可用。
2. 本地测试后发 PR。GitHub Actions 在 PR 和 main 上复测。等检查通过、仓库所有者明确同意发布后才合并。禁止直接推送 main。此为协作约定，未配置分支保护。
3. 合并到 main 即可能触发 GitHub Pages 发布。main 的检查不能阻止发布。发布后核对线上 sw.js 和页面，验证离线重启，再给已验证的提交打 v1.1.1 等唯一标签。回退用 git revert 创建修复分支，走同一审核流程。
4. 保持站点来源、安装路径和 ielts365-v1 键不变。升级前从档案导出备份到仓库外。应用启动、回到前台、恢复联网及前台每小时检查更新，短时间重复检查会合并。首次从旧版升级仍需关闭所有窗口再打开。

## 隐私与扩展
仓库与站点公开。禁止提交备份、私人笔记、密钥和真实测试数据。不要清理站点数据。services.d.ts 只定义接口，未启用远端请求。未来课程加载失败时回退内置课程，自编课程优先。同步需登录、用户隔离和版本冲突处理。AI 仅发送用户确认的内容，密钥只放服务端。私人响应不得进入离线缓存。

## V1.0.1
保留首周路线、Day 001 详课、20 张词卡和 10 道练习。支持切回以前的学习日、单独导入个人档案和离线打开站点根地址。

## V1.1.0
课程页支持选择 Day 001–365，编辑标题和多行正文。自编课程存于本机，随完整备份迁移。旧版本备份可继续导入，已有自编课程在导入旧格式时保留。

## 独立学习手记

发布后用安卓 Chrome 打开站点下的 `diary/`，等候「离线就绪」并安装到主屏幕。使用旧单文件手记时，先在原文件导出 JSON，再在这里导入。只补缺失日期。原教学应用备份格式不同。两款应用共用站点存储配额，清除站点数据前请分别导出备份。

更新手记后运行 `(cd diary && python ../tests/version.py --write)` 生成缓存版本，用 `python tests/diary.py` 检查安装条件与离线重启。
