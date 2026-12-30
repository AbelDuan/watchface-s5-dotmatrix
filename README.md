# Xiaomi Watch S5 — Garmin 风格点阵表盘（v48）

小米手表 S5 点阵表盘，Garmin 风格，带 7 个原生点击跳转热区。这个仓库包含**最终构建脚本、全部图像资源、Lua 逻辑、可重新打包的 bin 与预览图**，换一台机器也能直接改、直接重出 bin。

![正常屏预览](dist/previews/watchface-v48-actual-normal-480.png)
![AOD 预览](dist/previews/watchface-v48-actual-aod-480.png)

- 下载成品：[`dist/watchface-s5-v48-garmin.bin`](dist/watchface-s5-v48-garmin.bin)
- 正常屏大图：[`dist/previews/watchface-v48-actual-normal.png`](dist/previews/watchface-v48-actual-normal.png)
- AOD 大图：[`dist/previews/watchface-v48-actual-aod.png`](dist/previews/watchface-v48-actual-aod.png)

> 预览图使用 2026-12-30 15:30 的当前天气样例：23°C、多云/阴、低 17°C、高 22°C、风 1 N、AQI 46；步数、睡眠等其余数据为示例值。

## 设计要点

- 无外圈圆；60 个刻度，每 5 格一个主刻度；四个梯形外缘到 `r=238.0`。刻度与四向主刻度使用和顶部大温度相同的 `DATA_WHITE (160,160,157)`。
- 顶部天气：天气图标、当前温度、右侧两行低/高温度、下方风速。整个模块按**实际可见墨迹边界**水平居中（天气图标 alpha 边界、当前温度、L/H 两行和风速一起算），不再只按字体排布宽度估算。当前天气样例下可见范围 `x=116..365`，中心 `240.5`（屏幕中心 `240`）。
- 天气详情行：左侧紫外线（太阳图标）、中间日出/日落、右侧空气质量（叶子图标）；沿用之前设计好的 `ic_sun.png` 与 `ic_leaf.png`。紫外线与空气质量分组按“图标 + 数值”的整体宽度居中，分组中心分别为 `90` 与 `390`（不再按四个图标等距排）。
- 时间组中心 `y≈226`；日期块顺序为星期 / 日期 / 农历。
- 底部：
  - 左圆睡眠：底色 `(158,158,156)`，显示 `7.2` 和月亮；
  - 右圆心率：底色为参考图的橙红 `(248,117,10)`，显示 `78`，心形图标为 `(216,64,4)`；
  - 圆内数值与睡眠月亮统一使用暖灰 `(96,96,94)`，不再用近黑；
  - 两圆为背景静态底色，直径 70，圆心在 `(136,368)` 与 `(344,368)`；
  - 圆内数字字体为 23px / 字重 400；
  - 中心三行：海拔（空心山形图标 + 数字）、卡路里（空心火焰图标 + 数字）、步数（脚印图标 + 数字），字体 18.5px / 字重 500 / 字距 0.2；
  - 三行每行按“图标 + 5px + 当前数字实际宽度”计算总宽，并令左缘位于 `240 - 总宽/2`，位数变化时每行独立水平居中；
  - 基准线：海拔 366、卡路里 393、步数 421。
- 电量条位于 `y=50`，下移 8px，给顶部系统音乐/通知图标留出空隙。
- 秒针只在正常屏显示；AOD 保留原生小时/分钟、电量与其余数据，不显示秒针。
- 秒针直角箭头两条边各加长 50%（apex 仍在 222.7，两边由 6/6 变为 9/9）。
- 红色统一：冒号、秒针、心率爱心、低电量条使用参考照片爱心红 `(216,64,4)`；心率圆底色使用橙红 `(248,117,10)`。
- 电量只剩一格（`lit==1`）时该格改用 `bar_red.png`，AOD 同样生效。
- AOD：静态 `bg.png` + 原生 ImageNumber 时间 + `aod_overlay.lua` 实时叠加层；覆盖天气、日期、农历、星期、日出日落、UV/空气、电量、睡眠、心率、海拔、卡路里、步数。

## 交互跳转

正常屏包含 7 个原生按钮动作热区（全透明 PNG + 表 9 动作记录）：

| 热区 | EasyFace 动作 | 实际动作码（6 字节） | 跳转 |
|---|---|---|---|
| 顶部天气模块 | `weather` | `313005001302` | 天气 |
| 右侧日历/星期/日期/农历 | `calendar` | `343101005304` | 日历 |
| 中间时间·小时 | `timer` | `313201006302` | 倒计时 |
| 中间时间·分钟 | `stopwatch` | `313301000302` | 秒表 |
| 左下睡眠圆 | `sleep` | `38000100c300` | 睡眠 |
| 右下心率圆 | `hrm` | `350001005300` | 心率 |
| 底部中间海拔/卡路里/步数 | `steps` | `310001003301` | 活力指标 |

