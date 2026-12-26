# Xiaomi Watch S5 — Garmin-style dot-matrix watchface (v42)

小米手表 S5 点阵表盘，Garmin 风格。这个仓库包含**最终构建脚本、全部图像资源、Lua 逻辑、可重新打包的 bin 与预览图**，换一台机器也能直接改、直接重出 bin。

![正常屏预览](dist/previews/watchface-v42-actual-normal-480.png)
![AOD 预览](dist/previews/watchface-v42-actual-aod-480.png)

- 下载成品：[`dist/watchface-s5-v42-garmin.bin`](dist/watchface-s5-v42-garmin.bin)
- 正常屏大图：[`dist/previews/watchface-v42-actual-normal.png`](dist/previews/watchface-v42-actual-normal.png)
- AOD 大图：[`dist/previews/watchface-v42-actual-aod.png`](dist/previews/watchface-v42-actual-aod.png)

## 设计要点

- 无外圈圆；60 个刻度，每 5 格一个主刻度；四个梯形外缘到 `r=238.0`。
- 顶部天气：云、当前温度、右侧两行 L/H 温度、下方风速；整组按内容动态居中。
- 时间组中心 `y≈226`；日期块顺序为星期 / 日期 / 农历。
- 日出日落放在同一排，基准线 `y=310`；去掉 UV、空气质量、分隔线。
- 底部：
  - 左圆睡眠（填充色 `(158,158,156)`，与天气图标同灰度）显示 `7.2`（不带 `h`）和月亮；
  - 右圆心率（填充色为参考图的橙红 `(248,117,10)`）显示 `78`；心形图标为参考图的红色 `(216,64,4)`，与圆底区分；
  - 两圆为背景静态底色，直径 70，圆心在 `(136,368)` 与 `(344,368)`；
  - 圆内数字字体为 23px / 字重 400；
  - 中心三行：海拔（空心山形图标 + 数字）、卡路里（空心火焰图标 + 数字）、步数（脚印图标 + 数字），三行字体与日出日落时间一致：`18.5px / 字重 500 / 字距 0.2`；
  - 三行每一行都按 **图标 + 5px 间隙 + 当前数字实际宽度** 动态计算总宽，并令总宽左缘位于 `240 - 总宽/2`；位数变化（2/3/4/5 位）时每行独立保持水平居中；
  - 基准线：海拔 366、卡路里 393、步数 421。步数位置固定，海拔和卡路里上移以拉开间距。
- 秒针只在正常屏显示；AOD 保留原生小时/分钟、电量与其余数据，不显示秒针。
- 秒针直角箭头两条边各加长 50%（apex 仍在 222.7，两边从 6/6 变成 9/9，单边长 8.49→12.73px）。
- 红色统一：冒号、秒针、心率爱心、低电量条使用参考照片爱心红 `(216,64,4)`；心率圆背景使用参考照片橙红 `(248,117,10)`，让红心与圆底区分。
- 电量只剩一格（`lit==1`）时，该格改用 `bar_red.png`；AOD 电量同样生效。
- AOD：静态 `bg.png` + 原生 ImageNumber 时间 + `aod_overlay.lua` 实时叠加层；覆盖天气、日期、农历、星期、日出日落、电量、睡眠、心率、海拔、卡路里、步数。

## 数据源

| 数据 | dataman key | 解码 |
|---|---|---|
| 步数 | `healthStepCount` | `floor(v/256)` |
| 卡路里 | `healthCalorieValue` | `floor(v/256)` |
| 海拔 | `systemSensorFusionAltitude` | `floor(v/256)` |
| 睡眠 | `healthSleepDuration` | `v/256.0` 小时，一位小数 |
| 心率 | `healthHeartRate` | `floor(v/256)` BPM |
| 温度/今日最低/最高 | `weatherCurrentTemperature` 等 | 有符号 Q8，`v/256` |
| 日出/日落 | `weatherCurrentSunRise*` / `SunSet*` | `floor(v/256)` |
| 电量 | `systemStatusBattery` | `floor(v/256)` |

## 重新生成 / 修改

依赖：

- Python 3.10+，安装 `pip install -r requirements.txt`
- `lua5.3`（仅用于把 Lua 场景转成预览；打包本身不依赖 Lua）
- 仓库自带 `assets/MiSansVF.ttf`，无需系统安装字体
- 在 Linux 下安装 `libcairo2`（cairosvg 需要）

```bash
./build.sh
```

它会依次：

1. `build_face_v42.py`：生成 `face_v42/`（218 个 PNG + `daymatter.lua` + `aod_overlay.lua`，共 220 个文件：220 个资产行中含 Lua）。
2. `make_preview_v42.py`：用 `lua5.3` 运行 mock 场景，输出 `dist/previews/` 的正常屏/AOD 预览。
3. `pack_v42.py`：输出 `dist/watchface-s5-v42-garmin.bin`。

GitHub Actions 也配置了同样的构建流程（`.github/workflows/build.yml`）；推送后在 Actions 页面下载 `watchface-s5-v42-garmin` artifact 即可。

### 常见修改入口

- 颜色、字体、坐标、背景（点阵/刻度/梯形/圆底）：`build_face_v42.py`
- 正常屏 / AOD 运行时逻辑：`lua_v42_template.lua`
- 打包结构（正常屏 + AOD 双屏、原生 ImageNumber、AOD 叠加层、预览缩略图）：`pack_v42.py`
- 预览模拟器：`dump_v42.lua`
- 图标绘制函数：`garmin_style_v21_sketch.py`、`garmin_style_v26_sketch.py`

修改 `lua_v42_template.lua` 后需重新跑 `build_face_v42.py`，把模板中的 `@@...@@` 占位符替换为字形宽度表，再运行预览与打包。

## 打包 / 安装

成品位于 `dist/watchface-s5-v42-garmin.bin`。安装方式与之前一致：

1. 将 bin 传到手机。
2. 打开 AstroBox →「安装表盘」→ 选择 bin。
3. 不要用 `file://` VIEW intent 直接打开 bin，AstroBox 会报“未知资源类型”。

bin 为单文件 S5 双屏格式：正常屏 + AOD 屏。AOD 屏包含 4 个原生 ImageNumber 时分数字和 220 个文件资源的 Lua 叠加层。

## 目录

```
.
├── build_face_v42.py          资源生成 + Lua 生成
├── lua_v42_template.lua       正常屏/AOD 共用模板
├── pack_v42.py                S5 bin 打包器
├── make_preview_v42.py        预览生成
├── dump_v42.lua               Lua 场景导出（mock lvgl/dataman）
├── garmin_style_v21_sketch.py 点阵/图标函数
├── garmin_style_v26_sketch.py 空心山/空心火焰等图标函数
├── wind_lucide.svg            Lucide wind 图标
├── assets/MiSansVF.ttf        渲染用字体
├── face_v42/                  生成的 220 个资源文件
├── dist/                      成品 bin 与预览
└── .github/workflows/build.yml
```

第三方素材与字体归属见 [`NOTICE.md`](NOTICE.md)。