动作码来自 EasyFace 4.23 的 `RedmiWatch4ActionPacker`（WatchType 562 = 小米手表 S5）。`vitality`（`353601006303`）进入的是元气值，不要用于这里。

表 9 每行 `<IIII>(0x09000000+i, 0, payload_off, 56)`；56 字节 payload 中 `[0:2]` 是动作码前 2 字节、`[40:44]` 是后 4 字节、`[48:52]` 是透明热区图 uid、`[52:56]` 是 u16 宽高；表 0 中增加 `target=0x09...` 的 16 字节布局载荷（target, u16 x, u16 y, 0, 0）。

## 数据源

| 数据 | dataman key | 解码 |
|---|---|---|
| 步数 | `healthStepCount` | `floor(v/256)` |
| 卡路里 | `healthCalorieValue` | `floor(v/256)` |
| 海拔 | `systemSensorFusionAltitude` | `floor(v/256)` |
| 睡眠 | `healthSleepDuration` | `v/256.0` 小时，一位小数 |
| 心率 | `healthHeartRate` | `floor(v/256)` BPM |
| 温度/今日最低/最高 | `weatherCurrentTemperature` 等 | 有符号 Q8，`v/256` |
| 紫外线 | `weatherCurrentUVIndex` | `floor(v/256)`，显示 0–99 |
| 空气质量 | `weatherCurrentAirQualityIndex` | `floor(v/256)`，显示 0–999 |
| 日出/日落 | `weatherCurrentSunRise*` / `SunSet*` | `floor(v/256)` |
| 电量 | `systemStatusBattery` | `floor(v/256)` |

## 重新生成 / 修改

依赖：

- Python 3.10+，安装 `pip install -r requirements.txt`
- `lua5.3`（仅用于把 Lua 场景转成预览；打包本身不依赖 Lua）
- 仓库自带 `assets/MiSansVF.ttf`，无需系统安装字体
- Linux 下安装 `libcairo2`（cairosvg 需要）

```bash
./build.sh
```

它会依次：

1. `build_face_v48.py`：生成 `face_v48/`（220 个 PNG + `daymatter.lua` + `aod_overlay.lua`，共 222 个文件）。
2. `make_preview_v48.py`：用 `lua5.3` 运行 mock 场景，输出 `dist/previews/` 的正常屏/AOD 预览。
3. `pack_v48.py`：输出 `dist/watchface-s5-v48-garmin.bin`。

GitHub Actions（`.github/workflows/build.yml`）配置了同样的构建流程；推送后在 Actions 页面下载 `watchface-s5-v48-garmin` artifact 即可。

### 常见修改入口

- 颜色、字体、坐标、背景（点阵/刻度/梯形/圆底）：`build_face_v48.py`
- 正常屏 / AOD 运行时逻辑、顶部天气居中、UV/空气行：`lua_v48_template.lua`
- 打包结构（正常屏 + AOD 双屏、原生 ImageNumber、AOD 叠加层、跳转热区、预览缩略图）：`pack_v48.py`
- 预览模拟器：`dump_v48.lua`
- 图标绘制函数：`garmin_style_v21_sketch.py`、`garmin_style_v26_sketch.py`

修改 `lua_v48_template.lua` 后需重新跑 `build_face_v48.py`，把模板中的 `@@...@@` 占位符替换为字形宽度表，再运行预览与打包。

## 打包 / 安装

成品位于 `dist/watchface-s5-v48-garmin.bin`。安装方式与之前一致：

1. 将 bin 传到手机。
2. 打开 AstroBox →「安装表盘」→ 选择 bin。
3. 不要用 `file://` VIEW intent 直接打开 bin，AstroBox 会报“未知资源类型”。

bin 为单文件 S5 双屏格式：正常屏 + AOD 屏。AOD 屏包含 4 个原生 ImageNumber 时分数字和 222 个文件资源的 Lua 叠加层。

## 目录

```
.
├── build_face_v48.py          资源生成 + Lua 生成
├── lua_v48_template.lua       正常屏/AOD 共用模板
├── pack_v48.py                S5 bin 打包器
├── make_preview_v48.py        预览生成
├── dump_v48.lua               Lua 场景导出（mock lvgl/dataman）
├── garmin_style_v21_sketch.py 点阵/图标函数
├── garmin_style_v26_sketch.py 空心山/空心火焰等图标函数
├── wind_lucide.svg            Lucide wind 图标
├── assets/MiSansVF.ttf        渲染用字体
├── face_v48/                  生成的 222 个资源文件
├── dist/                      成品 bin 与预览
└── .github/workflows/build.yml
```

第三方素材与字体归属见 [`NOTICE.md`](NOTICE.md)。
